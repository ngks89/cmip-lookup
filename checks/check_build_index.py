## Check the build functions and the built index (run scripts/build_index.py first).
import json
import sys

from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'scripts'))

import _cv_PATH as cp
import _cv_toolbox as ct

failures=[]

## Print one comparison and remember it if it fails
##
## 14 Dec 2026

def check(what,got,expected):
    result='PASS' if got==expected else 'FAIL'
    print(f'{result}  {what}\n      got      {got}\n      expected {expected}')
    if got!=expected:
        failures.append(what)

print('--- functions, on made-up input')
check('compound name splits into five parts',ct.split_compound_name('atmos.tas.tavg-h2m-hm-is.mon.grl'),
      {'table':'atmos','variable':'tas','branding':'tavg-h2m-hm-is','frequency':'mon','region':'grl'})
check('compound name with four parts is rejected',ct.split_compound_name('atmos.tas.mon.grl'),None)
merged=ct.merge_records({'a':{'x':1,'y':2},'b':{'x':3}},{'a':{'y':5},'c':{'x':4}})
check('CMIP7 value wins and universe value is kept',merged['a'],{'src':'uc','data':{'x':1,'y':5},'replaced':{'y':2}})
check('universe-only and CMIP7-only records are marked',[merged['b']['src'],merged['c']['src']],['u','c'])

index=json.loads(cp.path_of_index().read_text(encoding='utf-8'))
vocab=index['vocab']
print(f'\n--- built index ({index["built"]})')
for name,repo in index['repos'].items():
    check(f'{name} commit in index is the one cloned',repo['sha'],ct.run_git(cp.path_of_source_clones()/name,'rev-parse','HEAD'))

tas=vocab['variable']['tas']
check('tas units',tas['data']['units'],'K')
check('tas is in CMIP7 and universe',tas['src'],'uc')

branded=vocab['branded_variable']['tas_tavg-h2m-hm-is']
check('tas_tavg-h2m-hm-is cell_methods',branded['data']['cell_methods'],['area: time: mean where ice_sheet'])
check('tas_tavg-h2m-hm-is label values',[branded['labels'][kind]['id'] for kind in ct.LABEL_KINDS],['tavg','h2m','hm','is'])
check('each of its labels has a description',[bool(branded['labels'][kind]['description']) for kind in ct.LABEL_KINDS],[True]*4)
check('its compound names include the monthly Greenland one','atmos.tas.tavg-h2m-hm-is.mon.grl' in branded['data']['compound_name'],True)

print('\n--- every record against its source files')
for name,folders in index['folders'].items():
    universe_records=ct.load_folder(cp.path_of_source_clones()/'universe'/folders['universe'])
    cvs_records=ct.load_folder(cp.path_of_source_clones()/'cvs'/folders['cvs'])
    changed=[]
    for rec_id,entry in vocab[name].items():
        if entry['data']!={**universe_records.get(rec_id,{}),**cvs_records.get(rec_id,{})}:
            changed.append(rec_id)
    check(f'{name}: entries, CMIP7 entries, fields differing from source',
          [len(vocab[name]),sum('c' in entry['src'] for entry in vocab[name].values()),len(changed)],
          [len(set(universe_records)|set(cvs_records)),len(cvs_records),0])
    check(f'{name}: not empty and no context file indexed',[len(vocab[name])>0,'000_context' in vocab[name]],[True,False])

print('\n--- references')
check('labels without a record',ct.add_labels(vocab),[])
check('compound names that do not resolve',ct.check_compound_names(vocab),[])

print(f'\n{len(failures)} checks failed {failures if failures else ""}')
sys.exit(1 if failures else 0)
