#!/usr/bin/env python3
"""Refresh rereleases.json — the explicit version re-release signal.

A re-release is an EXPLICIT version of a webapp:
  - a GitHub Release tag (releases.atom), or
  - a dated version heading/row in CHANGELOG.md (or docs/CHANGELOG.md).

Signals are merged per webapp and de-duplicated by version. Only entries
dated on or after the split baseline 2026-11-06 are counted. `VERSION` /
`.version` give the current version only, not a history. Pushes, commits
and branch activity without an explicit version are NOT counted. GAP slots
(no repo in data.json) get no invented count.

Output (compact, one record per mapped slot with data):
  apps[slot] = {c: current version, l: changelog path,
                g: {"YYYY-MM-DD|source": [versions...], ...}}
where source is gh (GitHub Release), cl (CHANGELOG.md) or gh+cl (both).

Writes rereleases.json only. data.json (registry, branches, GitHub Releases
per branch) is unchanged and stays the base dataset; index.html merges both
files at load. Never hand-edit rereleases.json.
"""
import concurrent.futures
import datetime
import html
import json
import pathlib
import re
import subprocess
import urllib.request

HERE = pathlib.Path(__file__).parent
OWNER = "unclehowell"
BASELINE = datetime.date(2026, 11, 6)
TODAY = datetime.date.today().isoformat()
CHANGELOG_PATHS = ["CHANGELOG.md", "docs/CHANGELOG.md", "CHANGELOG", "CHANGES.md"]
VERSION_PATHS = ["VERSION", ".version"]
MONTHS = {m: i + 1 for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun",
     "jul", "aug", "sep", "oct", "nov", "dec"])}
VERSION_RE = re.compile(r"\bv?(\d+\.\d+(?:\.\d+)*)\b")
ATOM_ENTRY = re.compile(r"<entry>(.*?)</entry>", re.S)
ATOM_TAG = re.compile(r"/releases/tag/([^\"<]+)")
ATOM_UPDATED = re.compile(r"<updated>(.*?)</updated>")


def fetch(url, timeout=20):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "cedwyn-releases/1"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read().decode("utf-8", "replace") if r.status == 200 else None
    except Exception:
        return None


def parse_date(text):
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})", text)
    if m:
        return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    m = re.search(r"(\d{1,2})\s+([A-Za-z]+)\.?,?\s+(\d{4})", text)
    if m:
        mon = MONTHS.get(m.group(2)[:3].lower())
        if mon:
            return datetime.date(int(m.group(3)), mon, int(m.group(1)))
    return None


def parse_changelog(text):
    """Return {version: date} for dated version headings or table rows."""
    out = {}
    for line in text.splitlines():
        m = re.match(r"^\s{0,3}#{1,4}\s+(.*)$", line)
        if m:
            heading = m.group(1)
            if "unreleased" in heading.lower():
                continue
            vm = VERSION_RE.search(heading)
            if not vm:
                continue
            version, date = vm.group(1), parse_date(heading)
        else:
            tm = re.match(r"^\|\s*v?(\d+\.\d+(?:\.\d+)*)\s*\|\s*([^|]*)\|?", line)
            if not tm:
                continue
            version, date = tm.group(1), parse_date(tm.group(2))
        if version and date and version not in out:
            out[version] = date
    return out


def parse_atom(text):
    """Return {version: date} from a releases.atom feed."""
    out = {}
    if not text:
        return out
    for block in ATOM_ENTRY.findall(text):
        tm = ATOM_TAG.search(block)
        if not tm:
            continue
        version = html.unescape(tm.group(1)).lstrip("vV")
        um = ATOM_UPDATED.search(block)
        date = parse_date(um.group(1)) if um else None
        if date and version not in out:
            out[version] = date
    return out


def get_repo(repo):
    info = {"changelog": None, "changelog_text": None, "version": None}
    for p in CHANGELOG_PATHS:
        t = fetch(f"https://raw.githubusercontent.com/{OWNER}/{repo}/main/{p}")
        if t:
            info["changelog"], info["changelog_text"] = p, t
            break
    for p in VERSION_PATHS:
        t = fetch(f"https://raw.githubusercontent.com/{OWNER}/{repo}/main/{p}")
        if t and t.strip():
            info["version"] = t.strip().splitlines()[0].strip()
            break
    info["atom"] = fetch(f"https://github.com/{OWNER}/{repo}/releases.atom")
    return repo, info


def version_key(v):
    return tuple(int(x) for x in re.findall(r"\d+", v))


def main():
    data = json.loads((HERE / "data.json").read_text())
    apps = data["apps"]
    repos = sorted({a["repo"] for a in apps if a.get("repo")})
    with concurrent.futures.ThreadPoolExecutor(8) as ex:
        live = dict(ex.map(get_repo, repos))

    out_apps = {}
    for a in apps:
        repo = a.get("repo")
        if not repo:
            continue
        key = str(a["slot"])
        info = live.get(repo, {})
        changelog = parse_changelog(info.get("changelog_text") or "")
        releases = parse_atom(info.get("atom"))
        merged = {}
        for version, date in changelog.items():
            if date >= BASELINE:
                merged.setdefault(version, [date, False, False])[1] = True
        for version, date in releases.items():
            if date >= BASELINE:
                merged.setdefault(version, [date, False, False])[2] = True
        groups = {}
        for v, (d, cl, gh) in merged.items():
            src = ("gh" if gh else "") + ("+cl" if cl and gh else ("cl" if cl else ""))
            groups.setdefault(d.isoformat() + "|" + src, []).append(v)
        g = {k: sorted(vs, key=version_key, reverse=True)
             for k, vs in sorted(groups.items(), reverse=True)}
        rec = {}
        if info.get("version"):
            rec["c"] = info["version"]
        if info.get("changelog"):
            rec["l"] = info["changelog"]
        if g:
            rec["g"] = g
        if rec:
            out_apps[key] = rec

    out = {"schema": "cedwyn-rereleases/1", "as_of": TODAY,
           "baseline": BASELINE.isoformat(), "apps": out_apps}
    (HERE / "rereleases.json").write_text(
        json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n")
    total = sum(sum(len(vs) for vs in v.get("g", {}).values()) for v in out_apps.values())
    ever = sum(1 for v in out_apps.values() if v.get("g"))
    print(f"rereleases.json: {total} explicit re-releases across {ever} webapps")


if __name__ == "__main__":
    main()
