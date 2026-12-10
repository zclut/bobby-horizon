#!/usr/bin/env python3
"""Prints `<nightly name> <build commit>` for the newest Horizon Nightly that has a published SDK.

A native mod can only be built for a build whose `sdk-<commit>` release exists: not every
Nightly gets one. Reads GitHub's public API (set GITHUB_TOKEN for a higher rate limit).
Standard library only.

Usage: tools/latest-nightly.py [--pages N] [--tag nightly-YYYY-MM-DD | --commit SHA]
  --tag     resolve that Nightly instead of the newest; fails if it has no SDK.
  --commit  a build by its full commit, e.g. one a later Nightly of the same day displaced
            (it keeps its SDK but loses its tag). Prints it as the launcher names it,
            `nightly-<date>-<short commit>`.
"""
import json
import os
import re
import sys
import urllib.error
import urllib.request

API = "https://api.github.com/repos/horizon-rust/horizon"
NIGHTLY = re.compile(r"^nightly-(\d{4}-\d{2}-\d{2})(?:-[0-9a-f]+)?$")


def get(url: str):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "bobby-horizon-ci"})
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def has_sdk(commit: str) -> bool:
    try:
        get(f"{API}/releases/tags/sdk-{commit}")
        return True
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False
        raise


def main() -> int:
    pages = int(sys.argv[sys.argv.index("--pages") + 1]) if "--pages" in sys.argv else 5
    tag = sys.argv[sys.argv.index("--tag") + 1] if "--tag" in sys.argv else None
    commit = sys.argv[sys.argv.index("--commit") + 1] if "--commit" in sys.argv else None
    if commit is not None:
        if not re.fullmatch(r"[0-9a-f]{40}", commit):
            print(f"not a full commit: {commit!r}", file=sys.stderr)
            return 2
        if not has_sdk(commit):
            print(f"{commit[:7]} has no SDK: native mods cannot be built for it", file=sys.stderr)
            return 1
        sdk = get(f"https://github.com/horizon-rust/horizon/releases/download/sdk-{commit}/sdk.json")
        print(f"nightly-{sdk['build']['date']}-{commit[:7]}", commit)
        return 0
    if tag is not None:
        if not NIGHTLY.match(tag):
            print(f"not a Nightly tag: {tag!r}", file=sys.stderr)
            return 2
        rel = get(f"{API}/releases/tags/{tag}")
        asset = next((a for a in rel["assets"] if a["name"] == "sdk.json"), None)
        if asset is None:
            print(f"{tag} has no sdk.json", file=sys.stderr)
            return 1
        commit = get(asset["browser_download_url"])["build"]["commit"]
        if not has_sdk(commit):
            print(f"{tag} ({commit[:7]}) has no SDK: native mods cannot be built for it", file=sys.stderr)
            return 1
        print(tag, commit)
        return 0
    nightlies = []
    for page in range(1, pages + 1):
        batch = get(f"{API}/releases?per_page=100&page={page}")
        if not batch:
            break
        for rel in batch:
            m = NIGHTLY.match(rel["tag_name"])
            if m and not rel.get("draft"):
                nightlies.append((m.group(1), rel["published_at"], rel))
    # Newest first: by the name's date, then by publication within a day.
    nightlies.sort(key=lambda n: (n[0], n[1]), reverse=True)
    for _, _, rel in nightlies:
        asset = next((a for a in rel["assets"] if a["name"] == "sdk.json"), None)
        if asset is None:
            continue
        commit = get(asset["browser_download_url"])["build"]["commit"]
        if has_sdk(commit):
            print(rel["tag_name"], commit)
            return 0
        print(f"{rel['tag_name']} ({commit[:7]}): no SDK, skipped", file=sys.stderr)
    print("no Nightly with an SDK found", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
