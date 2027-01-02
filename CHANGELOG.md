# Changelog — The Release Machine (cedwyn-releases)

## [Unreleased]

### Changed
- On 2 Jan 2027, the isolated PR #8 preview moved to the separate `cedwyn-labs` Cloudflare account. New version URL: https://4565ef1e-cedwyn-releases-preview.cedwyn-labs.workers.dev/; external check returned HTTP 200 with the expected page title and pinned commit marker `3389da13`. The former primary-account preview Worker was removed only after verification. No apex, DNS or production route changed.


All notable changes to this webapp (slot 40 of 71, `/releases/`).
Format: version, date, then what changed. Each release bumps +0.0.1.

## [1.0.0] - 2027-01-01

### Changed — real re-release signal
- Re-release counts now use an **explicit version signal**, not last push
  date and not GitHub Releases alone:
  - a GitHub Release tag (`releases.atom`), or
  - a dated version heading/row in `CHANGELOG.md` (or `docs/CHANGELOG.md`).
  Both are merged per webapp, de-duplicated by version, and only entries
  dated on or after the split baseline (2026-11-06) are counted.
  Commits, pushes and branch activity without an explicit version are not
  counted. GAP slots (no repo) keep no invented count.
- `VERSION` / `.version` give the current version shown per webapp.
- New counts on 1 Jan 2027: **209** explicit re-releases across **34**
  webapps; **33** mapped webapps have no explicit re-release; **4** GAP.
  The old GitHub-Releases-only snapshot showed 10 releases across 3 webapps.
- Grid: each of the 71 webapps has a bar (gauge) scaled to its explicit
  re-release count; cards now show the current version and pill wording
  "Rereleased" / "No explicit rerelease".
- Modal: lists every explicit re-release with version, date, source
  (GitHub Release and/or CHANGELOG.md) and link, plus current version.
  The GitHub Releases per branch chart stays.
- `index.html` now loads `data.json` (registry, branches, GitHub Releases
  per branch) and `rereleases.json` (explicit signal), merges them, and
  caches the last good merged copy on the device. No embedded `DATA` copy,
  so the two data files cannot drift from the page. `data.json` and
  `slice.json` are unchanged in this PR.

### Added
- `rereleases.json`: explicit re-release signal (compact; 45 slots with
  data, `c`/`l`/`g` records, 209 entries).
- `refresh_rereleases.py`: repeatable refresh of `rereleases.json` from
  live repos (CHANGELOG, `VERSION`/`.version`, `releases.atom`).
- `VERSION`: 1.0.0.
- `agent.md`: rigid SOP, WebMCP guardrails and rollback plan.
- `CHANGELOG.md`: this file.

### Updated
- `README.md` and `FLYWHEEL.md`: new signal, counts, refresh step, slice
  note.

### Verified (1 Jan 2027)
- `python3 refresh_rereleases.py`: exit 0;
  `209 explicit re-releases across 34 webapps`; 71 app records; GAP slots
  7, 50, 59, 71 have empty lists and no current version.
- `node --check` on the page script: pass.
- Browser render (headless Chromium, preview host, local static server):
  title `Releases · Buckler Family Estate`; 71 cards; 71 gauges; 34 bars
  wider than 0%; 37 at 0% (33 no explicit re-release + 4 GAP); stats
  209 / 34 / 33 / 4 / 84 (Virtual Tour · Wales); filter `ever` shows
  "Showing 34 of 71 webapps (ever)"; Dartboard modal: 10 explicit
  re-releases with sources and release links; Wales modal: 84 CHANGELOG
  entries with CHANGELOG link. Only 404s are apex-only
  `/_cedwyn/ghf/ghf-boot.js` and `favicon.ico`.
- External preview render (1 Jan 2027, public Cloudflare URL
  https://4565ef1e-cedwyn-releases-preview.cedwyn-labs.workers.dev/ , no VM link):
  title `Releases · Buckler Family Estate`; 71 cards; 71 gauges (34 wider
  than 0%, 37 at 0%); stats 209 / 34 / 33 / 4 / 84; `Showing 71 of 71
  webapps.`; Dartboard modal 10 entries with sources; Wales modal 84
  entries, `0.54.0` dated `2026-12-28`, CHANGELOG link; `/nope` 404.
  Served by Worker `cedwyn-releases-preview` pinned to PR head
  `3389da13c7cb9a14dbad74f39e51f78f79f463eb`; Cloudflare Pages project
  creation was blocked by the account project limit (error 8000027).
- Not checked: the live `https://bucklerfamily.estate/releases/` page and
  the github.io mirror (need merge + deploy, which are gated).
