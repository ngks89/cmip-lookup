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
    if got==expected:
        print(f'PASS  {what}: {got}')
    else:
        print(f'FAIL  {what}\n      got      {got}\n      expected {expected}')
        failures.append(what)

print('--- functions, on made-up input')
check('compound name splits into five parts',ct.split_compound_name('atmos.tas.tavg-h2m-hm-is.mon.grl'),
      {'table':'atmos','variable':'tas','branding':'tavg-h2m-hm-is','frequency':'mon','region':'grl'})
check('compound name with four parts is rejected',ct.split_compound_name('atmos.tas.mon.grl'),None)
merged=ct.merge_records({'a':{'x':1,'y':2},'b':{'x':3}},{'cmip7':{'a':{'y':5},'c':{'x':4}},'cmip6':{'a':{'x':1,'y':7}}})
check('first project wins, universe value is kept, later project keeps what differs',merged['a'],
      {'src':['universe','cmip7','cmip6'],'data':{'x':1,'y':5},'replaced':{'y':2},'also':{'cmip6':{'y':7}}})
check('universe-only and project-only records are marked',[merged['b']['src'],merged['c']['src']],[['universe'],['cmip7']])

index=json.loads(cp.path_of_index().read_text(encoding='utf-8'))
vocab=index['vocab']
print(f'\n--- built index ({index["built"]})')
for name,repo in index['repos'].items():
    check(f'{name} commit in index is the one cloned',repo['sha'],ct.run_git(cp.path_of_source_clones()/name,'rev-parse','HEAD'))

tas=vocab['variable']['tas']
check('tas units',tas['data']['units'],'K')
check('repos holding tas',tas['src'],['universe','cmip7','cmip6plus','cmip6'])

branded=vocab['branded_variable']['tas_tavg-h2m-hm-is']
check('tas_tavg-h2m-hm-is cell_methods',branded['data']['cell_methods'],['area: time: mean where ice_sheet'])
check('tas_tavg-h2m-hm-is label values',[branded['labels'][kind]['id'] for kind in ct.LABEL_KINDS],['tavg','h2m','hm','is'])
check('each of its labels has a description',[bool(branded['labels'][kind]['description']) for kind in ct.LABEL_KINDS],[True]*4)
check('its compound names include the monthly Greenland one','atmos.tas.tavg-h2m-hm-is.mon.grl' in branded['data']['compound_name'],True)

amon=vocab['table']['amon']
check('CMIP6 table Amon is marked as CMIP6, not CMIP7',amon['src'],['universe','cmip6plus','cmip6'])
historical=vocab['experiment']['historical']
cmip6=historical['also']['cmip6']
check('historical keeps the CMIP7 end date and the CMIP6 end year apart',
      [historical['data']['end_timestamp'],cmip6.get('end_year',historical['data'].get('end_year'))],['2021-12-31',2014])
cmor=branded['cmor']['CMIP7_atmos.json']
check('CMOR entry of tas_tavg-h2m-hm-is has the same cell_methods',[cmor['cell_methods']],branded['data']['cell_methods'])
check('an EMD model is indexed with a description',bool(vocab['model']['access-esm1-6']['data']['description']),True)

print('\n--- every record against its source files')
print('      per vocabulary: [entries, then records from universe, '+', '.join(ct.PROJECTS)+', entries differing from source]')
for name,folders in index['folders'].items():
    source={repo:ct.load_folder(cp.path_of_source_clones()/repo/folder) for repo,folder in folders.items()}
    wrong=[]
    for rec_id,entry in vocab[name].items():
        holding=[repo for repo in ('universe',)+ct.PROJECTS if rec_id in source.get(repo,{})]
        expected={**source.get('universe',{}).get(rec_id,{})}
        projects=[repo for repo in holding if repo!='universe']
        if projects:
            expected.update(source[projects[0]][rec_id])
        ## every field of a later project must be on the page, in 'data' or in 'also'
        lost=[]
        for project in projects[1:]:
            shown={**expected,**entry.get('also',{}).get(project,{})}
            lost+=[key for key,value in source[project][rec_id].items() if shown[key]!=value]
        if entry['src']!=holding or entry['data']!=expected or lost:
            wrong.append(rec_id)
    got=[len(vocab[name])]+[sum(repo in entry['src'] for entry in vocab[name].values()) for repo in ('universe',)+ct.PROJECTS]+[len(wrong)]
    union=set().union(*source.values())
    expected=[len(union)]+[len(source.get(repo,{})) for repo in ('universe',)+ct.PROJECTS]+[0]
    check(name,got,expected)
check('no context file indexed',[name for name,records in vocab.items() if '000_context' in records],[])
check('configured folders without records',ct.empty_folders(cp.path_of_source_clones(),index['folders']),[])

print('\n--- references')
check('labels without a record',ct.add_labels(vocab),[])
check('compound names that do not resolve',ct.check_compound_names(vocab),[])
check('CMOR entries without a branded variable (lat_ti and lon_ti are missing in the sources)',
      sorted(problem.split('"')[1] for problem in ct.add_cmor_entries(vocab,cp.path_of_source_clones()/'cmor_tables'/'tables')),
      ['lat_ti-u-hs-u','lon_ti-u-hs-u'])

print(f'\n{len(failures)} checks failed {failures if failures else ""}')
sys.exit(1 if failures else 0)
