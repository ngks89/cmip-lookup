# cmip-lookup

A static lookup page for the CMIP controlled vocabularies (CMIP7, CMIP6Plus
and CMIP6) and model documentation. Type a variable (`tas`), a
branded variable (`tas_tavg-h2m-hm-is`), a compound name
(`atmos.tas.tavg-h2m-hm-is.mon.grl`), a frequency, an experiment, a model or a
label and it shows the official record, with links to the source files at the
exact commits used. Plain words (`sea ice thickness`) list the entries whose
long name, standard name or description contains all of them, best first.
Filters answer reverse questions, such as which monthly
atmosphere variables have a given vertical label. Each entry is marked with the
projects that use it (`CMIP7`, `CMIP6Plus`, `CMIP6`, `EMD`) or `universe only`.

Site: https://ngks89.github.io/cmip-lookup/

## Build locally

Needs Python 3.6 or later and git, with no extra packages.

```bash
python3 scripts/build_index.py          # clones the sources, writes site/data/index.json
cd site && python3 -m http.server 8000  # then open http://localhost:8000/
```

The repositories, their refs and the vocabularies to index are set in
[sources.json](sources.json); each follows the latest state of its data branch.
Universe and CMIP7 refs can be given for one build, for example to pin
CMIP7-CVs while testing (a commit
needs its full SHA):
`python3 scripts/build_index.py main a58b199f1b377e2456c828a29380759da444376d`

Checks:

```bash
python3 checks/check_build_index.py               # build functions and built index
python3 checks/check_repo_files.py                # licence, attribution, no source data in git
python3 checks/check_site_browser.py screenshots  # page in headless Firefox (Python 3.9+, selenium)
python3 checks/check_live_site.py https://ngks89.github.io/cmip-lookup/  # published site matches this build
```

## Deploy

In the GitHub repository set Settings > Pages > Source to **GitHub Actions**.
[The workflow](.github/workflows/pages.yml) then builds and deploys:

- on every push to `main`, with the refs in `sources.json`;
- by hand (Actions > Run workflow), optionally with other refs;
- every Monday, against the latest state of every source repository.

GitHub switches off scheduled workflows in a public repository
after 60 days without activity; re-enable it in the Actions tab.

## Data

Content shown by this tool is derived from these repositories:

| Source | Branch | Licence |
|---|---|---|
| [WCRP-universe](https://github.com/WCRP-CMIP/WCRP-universe) | `main` | CC BY 4.0, (c) WCRP-CMIP |
| [CMIP7-CVs](https://github.com/WCRP-CMIP/CMIP7-CVs) | `main` | CC BY 4.0, (c) WCRP-CMIP |
| [CMIP6Plus_CVs](https://github.com/WCRP-CMIP/CMIP6Plus_CVs) | `esgvoc` | CC BY 4.0, (c) WCRP-CMIP |
| [CMIP6_CVs](https://github.com/WCRP-CMIP/CMIP6_CVs) | `esgvoc` | CC BY 4.0, (c) WCRP-CMIP |
| [cmip7-cmor-tables](https://github.com/WCRP-CMIP/cmip7-cmor-tables) | `main` | BSD 3-Clause, (c) 2025 Matthew Mizielinski |
| [cmip6-cmor-tables](https://github.com/PCMDI/cmip6-cmor-tables) | `main` | BSD 3-Clause, (c) 2017 PCMDI |
| [Essential-Model-Documentation](https://github.com/WCRP-CMIP/Essential-Model-Documentation) | `src-data` | no licence stated in that repository |

The CC BY 4.0 licence is at
[creativecommons.org](https://creativecommons.org/licenses/by/4.0/). The build
publishes the BSD 3-Clause notices with the site. This tool reformats and merges
the records but does not change the source records.

Each project's fields are laid over the universe ones. Where projects disagree,
each gets its own entry, such as `historical (CMIP7)` and `historical (CMIP6)`,
and any universe value a project replaces is still shown. Errors in the records should be reported to the
source repositories. The source files and the generated index are not stored in
this repository.

## Licence

The code is [MIT](LICENSE) licensed. The licence does not cover the data.
