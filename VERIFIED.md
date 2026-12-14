# Verified

Only the user changes a `No` to `Yes`.

| File | Verified | Machine check |
|---|---|---|
| `sources.json` | No | Both repos fetched and built at the pinned commit and at latest `main`. |
| `scripts/_cv_PATH.py` | No | Used by the build and all three checks. |
| `scripts/_cv_toolbox.py` | No | `checks/check_build_index.py`. |
| `scripts/build_index.py` | No | `checks/check_build_index.py`; 0 unresolved references. |
| `scripts/run.sh` | No | Not run (never submitted to Slurm; compute-node access to github.com untested). |
| `site/index.html` | No | `checks/check_site_browser.py` (Firefox 153, wide and 390 px). |
| `.github/workflows/pages.yml` | No | YAML parses; not run on GitHub. |

## Checks

| Script | What it tests |
|---|---|
| `checks/check_build_index.py` | Build functions, expected `tas` records, every record against its source files, references. |
| `checks/check_repo_files.py` | Licence, attribution, ignored paths, no copy of a source JSON file. |
| `checks/check_site_browser.py` | Queries, links, suggestions, filters and phone width in headless Firefox. |
