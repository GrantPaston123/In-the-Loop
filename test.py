from playwright.sync_api import sync_playwright
import sys
with sync_playwright() as p:
 import os; b=p.chromium.launch(executable_path=os.getenv('CHROME'),args=['--no-sandbox'])
 for w in [1280,375,320,768]:
  page=b.new_page(viewport={'width':w,'height':880})
  page.set_default_timeout(3500)
  page.on('pageerror',lambda e:print(e))
  page.goto(sys.argv[1]);page.wait_for_selector('.entry')
  if w==1280:page.screenshot(path='/tmp/screen.png')
  def click(s):page.locator(s).first.click()
  for tab in page.locator('nav button').all():
   tab.click()
   assert page.locator('.entry').count()==10
   click('.entry');assert page.locator('h2').is_visible()
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
   first=page.locator('h2').inner_text()
   click('#next');assert first!=page.locator('h2').inner_text()
   if w<721:click('#back')
  click('#theme');assert page.locator('body.dark').count()
  click('#archive');page.wait_for_selector('select option:nth-child(2)',state='attached')
  page.locator('input').fill('zzzzzzzz');assert not page.locator('.entry').count()
  page.locator('input').fill(first[:12]);assert page.locator('.entry').count()
  page.select_option('select',index=1)
  click('#archive');click('#refresh');page.wait_for_selector('.entry');print('passed',w)
 b.close()
