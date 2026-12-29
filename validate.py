from collect import *
root=Path('site/reports')
days=json.loads((root/'index.json').read_text())
assert days==sorted([p.stem for p in root.glob('20*.json')],reverse=True)
r=json.loads((root/(days[0]+'.json')).read_text())
assert set(r['groups'])=={'AI','Markets','Reddit','Ideas'}
seen=set()
for category,items in r['groups'].items():
 assert 1<=len(items)<=10
 last=101
 for x in items:
  assert x['cat']==category and len(x['summary'])==3 and all(x['summary'])
  assert all(x[k] for k in ['title','why','idea','source','tag'])
  assert x['url'].startswith('https://') and x['url'] not in seen
  assert sum(x['points'])<=last
  last=sum(x['points'])
  seen.add(x['url'])
  assert 0<=(datetime.fromisoformat(r['updated'])-datetime.fromisoformat(x['date'])).total_seconds()<97*3600
print(len(seen),'unique stories checked')
