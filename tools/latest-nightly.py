#!/usr/bin/env python3
"""Prints `<name> <build commit>` for the newest Horizon build a native mod can be built for.

A native mod builds only against a build whose signed SDK is published where
`cargo horizon-mod` and the launcher fetch it (https://dl.playhorizon.dev/sdk-<commit>/).
Not every Nightly has one: a release `sdk-<commit>` can exist on GitHub with a signature
that does not verify, and then the mirror does not carry it. A Nightly displaced by a later
one of the same day loses its tag but keeps its SDK. So this walks the `sdk-<commit>`
releases, newest first, and keeps the first one the mirror serves.

The name is the one the launcher gives that build's game version: `nightly-<date>-<short>`.
Reads GitHub's public API (set GITHUB_TOKEN for a higher rate limit). Standard library only.

Usage: tools/latest-nightly.py [--pages N] [--tag nightly-YYYY-MM-DD | --commit SHA]
  --tag     that Nightly's build instead of the newest; fails if its SDK is not served.
  --commit  a build by its full commit; fails if its SDK is not served.
"""
import json
import os
import re
import sys
import urllib.error
import urllib.request

API = "https://api.github.com/repos/horizon-rust/horizon"
MIRROR = os.environ.get("HORIZON_SDK_BASE", "https://dl.playhorizon.dev").rstrip("/")
NIGHTLY = re.compile(r"^nightly-\d{4}-\d{2}-\d{2}(?:-[0-9a-f]+)?$")
SDK = re.compile(r"^sdk-([0-9a-f]{40})$")


def request(url: str, method: str = "GET"):
    req = urllib.request.Request(url, method=method, headers={"Accept": "application/vnd.github+json", "User-Agent": "bobby-horizon-ci"})
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        req.add_header("Authorization", f"Bearer {token}")
    return urllib.request.urlopen(req, timeout=60)


def get(url: str):
    with request(url) as r:
        return json.load(r)


def served(commit: str) -> bool:
    """The SDK's signed sums are on the mirror the tools read."""
    try:
        with request(f"{MIRROR}/sdk-{commit}/SHA256SUMS", "HEAD"):
            return True
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False
        raise


def name_of(commit: str) -> str:
    sdk = get(f"{MIRROR}/sdk-{commit}/sdk.json")
    return f"nightly-{sdk['build']['date']}-{commit[:7]}"


def resolve(commit: str) -> int:
    if not served(commit):
        print(f"{commit[:7]}: its SDK is not on {MIRROR}: native mods cannot be built for it", file=sys.stderr)
        return 1
    print(name_of(commit), commit)
    return 0


def main() -> int:
    args = sys.argv[1:]
    opt = lambda k: args[args.index(k) + 1] if k in args else None
    pages = int(opt("--pages") or 5)
    if (tag := opt("--tag")) is not None:
        if not NIGHTLY.match(tag):
            print(f"not a Nightly tag: {tag!r}", file=sys.stderr)
            return 2
        rel = get(f"{API}/releases/tags/{tag}")
        asset = next((a for a in rel["assets"] if a["name"] == "sdk.json"), None)
        if asset is None:
            print(f"{tag} has no sdk.json", file=sys.stderr)
            return 1
        return resolve(get(asset["browser_download_url"])["build"]["commit"])
    if (commit := opt("--commit")) is not None:
        if not re.fullmatch(r"[0-9a-f]{40}", commit):
            print(f"not a full commit: {commit!r}", file=sys.stderr)
            return 2
        return resolve(commit)

    builds = []
    for page in range(1, pages + 1):
        batch = get(f"{API}/releases?per_page=100&page={page}")
        if not batch:
            break
        for rel in batch:
            m = SDK.match(rel["tag_name"])
            if m and not rel.get("draft"):
                builds.append((rel["published_at"], m.group(1)))
    for _, commit in sorted(builds, reverse=True):
        if served(commit):
            print(name_of(commit), commit)
            return 0
        print(f"{commit[:7]}: SDK not served, skipped", file=sys.stderr)
    print("no build with a served SDK found", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
