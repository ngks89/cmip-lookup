## Functions to fetch the source repos and merge their records into one index.
import json
import subprocess

## STATIC
PROJECTS=('cmip7','cmip6plus','cmip6','emd')    ## priority when more than one has a record
LABEL_KINDS=('temporal_label','vertical_label','horizontal_label','area_label')
COMPOUND_PARTS=('table','variable','branding','frequency','region')    ## order within a compound name

## Run a git command inside a folder and return what it prints
##
## 14 Dec 2026

def run_git(repo_dir,*args):
    return subprocess.check_output(['git','-C',str(repo_dir)]+list(args),universal_newlines=True).strip()

## Check out one ref of a repo, cloning it first if needed
##
## INPUT:
## url: repository URL
## ref: branch, tag or full commit SHA
## repo_dir: folder of the clone
## OUTPUT: full SHA of the checked-out commit
##
## 14 Dec 2026

def fetch_repo(url,ref,repo_dir):
    if not (repo_dir/'.git').exists():
        repo_dir.mkdir(parents=True,exist_ok=True)
        run_git(repo_dir,'init','--quiet')
        run_git(repo_dir,'remote','add','origin',url)
    run_git(repo_dir,'fetch','--quiet','--depth','1','origin',ref)
    run_git(repo_dir,'checkout','--quiet','--force','--detach','FETCH_HEAD')
    return run_git(repo_dir,'rev-parse','HEAD')

## Read every record of one vocabulary folder
##
## OUTPUT: {id: record without '@context'}; empty if the folder does not exist
## NOTE: the id is the file name; 000_context files are skipped
##
## 14 Dec 2026

def load_folder(folder):
    records={}
    for path in sorted(folder.glob('*.json')):
        if path.name.startswith('000_'):
            continue
        record=json.loads(path.read_text(encoding='utf-8'))
        record.pop('@context',None)
        records[path.stem]=record
    return records

## Lay the project records over the universe records with the same id
##
## INPUT:
## universe_records: {id: record}
## project_records: {project: {id: record}}, highest priority first
## OUTPUT: {id: {'src': repos holding it, 'data': universe fields with the first project's over them,
##               'replaced': universe values that project overrides,
##               'also': {later project: its fields that differ from data}}}
##
## 14 Dec 2026

def merge_records(universe_records,project_records):
    rec_ids=set(universe_records)
    for records in project_records.values():
        rec_ids.update(records)
    merged={}
    for rec_id in sorted(rec_ids):
        universe=universe_records.get(rec_id,{})
        own={project:records[rec_id] for project,records in project_records.items() if rec_id in records}
        primary=next(iter(own.values()),{})
        src=['universe'] if rec_id in universe_records else []
        entry={'src':src+list(own),'data':{**universe,**primary}}
        replaced={}
        for key,value in primary.items():
            if key in universe and universe[key]!=value:
                replaced[key]=universe[key]
        if replaced:
            entry['replaced']=replaced
        also={}
        for project,record in list(own.items())[1:]:
            differing={key:value for key,value in record.items() if key not in entry['data'] or entry['data'][key]!=value}
            if differing:
                also[project]=differing
        if also:
            entry['also']=also
        merged[rec_id]=entry
    return merged

## Map every lower-case id and drs_name of a vocabulary to a record id
##
## NOTE: CMIP7 records win over universe-only ones; an id wins over a drs_name
##
## 14 Dec 2026

def name_index(records):
    ids_by_name={}
    for in_cmip7 in (False,True):    ## later entries overwrite earlier ones
        selected=[rec_id for rec_id,entry in records.items() if ('cmip7' in entry['src'])==in_cmip7]
        for rec_id in selected:
            drs_name=records[rec_id]['data'].get('drs_name')
            if drs_name:
                ids_by_name[drs_name.lower()]=rec_id
        for rec_id in selected:
            ids_by_name[rec_id.lower()]=rec_id
    return ids_by_name

## Attach the description of each of the four labels to the branded variables
##
## OUTPUT: list of messages for labels with no record
##
## 14 Dec 2026

def add_labels(vocab):
    problems=[]
    for rec_id,entry in vocab['branded_variable'].items():
        labels={}
        for kind in LABEL_KINDS:
            value=entry['data'].get(kind)
            if value is None:
                continue
            if value not in vocab[kind]:
                problems.append(f'{rec_id}: {kind} "{value}" has no record')
                continue
            label=vocab[kind][value]['data']
            labels[kind]={'id':value,'name':label.get('drs_name') or value,'description':label.get('description','')}
        if labels:
            entry['labels']=labels
    return problems

## Split a compound name, e.g. atmos.tas.tavg-h2m-hm-is.mon.grl
##
## OUTPUT: {part name: value}, or None if it does not have five parts
##
## 14 Dec 2026

def split_compound_name(name):
    values=name.split('.')
    if len(values)!=len(COMPOUND_PARTS):
        return None
    return dict(zip(COMPOUND_PARTS,values))

## Check that every registered compound name follows table.variable.branding.frequency.region
##
## OUTPUT: list of messages for names or parts that do not
##
## 14 Dec 2026

def check_compound_names(vocab):
    names_of={part:name_index(vocab[part]) for part in ('table','variable','frequency','region')}
    problems=[]
    for rec_id,entry in vocab['branded_variable'].items():
        for name in entry['data'].get('compound_name',[]):
            parts=split_compound_name(name)
            if parts is None:
                problems.append(f'{rec_id}: compound name "{name}" does not have five parts')
                continue
            for part,ids_by_name in names_of.items():
                if parts[part].lower() not in ids_by_name:
                    problems.append(f'{rec_id}: {part} "{parts[part]}" in "{name}" has no record')
            if f'{parts["variable"]}_{parts["branding"]}'.lower()!=rec_id:
                problems.append(f'{rec_id}: compound name "{name}" names another branded variable')
    return problems

## Merge all configured vocabularies from the clones
##
## INPUT:
## clone_dir: folder holding one clone per repo key
## folders: {vocabulary: {repo key: folder name}}
## OUTPUT: {vocabulary: merged records}
##
## 14 Dec 2026

def build_vocab(clone_dir,folders):
    vocab={}
    for name,folder in folders.items():
        universe_records={}
        if 'universe' in folder:
            universe_records=load_folder(clone_dir/'universe'/folder['universe'])
        project_records={}
        for project in PROJECTS:
            if project in folder:
                project_records[project]=load_folder(clone_dir/project/folder[project])
        vocab[name]=merge_records(universe_records,project_records)
    return vocab

## Configured folders that hold no record, e.g. after a source repo renames one
##
## 14 Dec 2026

def empty_folders(clone_dir,folders):
    empty=[]
    for folder in folders.values():
        for repo,name in folder.items():
            if not load_folder(clone_dir/repo/name):
                empty.append(f'{repo}/{name}')
    return empty

## Attach the CMOR table entries to their branded variables
##
## INPUT:
## vocab: merged vocabularies
## table_dir: 'tables' folder of cmip7-cmor-tables
## OUTPUT: list of messages for entries with no branded variable record
## NOTE: only the tables CMIP7-CVs lists are variable tables (not grids, coordinates, ...)
##
## 14 Dec 2026

def add_cmor_entries(vocab,table_dir):
    cmip7_tables={rec_id for rec_id,entry in vocab['table'].items() if 'cmip7' in entry['src']}
    problems=[]
    for path in sorted(table_dir.glob('CMIP7_*.json')):
        table=json.loads(path.read_text(encoding='utf-8'))
        if table['Header'].get('table_id','').lower() not in cmip7_tables:
            continue
        for name,fields in table['variable_entry'].items():
            entry=vocab['branded_variable'].get(name.lower())
            if entry is None:
                problems.append(f'{path.name}: "{name}" has no branded variable record')
                continue
            entry.setdefault('cmor',{})[path.name]=fields
    return problems
