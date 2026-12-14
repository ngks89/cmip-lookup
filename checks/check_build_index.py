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
merged=ct.merge_records({'a':{'x':1,'y':2},'b':{'x':3}},
                        {'cmip7':{'a':{'y':5},'c':{'x':4}},'cmip6plus':{'a':{'z':9,'w':[]}},'cmip6':{'a':{'y':7}}})
check('a project that disagrees gets its own version',[[version['projects'],version['data']] for version in [merged['a']]+merged['a']['others']],
      [[['cmip7'],{'x':1,'y':5}],[['cmip6plus'],{'x':1,'y':2,'z':9,'w':[]}],[['cmip6'],{'x':1,'y':7}]])
check('the universe value a project replaces is kept',merged['a']['replaced'],{'y':2})
shared=ct.merge_records({'a':{'x':1}},{'cmip7':{'a':{}},'cmip6':{'a':{'z':9,'w':[]}}})['a']
check('a project that only adds a field shares the version',[shared['projects'],shared['extra'],'others' in shared],
      [['cmip7','cmip6'],{'cmip6':{'z':9}},False])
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
versions={project:version['data'] for version in [historical]+historical['others'] for project in version['projects']}
check('historical has one version per project',[version['projects'] for version in [historical]+historical['others']],
      [['cmip7'],['cmip6plus'],['cmip6']])
check('historical: CMIP7 end date, CMIP6 end year, neither on the other',
      [versions['cmip7'].get('end_timestamp'),versions['cmip7'].get('end_year'),versions['cmip6'].get('end_timestamp'),versions['cmip6'].get('end_year')],
      ['2021-12-31',None,None,2014])
amon_table=vocab['table']['amon']['cmip6_table']
check('CMIP6 table Amon: realm, frequency, holds tas',[amon_table['realm'],amon_table['frequency'],'tas' in amon_table['variable_entry']],
      [['atmos','atmosChem'],['mon','monC'],True])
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
        universe=source.get('universe',{}).get(rec_id,{})
        versions=[entry]+entry.get('others',[])
        placed=[project for version in versions for project in version['projects']]
        if entry['src']!=holding or sorted(placed)!=sorted(repo for repo in holding if repo!='universe'):
            wrong.append(rec_id)
        if not placed and entry['data']!=universe:
            wrong.append(rec_id)
        ## every filled field of each project's view must be on its version, in 'data' or in 'extra'
        for version in versions:
            for project in version['projects']:
                view={**universe,**source[project][rec_id]}
                shown={**version['data'],**version.get('extra',{}).get(project,{})}
                if any(shown.get(key)!=value for key,value in ct.filled_fields(view).items()):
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
unmatched={problem.split('"')[1] for problem in ct.add_cmor_entries(vocab,cp.path_of_source_clones()/'cmor_tables'/'tables')}
## lat_ti and lon_ti are known gaps in the sources; a fix upstream must not fail the check
check('new CMOR entries without a branded variable',sorted(unmatched-{'lat_ti-u-hs-u','lon_ti-u-hs-u'}),[])

print(f'\n{len(failures)} checks failed {failures if failures else ""}')
sys.exit(1 if failures else 0)
