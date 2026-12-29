import json,html,re,subprocess,math,os
from datetime import datetime,timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urlsplit
from pathlib import Path
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo
now=datetime.now(timezone.utc)
ct=ZoneInfo('America/Chicago')
feeds=[
('AI','TechCrunch','https://techcrunch.com/category/artificial-intelligence/feed/'),
('AI','The Verge','https://www.theverge.com/rss/ai-artificial-intelligence/index.xml'),
('AI','OpenAI','https://openai.com/news/rss.xml'),
('Markets','Benzinga','https://www.benzinga.com/feed'),
('Markets','TheStreet','https://www.thestreet.com/.rss/full/'),
('Markets','The Motley Fool','https://www.fool.com/feeds/index.aspx'),
('Markets','MarketWatch','https://feeds.marketwatch.com/marketwatch/topstories/'),
('Ideas','Crunchbase News','https://news.crunchbase.com/feed/'),
('Ideas','TechCrunch','https://techcrunch.com/category/startups/feed/'),
('Ideas','Tech.eu','https://tech.eu/feed/'),
('Ideas','GeekWire','https://www.geekwire.com/feed/'),
('Ideas','Silicon Republic','https://www.siliconrepublic.com/feed'),
('Ideas','BBC','https://feeds.bbci.co.uk/news/business/rss.xml'),
('Ideas','Euronews','https://www.euronews.com/rss?level=theme&name=business'),
('AI','TechCrunch','https://techcrunch.com/feed/'),
('AI','Engadget','https://www.engadget.com/rss.xml')]
def get(url):
 return subprocess.check_output(['curl','-fsSL','--retry','1','--compressed','--proto','=https','--max-time','16','--max-filesize','6000000','-A','InTheLoop/1.0 (daily news reader)',url],stderr=subprocess.DEVNULL)
def clean(s):
 return ' '.join(html.unescape(re.sub('<[^>]+>',' ',s or '')).split())
def words(s):
 return set(re.findall(r'[a-z0-9]{3,}',s.lower()))-set('the for and how this are new why from with that will its what has after more than says about could'.split())
def feed(f):
 cat,source,url=f
 try:
  root=ET.fromstring(get(url))
  for x in root.iter():x.tag=x.tag.split('}')[-1]
  out=[]
  for pos,x in enumerate(root.findall('.//item') or root.findall('entry')):
   try:
    t=clean(x.findtext('title'))
    link=(x.findtext('link') or x.find('link').get('href')).split('?')[0]
    host=urlsplit(url).hostname.removeprefix('www.').removeprefix('feeds.')
    if not link.startswith('https://') or urlsplit(link).hostname.removeprefix('www.')!=host.replace('bbci.co.uk','bbc.com'):continue
    raw=x.findtext('pubDate') or x.findtext('published')
    d=parsedate_to_datetime(raw) if ',' in raw else datetime.fromisoformat(raw)
    age=(now-d).total_seconds()/3600
    if not 0<=age<=96 or len(words(t))<3:continue
    desc=clean(x.findtext('description') or x.findtext('summary') or x.findtext('content'))
    s=(t+' '+desc[:180]).lower()
    if cat=='Markets' and re.search(r'\bbuy\b(?! back)|prediction|best stocks|to sell|millionaire|top.performing|sheriff|stock picks|bullish|dirt cheap|\bshould you|stocks to|unstoppable|\bvs\.',t,re.I):continue
    if cat=='Markets' and not re.search(r'\b(stock|stocks|market|shares|s&p|nasdaq|dow|earnings|revenue|investors|profit|fed|treasury|dividend|ipo|merger|buyout|contract|bonds|acquisition)\b',s):continue
    if cat=='AI' and not re.search(r'\b(ai|artificial intelligence|openai|chatgpt|llm|anthropic|claude|gemini|deepmind|gpt|machine learning|nvidia)\b',s):continue
    if cat=='Ideas' and not re.search('startup|funding|million|raises|launch|founder|venture|demand|contract|business|energy|robot|invest|power|electric|grid|chip|manufactur|supply|shortage|data cent|battery|batteries|solar|expand|housing|billion|logistics|trade|industry|companies|factory|construction',s):continue
    out.append(dict(cat=cat,source=source,url=link,title=t,date=d.isoformat(),desc=desc[:550],pos=pos,age=age))
   except Exception:continue
  print(source,len(out),flush=True)
  return out
 except Exception as e:print(source,str(e)[:70]);return []
def verify(x):
 try:
  page=get(x['url']).decode(errors='ignore')
  title=' '.join(map(clean,re.findall(r'<(?:title|h1)\b[^>]*>(.*?)</(?:title|h1)>',page,re.S|re.I)))
  a=words(x['title'])
  if len(a&words(title))/len(a)<.63:return
  body=re.sub(r'<(script|style|nav|footer|aside)\b.*?</\1>','',page,flags=re.S|re.I)
  ps=[clean(p) for p in re.findall(r'<p\b[^>]*>(.*?)</p>',body,re.S|re.I)]
  x['text']=[p for p in ps if len(p)>50 and not re.search('newsletter|subscribe|cookie|sign up|javascript|disclosure|privacy policy|fool recommends|all rights reserved',p,re.I)][:10]
  return x
 except Exception:return
def fetch():
 with ThreadPoolExecutor(10) as pool:
  rows=sum(pool.map(feed,feeds),[])
  rows=list({x['url']:x for x in rows}.values())
  return [x for x in pool.map(verify,rows) if x]

# Topic-specific analysis is kept separate from attributed reporting.
angles=[
('export|tariff|trade|freight','Trade','New trade rules or routes can change delivery costs.','Ask two suppliers for updated lead times and compare their quotes.'),
('privacy|personal data|scanned|security|fraud|hack','Privacy & safety','A tool can expose customer data even when it works as advertised.','Check which permissions the tool needs and what users can turn off.'),
('chip|processor|server|gpu|nvidia','Chips','Chip supply affects how much it costs to run AI services.','Compare delivery dates and rental prices for the hardware involved.'),
('funding|venture|raises|investment|invested','Funding','New funding can reveal where a company plans to hire or buy tools.','Look for new job listings that name a problem an outside vendor could solve.'),
('job|workforce|hiring|worker|recruit','Work','Changes in hiring can show which skills employers still need.','Compare entry-level and senior openings at three affected employers.'),
('energy|power|battery|solar|electric','Energy','Power costs can decide whether a project pays for itself.','Compare local power prices with the project’s expected use.'),
('buyback|buy back|repurchase','Buybacks','Fewer shares can raise profit per share even if total profit stays flat.','Check whether the share count actually fell after employee stock awards.'),
('earnings|profit|sales|revenue','Earnings','Sales can grow while costs eat up the gains.','Compare the latest sales and profit figures with the same quarter last year.'),
('rate|inflation|treasury|gold','Economy','Borrowing costs affect both household spending and company profits.','Check which firms have loans coming due in the next year.'),
('acqui|merger|buyout','Deals','New owners often change suppliers and combine teams.','Look for overlapping services and check which contracts are up for renewal.'),
('startup|founder|launch','Startups','A new product gives buyers another way to solve an existing problem.','Ask three potential customers what they pay for their current workaround.'),
('ai|chatbot|model','AI tools','A demo can hide how much checking the finished work needs.','Time one real task with and without the tool, including corrections.')]
def angle(x):
 for pattern,*vals in angles:
  if re.search(r'\b(?:'+pattern+r')',x['title'].lower()):return vals
 return ('Markets','A price move alone cannot show whether the business has changed.','Compare the news with the company’s latest filing and cash flow.') if x['cat']=='Markets' else ('Technology','Adoption depends on how easily people can switch.','Test the idea with a small group and measure repeat use after a week.')
def duplicate(x,y):
 if x['url']==y['url']:return True
 if x["source"]==y["source"]=="ApeWisdom":return x["tag"]==y["tag"]
 a,b=map(lambda z:words(z['title']),(x,y))
 return len(a&b)/max(1,len(a|b))>.48 or len(a&b)>=3 and len(a&b)>=.8*min(len(a),len(b))
def sentences(x):
 result=[]
 for p in [x['desc']]+x['text']:
  p=re.sub(r'\( [A-Z.]+ [+-]?[\d.]+% \)','',p).replace(' .','.').replace(' ,',',')
  for s in re.split(r'(?<!\b[A-Z]\.)(?<!Inc\.)(?<!Corp\.)(?<=[.!?])\s+(?=[A-Z0-9])',p):
   if not 36<len(s)<210 or not s.endswith('.') or re.search(r'\[|…|\.\.\.|click|read more|what it does|^By |^Photo|we like|newsletter|the post |\b(?:I|we|our|you|my)\b|^Why it',s):continue
   if not any(len(words(s)&words(t))>=.6*len(words(s)) for t in result+[x['title']]):
    result.append(s)
    if len(result)==3:return result
def reddit():
 out=[]
 for sub in ['technology','business','startups','artificial','stocks','science']:
  try:
   posts=json.loads(get('https://www.reddit.com/r/'+sub+'/top.json?t=day&limit=10'))['data']['children']
   for p in posts:
    v=p['data'];t=clean(v['title']);n=int(v['num_comments']);score=int(v['score'])
    d=datetime.fromtimestamp(v['created_utc'],timezone.utc)
    if v['over_18'] or v['stickied'] or n<5 or not v['permalink'].startswith('/r/'+sub+'/comments/') or not 0<=(now-d).total_seconds()<86400:continue
    out.append(dict(cat='Reddit',source='r/'+sub,title=t,url='https://www.reddit.com'+v['permalink'],date=d.isoformat(),tag='Discussion',summary=[f'This thread appeared in the daily top posts on r/{sub}.',f'It had {n:,} comments and a Reddit score of {score:,} at collection time.','The headline is a user post and its claims may be unconfirmed.'],why='A busy thread can reveal recurring questions or frustrations.',idea='Read the most recent replies and count how many describe the same problem.',engagement=n+score))
  except Exception:continue
 if len(out)<10:
  try:
   rows=json.loads(get('https://apewisdom.io/api/v1.0/filter/wallstreetbets'))['results']
   seen=set()
   for r in rows:
    name=clean(r['name']);ticker=r['ticker'];m=int(r['mentions']);old=r['mentions_24h_ago'];up=int(r['upvotes'])
    if name in seen or not re.fullmatch('[A-Z0-9.-]+',ticker) or m<5 or old is None or m<=int(old):continue
    seen.add(name)
    out.append(dict(cat='Reddit',title=f'{name} gains attention on WallStreetBets',source='ApeWisdom',url=f'https://apewisdom.io/stocks/{ticker}/',discussion=f'https://www.reddit.com/r/wallstreetbets/search/?q={ticker}&restrict_sr=1&sort=top&t=day',date=now.isoformat(),tag=ticker,summary=[f'ApeWisdom counted {m} mentions of {ticker} on r/WallStreetBets in 24 hours.',f'The previous count was {old}.',f'The tracker recorded {up:,} upvotes for the latest period.'],why=f'That’s {m-int(old)} more mentions in a day. The count includes critics and fans alike.',idea=f'Check whether several independent posts about {ticker} point to the same piece of news before drawing conclusions.',engagement=m+up,growth=m-int(old)))
  except Exception as e:print('Reddit tracker unavailable',e)
 return out
def rank(rows):
 groups={k:[] for k in ['AI','Reddit','Markets','Ideas']}
 for x in rows:
  t=x['title'].lower()
  signals=len(re.findall(r'\b(?:ai|chip|stock|data|profit|market|funding|technology|startup|invest|revenue|cloud|policy|trade|model|bank)\w*',t))
  relevance=min(25,15+5*signals)
  recent=25*max(0,1-(now-datetime.fromisoformat(x['date'])).total_seconds()/345600)
  engagement=min(15,1.6*math.log2(1+x.get('engagement',0)))
  impact=min(20,7+6*len(re.findall(r'billion|million|\d|law|ban|privacy|export|charges|security|fed\b|scann|prices|demand|supply|jobs|market',t))+min(13,x.get('growth',0)/3))
  action=min(15,5+5*len(re.findall('cost|launch|fund|new|deal|startup|hiring|change|buy|data|tool|sales|revenue|work|price|profit',t))+min(10,x.get('growth',0)))
  x['points']=list(map(round,[relevance,recent,engagement,impact,action]))
 selected=[]
 for x in sorted(rows,key=lambda z:-sum(z['points'])):
  g=groups[x['cat']]
  if len(g)>=10 or any(duplicate(x,y) for y in selected):continue
  selected.append(x);g.append(x)
 return groups
def publish(rows):
 groups=rank(rows)
 print({k:len(v) for k,v in groups.items()})
 if not all(groups.values()):raise RuntimeError('Incomplete collection. Keeping previous edition.')
 day=now.astimezone(ct).date().isoformat()
 root=Path('site/reports');root.mkdir(exist_ok=True,parents=True)
 report=dict(day=day,updated=datetime.now(timezone.utc).isoformat(),groups=groups)
 path=root/(day+'.json')
 if path.exists() and sum(map(len,json.loads(path.read_text())['groups'].values()))>sum(map(len,groups.values())):raise ValueError('Preserving fuller edition')
 path.write_text(json.dumps(report,ensure_ascii=False,indent=1))
 (root/'index.json').write_text(json.dumps(sorted([p.stem for p in root.glob('20*.json')],reverse=True)))
if __name__=='__main__':
 rows=reddit()
 try:
  hn=json.loads(get('https://hn.algolia.com/api/v1/search?tags=story&hitsPerPage=100'))['hits']
  engagement={v['url']:v['points']+v['num_comments'] for v in hn if v.get('url') and v.get('num_comments')!=None}
 except Exception:engagement={}
 for x in fetch():
  summary=sentences(x)
  if not summary:continue
  tag,why,idea=angle(x)
  rows.append(dict({k:x[k] for k in ['cat','source','title','url','date']},summary=summary,tag=tag,why=why,idea=idea,engagement=engagement.get(x['url'],0),auto=True))
 publish(rows)
