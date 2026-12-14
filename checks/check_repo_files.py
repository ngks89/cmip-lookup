## Check licence, attribution and that no source data or index is tracked by git.
## NOTE: needs the clones in sources/, so run scripts/build_index.py first. Looks at tracked and new files.
import json
import sys

from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'scripts'))

import _cv_PATH as cp
import _cv_toolbox as ct

failures=[]

## Print one result and remember it if it fails
##
## 14 Dec 2026

def check(what,passed,found):
    print(f'{"PASS" if passed else "FAIL"}  {what}: {found}')
    if not passed:
        failures.append(what)

repo=cp.path_of_repo()
files=ct.run_git(repo,'ls-files','--cached','--others','--exclude-standard').split('\n')
print('files git tracks or would add:',', '.join(files))

licence=(repo/'LICENSE').read_text()
check('LICENSE is MIT with a copyright line','MIT License' in licence,licence.split('\n')[2])

config=json.loads(cp.path_of_sources_config().read_text(encoding='utf-8'))
links=[repo['url'].replace('https://','') for repo in config['repos'].values()]
links+=['creativecommons.org/licenses/by/4.0','CC BY 4.0','BSD 3-Clause','no licence stated']
readme=(repo/'README.md').read_text()
footer=(repo/'site'/'index.html').read_text().split('<footer>')[1].split('</footer>')[0]
for where,text in (('README Data section',readme.split('## Data')[-1]),('page footer',footer)):
    missing=[link for link in links if link not in text]
    check(f'{where} links every source repo and names the licences',not missing,f'missing {missing}')

copied=(repo/'site'/'data'/'LICENSE-cmor_tables.txt').read_text(encoding='utf-8')
check('BSD notice of cmip7-cmor-tables is published with the site','Copyright (c) 2025, Matthew Mizielinski' in copied,copied.split('\n')[2])

for path in ('site/data/index.json','sources/cmip7/variable/tas.json'):
    check(f'{path} is ignored',path not in files and ct.run_git(repo,'check-ignore',path)==path,'ignored by .gitignore')
check('site/index.html is not ignored','site/index.html' in files,'site/index.html' in files)

source_hashes=set()
for name in config['repos']:
    for line in ct.run_git(cp.path_of_source_clones()/name,'ls-tree','-r','HEAD').split('\n'):
        info,path=line.split('\t')
        if path.endswith('.json'):
            source_hashes.add(info.split()[2])
copies=[path for path in files if ct.run_git(repo,'hash-object',path) in source_hashes]
check(f'no file is a copy of one of the {len(source_hashes)} source JSON files',not copies,f'copies {copies}')

print(f'\n{len(failures)} checks failed {failures if failures else ""}')
sys.exit(1 if failures else 0)
