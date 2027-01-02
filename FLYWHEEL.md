# The Release Machine flywheel

Owner direction 27 Dec 2026: every webapp has its own flywheel keeping it
updated; catalogue records are the central database; each webapp keeps its
own backend slice, synced one way, no hand copies; client-side cache plus
backend for speed; the union of slices rebuilds the centre; every webapp
needs a working github.io fallback for when bucklerfamily.estate is down.

## This webapp's slice
- Backend: `data.json` (71 slots, branches, GitHub Releases per branch)
  plus `rereleases.json` (explicit re-release signal: `c` current version,
  `l` CHANGELOG path, `g` re-release entries grouped by date and source
  per slot). `index.html` loads both, merges them,
  caches the last good merged copy on the visitor's device, and shows the
  snapshot age — so a stale copy cannot pass as current.
- `slice.json` is generated from `data.json` by `sync_slice.py`, never
  hand-edited. It holds no catalogue (EV) payloads because this webapp
  cites none (checked 27 Dec 2026); it holds the full registry rows and
  GitHub Releases history, hashed per app. Folding `rereleases.json` into
  the slice is queued for the next release (+0.0.1) after this release
  merges.
- Registry fields (slot, title, path, repo) are central-owned. Corrections
  flow centre → `data.json` → `slice.json` in one pass.

## Re-release signal (v1.0.0, 1 Jan 2027)
An explicit re-release is a GitHub Release tag (`releases.atom`) or a dated
version heading/row in `CHANGELOG.md` (`docs/CHANGELOG.md`), merged per
webapp and de-duplicated by version, dated on or after the split baseline
2026-11-06. `VERSION` / `.version` give the current version only. Pushes,
commits and branch activity are not counted. 4 GAP slots keep no invented
count.

## Keeping it updated (weekly, or after any agent publishes a release)
1. Run `python3 refresh_rereleases.py`. It fetches, per mapped repo, the
   CHANGELOG version headings, `VERSION`/`.version` and `releases.atom`;
   it merges and de-duplicates the signals and writes `rereleases.json`.
   Never hand-edit `rereleases.json`, `data.json` or `slice.json`.
2. Reconcile: rereleased + not rereleased + GAP = 71 slots; tile totals are
   computed from the data, never typed. Chase the 4 GAP slots (7, 50, 59,
   71 at 1 Jan 2027) for a repo mapping.
3. Refresh `data.json` (branches, GitHub Releases per branch) separately
   when needed, then regenerate `slice.json` (`python3 sync_slice.py`).
4. Publish in the one approval bundle; verify the rendered
   https://bucklerfamily.estate/releases/ (totals, a filter, a modal)
   before calling it live. Refresh the github.io mirror from the same
   files (root: `index.html`, `data.json`, `rereleases.json`,
   `slice.json`) and verify it rendered too.
5. Lodge the run and any GAP/mapping finding as an issue in
   unclehowell/cedwyn-releases in the same bundle.

## Cloudflare preview (PR #8)
- Current version URL (2 Jan 2027): https://4565ef1e-cedwyn-releases-preview.cedwyn-labs.workers.dev/; stable host: https://cedwyn-releases-preview.cedwyn-labs.workers.dev/.
- The preview is pinned to `3389da13c7cb9a14dbad74f39e51f78f79f463eb`. External browser check returned HTTP 200, title `Releases · Buckler Family Estate` and the expected `x-preview-commit` marker. The Worker has no resource bindings or custom routes.
- The primary-account preview was retired after the replacement was verified. No production zone, apex route or data store was moved.

## Fallback mirror
Publish this repo's root (`index.html`, `data.json`, `rereleases.json`,
`slice.json`) as the github.io mirror so visitors land somewhere working
when the apex is down (Cloudflare quota, 27 Dec 2026). Links home and to
each webapp are absolute bucklerfamily.estate URLs, data files are
relative, and the theme falls back without the shared header script, so the
same files serve on both. Apex-down redirect itself is a router/registry
job outside this repo; this webapp's part is a current mirror to land on.
