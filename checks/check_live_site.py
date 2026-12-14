## Compare the published site with the local page and build.
## Usage: python check_live_site.py site_url    (run scripts/build_index.py first)
import json
import sys

from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'scripts'))

import _cv_PATH as cp

from urllib.request import urlopen

site=sys.argv[1].rstrip('/')+'/'

failures=[]

## Print one result and remember it if it fails
##
## 14 Dec 2026

def check(what,passed,found):
    print(f'{"PASS" if passed else "FAIL"}  {what}: {found}')
    if not passed:
        failures.append(what)

## Download one file of the site
##
## 14 Dec 2026

def download(path):
    with urlopen(site+path,timeout=60) as response:
        return response.read()

print(f'testing {site}')
page=download('')
check('published page is the local site/index.html',page==(cp.path_of_repo()/'site'/'index.html').read_bytes(),f'{len(page)} bytes')

live=json.loads(download('data/index.json').decode('utf-8'))
local=json.loads(cp.path_of_index().read_text(encoding='utf-8'))
for name,repo in live['repos'].items():
    check(f'{name} commit matches the local build',repo['sha']==local['repos'][name]['sha'],f'live {repo["sha"]} built {live["built"]}')
different=[name for name in local['vocab'] if live['vocab'].get(name)!=local['vocab'][name]]
check(f'all {len(local["vocab"])} vocabularies match the local build',not different,f'different {different}')

print(f'\n{len(failures)} checks failed {failures if failures else ""}')
sys.exit(1 if failures else 0)
