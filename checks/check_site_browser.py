## Serve the repository locally and test the page in headless Firefox.
## Usage: python check_site_browser.py screenshot_dir    (needs selenium, Firefox and a built index)
import json
import sys
import threading

from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'scripts'))

import _cv_PATH as cp

from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import quote
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import Select,WebDriverWait

screenshot_dir=Path(sys.argv[1]).resolve()

## STATIC
PHONE_WIDTH,PHONE_HEIGHT=390,844

failures=[]

## Print one result and remember it if it fails
##
## 14 Dec 2026

def check(what,passed,found):
    print(f'{"PASS" if passed else "FAIL"}  {what}: {found}')
    if not passed:
        failures.append(what)

## A field that older CMIP7-CVs commits give as one string and newer ones as a list
##
## 14 Dec 2026

def as_list(value):
    return [value] if isinstance(value,str) else value

## Web server that does not log every request
##
## 14 Dec 2026

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass

## Wait until the page has read the index
##
## 14 Dec 2026

def wait_for_page(driver):
    WebDriverWait(driver,30).until(lambda d: d.find_element(By.ID,'build').text)

## Open the page with a URL query string and return the text of the results
##
## 14 Dec 2026

def open_page(driver,site,search):
    driver.get(site+search)
    wait_for_page(driver)
    return driver.find_element(By.ID,'results').text

index=json.loads(cp.path_of_index().read_text(encoding='utf-8'))
branded=index['vocab']['branded_variable']
screenshot_dir.mkdir(parents=True,exist_ok=True)

## served from the repository root, so the page sits under a sub-path as on GitHub Pages
server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=str(cp.path_of_repo())))
threading.Thread(target=server.serve_forever,daemon=True).start()
site=f'http://127.0.0.1:{server.server_port}/site/'
print(f'testing {site}')

options=webdriver.FirefoxOptions()
options.add_argument('-headless')
options.binary_location='/usr/bin/firefox'
driver=webdriver.Firefox(options=options)
driver.set_window_size(1100,900)

n_tas=sum(entry['data']['variable_root_name']=='tas' for entry in branded.values())
queries={
    'tas':['Near-Surface Air Temperature',f'Branded variants ({n_tas})','tas_tavg-h2m-hm-is','air_temperature'],
    'tas_tavg-h2m-hm-is':['area: time: mean where ice_sheet','Branding suffix','height2m','CMOR table entry','atmos.tas.tavg-h2m-hm-is.mon.grl',
                          index['vocab']['area_label']['is']['data']['description']],
    'atmos.tas.tavg-h2m-hm-is.mon.grl':['branding suffix','Near-Surface Air Temperature','Monthly samples','Greenland'],
    'mon':['Monthly samples','frequency','branded variables with this frequency'],
    'historical':['experiment','Simulation of the climate of the recent past','2021-12-31','historical (CMIP7)','historical (CMIP6)','2014'],
    'atmos.tas.tavg-h2m-hm-is.day.glb':['not a registered compound name',index['vocab']['region']['global']['data']['description']],
    'TAS':['Near-Surface Air Temperature'],
    'Amon':['CMIP6Plus','CMIP6','not part of CMIP7','CMIP6 table Amon: monthly and monthly climatology means of atmosphere and atmospheric chemistry variables','atmosChem','Monthly samples'],
    'access-esm1-6':['EMD','model',index['vocab']['model']['access-esm1-6']['data']['description'][:60]],
    'sea ice thickness':['Entries described by all the words','sithick','Sea-Ice Thickness','branded variable'],
    'near-surface air temperature':['Entries described by all the words','tas','Near-Surface Air Temperature'],
    'zzzqqq':['Nothing found for "zzzqqq".']}

print('--- queries')
for query,expected in queries.items():
    text=open_page(driver,site,'?q='+quote(query))
    missing=[words for words in expected if words not in text]
    if '[object ' in text:
        missing.append('(an unrendered "[object ...]" is on the page)')
    check(f'?q={query} shows {len(expected)} expected texts',not missing,f'missing {missing}')
    driver.save_full_page_screenshot(str(screenshot_dir/f'wide_{query}.png'))

print('\n--- links, footer, suggestions, navigation and filters')
open_page(driver,site,'')
heading=driver.find_element(By.TAG_NAME,'h1').text
check('title and heading',[driver.title,heading]==['CMIP vocabulary lookup']*2,[driver.title,heading])
tables=len(driver.find_elements(By.CSS_SELECTOR,'#results table'))
check('front page has no counts table',tables==0,f'{tables} tables')
driver.find_element(By.LINK_TEXT,'Contents').click()
rows=len(driver.find_elements(By.CSS_SELECTOR,'#results tbody tr'))
check('Contents tab lists every vocabulary',rows==len(index['vocab']) and driver.current_url.endswith('?tab=contents'),
      f'{rows} rows, {len(index["vocab"])} vocabularies, {driver.current_url}')
driver.save_full_page_screenshot(str(screenshot_dir/'wide_contents.png'))
driver.find_element(By.LINK_TEXT,'Search').click()
tables=len(driver.find_elements(By.CSS_SELECTOR,'#results table'))
check('Search tab returns to the front page',tables==0 and driver.current_url.endswith('/site/'),driver.current_url)
open_page(driver,site,'?q=historical')
cards={card.find_element(By.TAG_NAME,'h2').text:card.text for card in driver.find_elements(By.TAG_NAME,'article')}
check('historical (CMIP7) and historical (CMIP6) are separate entries with their own end',
      '2021-12-31' in cards['historical (CMIP7)'] and '2014' not in cards['historical (CMIP7)']
      and '2014' in cards['historical (CMIP6)'] and '2021-12-31' not in cards['historical (CMIP6)'],list(cards))
text=open_page(driver,site,'?q=tas')
entries=len(driver.find_elements(By.TAG_NAME,'article'))
check('tas, on which the projects agree, is one entry',entries==1,f'{entries} entries')
omon=index['vocab']['table']['omon']['cmip6_table']
line=f'({len(omon["variable_entry"])} variables, {omon["time_means"]} of them time means)'
check('a table that is not all time means says how many are',line in open_page(driver,site,'?q=Omon'),line)
pair=index['vocab']['model']['access-esm1-6']['data']['coupled_components'][0]
shown=f'({", ".join(pair)})'
check('coupled components are shown as pairs',shown in open_page(driver,site,'?q=access-esm1-6'),f'expected "{shown}"')
for query,expected in (('Amon',True),('atmos',False),('glb',False)):
    shown='not part of CMIP7' in open_page(driver,site,'?q='+query)
    check(f'?q={query} {"says" if expected else "does not say"} it is not part of CMIP7',shown==expected,f'note shown: {shown}')
open_page(driver,site,'?q=Amon')
driver.find_element(By.LINK_TEXT,'atmos').click()
check('the note under Amon links to the CMIP7 atmos table',driver.current_url.endswith('?q=atmos'),driver.current_url)
open_page(driver,site,'?q=sea ice thickness')
driver.find_element(By.LINK_TEXT,'sithick').click()
check('a result of a plain-text search opens its entry',driver.current_url.endswith('?q=sithick') and 'Sea-Ice Thickness' in driver.find_element(By.ID,'results').text,driver.current_url)
open_page(driver,site,'?q=Amon')
driver.save_full_page_screenshot(str(screenshot_dir/'wide_Amon.png'))
reference=index['vocab']['activity']['cmip']['data']['references'][0]
open_page(driver,site,'?q=cmip')
driver.find_element(By.LINK_TEXT,reference).click()
doi=index['vocab']['reference'][reference]['data']['doi']
text=driver.find_element(By.ID,'results').text
check('a reference of activity cmip opens and shows its DOI',doi in text,f'{reference}: {doi}')
open_page(driver,site,'?q=tas')
rows=len(driver.find_elements(By.CSS_SELECTOR,'#results tbody tr'))
check('variant table has one row per branded variant of tas',rows==n_tas,f'{rows} rows, {n_tas} in index')
realms=', '.join(as_list(branded['tas_tavg-h2m-hm-is']['data']['realm']))
cell=driver.find_element(By.XPATH,'//tr[td[1]="tas_tavg-h2m-hm-is"]/td[last()]').text
check('variant table separates the realms of a branded variable',cell==realms,f'"{cell}", index has "{realms}"')
sha=index['repos']['cmip7']['sha']
source=f'https://github.com/WCRP-CMIP/CMIP7-CVs/blob/{sha}/variable/tas.json'
check('source link points at the file at the built commit',bool(driver.find_elements(By.CSS_SELECTOR,f'a[href="{source}"]')),source)
footer=driver.find_element(By.TAG_NAME,'footer').text
shown=[repo['sha'] for repo in index['repos'].values()]+[index['built'],'CC BY 4.0']
check('footer shows every commit, build date and licences',all(words in footer for words in shown),footer)

driver.find_element(By.LINK_TEXT,'tas_tavg-h2m-hm-is').click()
check('clicking a variant updates the URL',driver.current_url.endswith('?q=tas_tavg-h2m-hm-is'),driver.current_url)
driver.back()
check('back returns to tas',driver.current_url.endswith('?q=tas'),driver.current_url)

box=driver.find_element(By.ID,'query')
for typed,first_prefix in (('tas_tavg-h2','tas_tavg-h2'),('h2m-hm','')):
    box.clear()
    box.send_keys(typed)
    items=[item.text for item in driver.find_elements(By.CSS_SELECTOR,'#suggestions li')]
    passed=bool(items) and items[0].startswith(first_prefix) and all(typed in item.lower() for item in items)
    check(f'typing "{typed}" suggests matching names',passed,items[:3])
box.clear()
box.send_keys('historical',Keys.ENTER)
check('pressing Enter searches',driver.current_url.endswith('?q=historical'),driver.current_url)

wanted=[]
for rec_id,entry in branded.items():
    data=entry['data']
    if 'atmos' in as_list(data.get('realm',[])) and 'mon' in data.get('frequency',[]) and data['vertical_label']=='h2m':
        wanted.append(rec_id)
text=open_page(driver,site,'?realm=atmos&frequency=mon&vertical_label=h2m')
rows=len(driver.find_elements(By.CSS_SELECTOR,'#results tbody tr'))
check('monthly atmos variables with vertical label h2m',rows==len(wanted) and rows>0,f'{rows} rows, {len(wanted)} in index')
driver.save_full_page_screenshot(str(screenshot_dir/'wide_filter.png'))
Select(driver.find_element(By.NAME,'horizontal_label')).select_by_value('hm')
check('choosing a filter updates the URL','horizontal_label=hm' in driver.current_url,driver.current_url)

print(f'\n--- phone width ({PHONE_WIDTH} px, in a frame)')
for search in ('','?tab=contents','?q=access-esm1-6','?q=tas','?q=tas_tavg-h2m-hm-is','?q=atmos.tas.tavg-h2m-hm-is.mon.grl','?q=historical','?q=sea ice thickness','?realm=atmos&frequency=mon'):
    driver.get(site)
    wait_for_page(driver)
    driver.execute_script('document.body.style.padding="0";document.body.innerHTML="";'
                          'const f=document.createElement("iframe");f.style.cssText=`border:0;width:${arguments[0]}px;height:${arguments[1]}px`;'
                          'f.src=arguments[2];document.body.append(f);',PHONE_WIDTH,PHONE_HEIGHT,site+search)
    frame=driver.find_element(By.TAG_NAME,'iframe')
    driver.switch_to.frame(frame)
    wait_for_page(driver)
    width,needed=driver.execute_script('return [innerWidth,document.documentElement.scrollWidth]')
    driver.switch_to.default_content()
    check(f'{search or "home page"} does not scroll sideways',width==PHONE_WIDTH and needed<=width,f'window {width} px, content {needed} px')
    frame.screenshot(str(screenshot_dir/f'phone_{search.lstrip("?").replace("&","_") or "home"}.png'))

driver.quit()
server.shutdown()
print(f'\nscreenshots in {screenshot_dir}')
print(f'{len(failures)} checks failed {failures if failures else ""}')
sys.exit(1 if failures else 0)
