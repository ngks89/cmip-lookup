# State

## Progress

- 18 Dec 2026: plain-text search added to the page (local, not pushed); `checks/check_site_browser.py` passes with it (0 failed).
- 14 Dec 2026: pushed `12f7bea` (new title, Contents tab); workflow succeeded and `checks/check_live_site.py` passed on the live site.
- 14 Dec 2026: pushed `7450a8f` (seven sources, separate entries per project, CMIP6 table lines); workflow succeeded and `checks/check_live_site.py` passed on the live site.
- 14 Dec 2026: pushed `f2c3284` to `main` (user asked); workflow run succeeded and https://ngks89.github.io/cmip-lookup/ matches the local build.
- 14 Dec 2026: build script, page, workflow, README and checks written; build and checks pass on the pinned CMIP7-CVs commit and on the latest `main`.

## Decisions

- 18 Dec 2026: a query with no exact match also searches words (user asked for text to variable). Every word must start a word in a name field (`long_name`, `standard_name`, `cf_standard_name`, labels; score 2) or a description or comment (score 1); the whole phrase in a name field adds its word count. All vocabularies are searched, 50 best shown. Plain matching, no synonyms or stemming.
- 14 Dec 2026: keep the weekly rebuild (Mondays 05:17 UTC); not changed to daily (user).
- 14 Dec 2026: title is "CMIP vocabulary lookup", and the counts table moved to a "Contents" tab (`?tab=contents`) (user: more than CMIP7 is covered; the table adds little on the front page).
- 14 Dec 2026: projects that disagree get separate entries (user). Two projects share an entry only if the later one states every field the first shows with the same value (`type` and JSON-LD keys aside); fields it adds are listed under its name.
- 14 Dec 2026: CMIP6 table lines ("monthly means of ...") come from PCMDI/cmip6-cmor-tables, a seventh source (user asked `Amon` to say this; the CVs hold only the name). Realm codes are put into words in the page.
- 14 Dec 2026: push everything, including EMD, which states no licence (user, after being told).
- 14 Dec 2026: added CMIP6_CVs, CMIP6Plus_CVs (`esgvoc` branches, same layout as CMIP7-CVs), cmip7-cmor-tables and Essential-Model-Documentation (`src-data`, where the model records are) (user asked).
- 14 Dec 2026: CMOR table entries are attached to branded variables; `grids`, coordinate and formula files are left out. Two entries (`lat_ti`, `lon_ti`) have no branded variable.
- 14 Dec 2026: EMD model ids use hyphens and universe ones underscores; they are left as separate entries rather than guessed to be the same.
- 14 Dec 2026: repo key `cvs` renamed `cmip7`. The build now stops if a configured folder is empty.
- 14 Dec 2026: a universe-only table, realm, frequency, label or region now says it is not part of CMIP7 and links the CMIP7 entries (user: `Amon` returned only `Amon`). Open: whether to add the CMIP6 to CMIP7 name mapping from the CMIP7 Data Request, a third source.
- 14 Dec 2026: `reference` vocabulary added: newer CMIP7-CVs activities cite references by id instead of giving URLs.
- 14 Dec 2026: latest CMIP7-CVs gives branded `realm` and `long_name` as lists and `comment` in place of `description`; the page accepts a value or a list.
- 14 Dec 2026: `sources.json` now follows latest `main` for both repos (user: the site should show the latest available). Replaces the pin and the open question below.
- 14 Dec 2026: push to `main` builds the refs in `sources.json`; the weekly run forces latest `main` whatever that file says.
- 14 Dec 2026: vocabularies indexed are those listed in `sources.json`. Added to the ones asked for: `activity` and `data_coordinate` (experiments and dimensions refer to them), `source` and `institution` (common lookups). `grid_label`, grid and file-name vocabularies left out.
- 14 Dec 2026: one `index.json` (5 MB, 0.43 MB gzipped), not split.
- 14 Dec 2026: universe values that CMIP7-CVs overrides are kept in the index and shown, so source fields stay visible unchanged.
- 14 Dec 2026: compound names are read as `table.variable.branding.frequency.region`; the first part is matched to `table`, not `realm` (10 land-ice names differ from their realm). Region is matched on `drs_name`, CMIP7 record first.
- 14 Dec 2026: output goes to `site/data/`, not the current directory as in the exstorms style, because the page and the workflow need a fixed place.
- 14 Dec 2026: Python 3.6 compatible, so the build runs with the system `python3`.
- 14 Dec 2026: removed `/site` (mkdocs default) from `.gitignore`; it hid `site/index.html`.
- 14 Dec 2026: GitHub user `ngks89` and repository `cmip-lookup` taken from the existing `origin` remote; the existing MIT `LICENSE` is kept.
- 14 Dec 2026: `CLAUDE.md` and `CLAUDE_instruction.md` not committed (local paths and a private link; the repository will be public).
