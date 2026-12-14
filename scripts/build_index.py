## Build site/data/index.json from the source repos in sources.json.
## Usage: python build_index.py [universe_ref] [cmip7_ref]   (empty or missing: ref in sources.json)
import json
import sys

import _cv_PATH as cp
import _cv_toolbox as ct

from datetime import datetime,timezone

universe_ref=sys.argv[1] if len(sys.argv)>1 else ''
cmip7_ref=sys.argv[2] if len(sys.argv)>2 else ''

config=json.loads(cp.path_of_sources_config().read_text(encoding='utf-8'))
refs={'universe':universe_ref,'cmip7':cmip7_ref}

repos={}
for name,repo in config['repos'].items():
    ref=refs.get(name) or repo['ref']
    print(f'Fetching {repo["url"]} at {ref}')
    sha=ct.fetch_repo(repo['url'],ref,cp.path_of_source_clones()/name)
    repos[name]={**repo,'ref':ref,'sha':sha}
    print(f'  commit {sha}')

empty=ct.empty_folders(cp.path_of_source_clones(),config['vocabularies'])
if empty:
    sys.exit(f'ERROR: no records found in {empty}')
vocab=ct.build_vocab(cp.path_of_source_clones(),config['vocabularies'])
problems=ct.add_labels(vocab)+ct.check_compound_names(vocab)
problems+=ct.add_cmor_entries(vocab,cp.path_of_source_clones()/'cmor_tables'/'tables')
problems+=ct.add_cmip6_tables(vocab,cp.path_of_source_clones()/'cmip6_tables'/'Tables')

index={'built':datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC'),'repos':repos,'folders':config['vocabularies'],'vocab':vocab}
cp.path_of_index().parent.mkdir(parents=True,exist_ok=True)
cp.path_of_index().write_text(json.dumps(index,ensure_ascii=False,separators=(',',':')),encoding='utf-8')

## licences that require their text to travel with the data
for name,repo in config['repos'].items():
    if 'licence_file' in repo:
        licence=(cp.path_of_source_clones()/name/repo['licence_file']).read_text(encoding='utf-8')
        (cp.path_of_index().parent/f'LICENSE-{name}.txt').write_text(licence,encoding='utf-8')

columns=('universe',)+ct.PROJECTS
print(f'{"vocabulary":<30}{"total":>7}'+''.join(f'{column:>11}' for column in columns))
for name,records in vocab.items():
    counts=[sum(column in entry['src'] for entry in records.values()) for column in columns]
    print(f'{name:<30}{len(records):>7}'+''.join(f'{count:>11}' for count in counts))
print(f'{len(problems)} unresolved references')
for problem in problems:
    print(f'  WARNING {problem}')
print(f'Wrote {cp.path_of_index()} ({cp.path_of_index().stat().st_size/1e6:.2f} MB)')
