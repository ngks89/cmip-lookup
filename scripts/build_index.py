## Build site/data/index.json from WCRP-universe and CMIP7-CVs.
## Usage: python build_index.py [universe_ref] [cvs_ref]   (empty or missing: ref in sources.json)
import json
import sys

import _cv_PATH as cp
import _cv_toolbox as ct

from datetime import datetime,timezone

universe_ref=sys.argv[1] if len(sys.argv)>1 else ''
cvs_ref=sys.argv[2] if len(sys.argv)>2 else ''

config=json.loads(cp.path_of_sources_config().read_text(encoding='utf-8'))
refs={'universe':universe_ref,'cvs':cvs_ref}

repos={}
for name,repo in config['repos'].items():
    ref=refs[name] or repo['ref']
    print(f'Fetching {repo["url"]} at {ref}')
    sha=ct.fetch_repo(repo['url'],ref,cp.path_of_source_clones()/name)
    repos[name]={'url':repo['url'],'ref':ref,'sha':sha}
    print(f'  commit {sha}')

vocab=ct.build_vocab(cp.path_of_source_clones(),config['vocabularies'])
problems=ct.add_labels(vocab)+ct.check_compound_names(vocab)

index={'built':datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC'),'repos':repos,'folders':config['vocabularies'],'vocab':vocab}
cp.path_of_index().parent.mkdir(parents=True,exist_ok=True)
cp.path_of_index().write_text(json.dumps(index,ensure_ascii=False,separators=(',',':')),encoding='utf-8')

print(f'{"vocabulary":<18}{"total":>7}{"CMIP7":>7}{"universe only":>15}')
for name,records in vocab.items():
    in_cmip7=sum('c' in entry['src'] for entry in records.values())
    print(f'{name:<18}{len(records):>7}{in_cmip7:>7}{len(records)-in_cmip7:>15}')
print(f'{len(problems)} unresolved references')
for problem in problems:
    print(f'  WARNING {problem}')
print(f'Wrote {cp.path_of_index()} ({cp.path_of_index().stat().st_size/1e6:.2f} MB)')
empty=[name for name,records in vocab.items() if not records]
if empty:
    sys.exit(f'ERROR: no records found for {empty}')
