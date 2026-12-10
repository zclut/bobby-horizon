#!/usr/bin/env python3
"""Prepares the files of a pull request on horizon-rust/horizon-mods for one released version.

It downloads `bobby_horizon-<version>.hmod` from this repository's release `v<version>`,
takes its SHA-256 and the release's day, and writes into OUT (outside this folder:
`cargo horizon-mod build` refuses stray files in it):

  OUT/mods/bobby_horizon.toml   the whole entry: the page from docs/publishing.md, then
                                this version's record (for a later version, copy only the
                                new [[versions]] record above the others in horizon-mods)
  OUT/icons/bobby_horizon.png   the icon
  OUT/PULL_REQUEST.md           the pull request's title and description, with the file's link
  OUT/bobby_horizon-<v>.hmod    the downloaded file, to check or sign

Usage: tools/registry-pr.py [--version X.Y.Z] [--out DIR]
  defaults: the version in horizon-mod.toml; ../bobby-horizon-registry-pr
Standard library only.
"""
import hashlib
import json
import pathlib
import re
import shutil
import sys
import urllib.error
import urllib.request

REPO = "zclut/bobby-horizon"
ID = "bobby_horizon"
ROOT = pathlib.Path(__file__).resolve().parent.parent


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "bobby-horizon-registry-pr"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def manifest(key: str) -> str:
    m = re.search(rf'^{key} = "([^"]*)"$', (ROOT / "horizon-mod.toml").read_text(), re.M)
    if not m:
        sys.exit(f"horizon-mod.toml has no {key}")
    return m.group(1)


def main() -> int:
    args = sys.argv[1:]
    opt = lambda k: args[args.index(k) + 1] if k in args else None
    version = opt("--version") or manifest("version")
    out = pathlib.Path(opt("--out") or ROOT.parent / "bobby-horizon-registry-pr").resolve()
    if ROOT in out.parents or out == ROOT:
        sys.exit("--out must be outside the mod's folder")

    tag, file = f"v{version}", f"{ID}-{version}.hmod"
    try:
        release = json.loads(get(f"https://api.github.com/repos/{REPO}/releases/tags/{tag}"))
    except urllib.error.HTTPError as e:
        sys.exit(f"no release {tag} on {REPO} yet ({e.code}): run the release workflow first")
    asset = next((a for a in release["assets"] if a["name"] == file), None)
    if asset is None:
        sys.exit(f"release {tag} has no {file}")
    data = get(asset["browser_download_url"])
    sha = hashlib.sha256(data).hexdigest()
    if asset.get("digest") and asset["digest"] != f"sha256:{sha}":
        sys.exit(f"downloaded {file} doesn't match GitHub's digest {asset['digest']}")
    published = release["published_at"][:10]

    # The pins of the released source: the release's commit, as the workflow tagged it.
    toml = get(f"https://raw.githubusercontent.com/{REPO}/{tag}/horizon-mod.toml").decode()
    pin = lambda k: re.search(rf'^{k} = "([0-9a-f]{{40}})"$', toml, re.M).group(1)
    horizon, mixins = pin("horizon"), pin("mixins")
    date = json.loads(get(f"https://dl.playhorizon.dev/sdk-{horizon}/sdk.json"))["build"]["date"]
    changelog = f"Pinned to Nightly {date} ({horizon[:7]}) and Horizon Mixins {mixins[:7]}."
    if version == "0.1.0":
        changelog = "First release. " + changelog

    page = re.search(r"```toml\n(.*?)\n\[\[versions\]\]", (ROOT / "docs/publishing.md").read_text(), re.S)
    if not page:
        sys.exit("docs/publishing.md has no entry block")
    record = (
        "[[versions]]\n"
        f'version = "{version}"\n'
        f'published = "{published}"\n'
        'game = "26.3"\n'
        f'file = "{file}"\n'
        f'sha256 = "{sha}"\n'
        f"changelog = {json.dumps(changelog)}\n"
    )
    (out / "mods").mkdir(parents=True, exist_ok=True)
    (out / "icons").mkdir(exist_ok=True)
    (out / "mods" / f"{ID}.toml").write_text(page.group(1).rstrip() + "\n\n" + record)
    shutil.copyfile(ROOT / "icon.png", out / "icons" / f"{ID}.png")
    (out / file).write_bytes(data)
    link = asset["browser_download_url"]
    (out / "PULL_REQUEST.md").write_text(
        f"Title: Add Bobby Horizon {version} (native mod)\n\n"
        "---\n\n"
        f"Adds **Bobby Horizon** {version}, a client-side native mod: it keeps the chunks a server sends "
        "and shows them as real chunks past the server's view distance.\n\n"
        f"- File: {link}\n"
        f"- SHA-256: `{sha}`\n"
        f"- Source: https://github.com/{REPO} (tag `{tag}`)\n"
        f"- Pinned to Nightly {date} (`{horizon}`), Horizon Mixins `{mixins}`\n"
        "- License: LGPL-3.0-or-later\n"
        f"- Native build proof: https://github.com/{REPO}/blob/{tag}/docs/VALIDATION.md\n\n"
        "What the native code does: it hooks two game functions (`forget_remote_columns_body`, "
        "`update_world`) to capture the columns leaving the client and to insert cached ones. It reads only "
        "chunks the client already received, writes only under `horizon-mod-data/bobby_horizon/` through "
        "the mod API's data files, opens no network connections, starts no processes and reads no other "
        "files. The game-side code is `src/game_side/bobby.rs`.\n"
    )
    print(f"{file}  sha256 {sha}  published {published}")
    print(f"wrote {out}/mods/{ID}.toml, icons/{ID}.png, PULL_REQUEST.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
