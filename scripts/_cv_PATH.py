## Paths used by the build and check scripts, all relative to the repository root.
from pathlib import Path

## Repository root
##
## 14 Dec 2026

def path_of_repo():
    return Path(__file__).resolve().parent.parent

## Settings file: source repos, refs and vocabularies to index
##
## 14 Dec 2026

def path_of_sources_config():
    return path_of_repo()/'sources.json'

## Folder the source repos are cloned into (not committed)
##
## 14 Dec 2026

def path_of_source_clones():
    return path_of_repo()/'sources'

## Generated index read by the web page (not committed)
##
## 14 Dec 2026

def path_of_index():
    return path_of_repo()/'site'/'data'/'index.json'
