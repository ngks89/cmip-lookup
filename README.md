# cmip-lookup

A static lookup page for the CMIP7 controlled vocabularies. Type a variable
(`tas`), a branded variable (`tas_tavg-h2m-hm-is`), a compound name
(`atmos.tas.tavg-h2m-hm-is.mon.grl`), a frequency, an experiment or a label and
it shows the official record, with a link to the source file at the exact
commit used. Filters answer reverse questions, such as which monthly
atmosphere variables have a given vertical label. Entries are marked `CMIP7` or
`universe only`.

Site (once Pages is enabled): https://ngks89.github.io/cmip-lookup/

## Build locally

Needs Python 3.6 or later and git, with no extra packages.

```bash
python3 scripts/build_index.py          # clones the sources, writes site/data/index.json
cd site && python3 -m http.server 8000  # then open http://localhost:8000/
```

The repositories, their refs and the vocabularies to index are set in
[sources.json](sources.json). CMIP7-CVs is pinned to a commit there for
development and testing. Refs can also be given for one build, as
`python3 scripts/build_index.py main main` (universe first; a commit needs its
full SHA).

Checks:

```bash
python3 checks/check_build_index.py               # build functions and built index
python3 checks/check_repo_files.py                # licence, attribution, no source data in git
python3 checks/check_site_browser.py screenshots  # page in headless Firefox (Python 3.9+, selenium)
```

## Deploy

In the GitHub repository set Settings > Pages > Source to **GitHub Actions**.
[The workflow](.github/workflows/pages.yml) then builds and deploys:

- on every push to `main`, with the refs in `sources.json`;
- by hand (Actions > Run workflow), optionally with other refs;
- every Monday, against the latest `main` of both source repositories.

A push therefore returns the site to the refs in `sources.json` until the next
weekly build. GitHub switches off scheduled workflows in a public repository
after 60 days without activity; re-enable it in the Actions tab.

## Data

Content shown by this tool is derived from
[WCRP-universe](https://github.com/WCRP-CMIP/WCRP-universe) and
[CMIP7-CVs](https://github.com/WCRP-CMIP/CMIP7-CVs), (c) WCRP-CMIP, licensed
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This tool reformats
and merges it but does not change the source records.

Where both repositories have a record, the CMIP7-CVs fields are laid over the
universe ones, and any universe value replaced in this way is still shown on the
page. Errors in the records should be reported to the source repositories. The
source files and the generated index are not stored in this repository.

## Licence

The code is [MIT](LICENSE) licensed. The licence does not cover the data.
