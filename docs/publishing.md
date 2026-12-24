# Publishing on Horizon's registry

The upload form at playhorizon.dev can't take `.hmod` mods yet: native mods are published with a pull
request on [horizon-rust/horizon-mods](https://github.com/horizon-rust/horizon-mods).

## Automatic, for a new Nightly

1. **Release for a Nightly** leaves the new version as a draft release.
2. Compile it locally on that Nightly and add a `## <version>` section to `docs/VALIDATION.md` on `main`.
   The registry refuses a native mod without this proof.
3. Publish the draft release. The **Registry pull request** workflow (`.github/workflows/registry-pr.yml`)
   adds the version to the live entry and opens the pull request from the `zclut/horizon-mods` fork.

If you publish before step 2, the pull request opens as a draft. Add the section, then run the workflow by
hand with the version: it updates the text and marks the pull request ready. Run it by hand too for a
release that **Release for a Nightly** published at once: GitHub starts no workflow for those.

It needs the repository secret `REGISTRY_TOKEN`: a classic personal access token of `zclut` with the scopes
`public_repo` and `workflow`. Fine-grained tokens can't open pull requests on another owner's repository;
`workflow` lets it push a branch that carries horizon-mods' own workflow files. Give it an expiry date.

## By hand

Quick way: after the release is out, `python3 tools/registry-pr.py` downloads its file and writes the
entry (with `sha256` and `published` filled), the icon and the pull request's text into
`../bobby-horizon-registry-pr/`. By hand:

1. Run the **Release for a Nightly** workflow. It attaches `bobby_horizon-<version>.hmod` to a release of
   this repository and prints the file's SHA-256 in the **Pack the .hmod** step.
2. Fork horizon-mods. Add `mods/bobby_horizon.toml` (below) and this repository's `icon.png` as
   `icons/bobby_horizon.png`. For a later version, add a new `[[versions]]` record above the others.
3. Fill `sha256` and `published` (the release's day, `YYYY-MM-DD`).
4. Open the pull request, with the file's download link in its description:
   `https://github.com/zclut/bobby-horizon/releases/download/v<version>/bobby_horizon-<version>.hmod`.

A reviewer reads the entry, the source and the checks' report; a native mod's source also gets a security
review.

## `mods/bobby_horizon.toml`

```toml
id = "bobby_horizon"
kind = "native-mod"
name = "Bobby Horizon"
summary = "Keeps the chunks you have seen on a server and shows them as real chunks past the server's view distance."
description = """
Many servers send only a few chunks around you. **Bobby Horizon** saves the chunks a server sends on your computer, and shows the saved copy when you come near again, until the server sends the real one. Far terrain stays visible as real blocks, even on servers with a short view distance.

- **Real chunks**: blocks, biomes, light, and block entities (chests, signs, beds, banners).
- **Per server and world**: the cache is kept by server address, dimension and world seed, so the worlds behind one proxy never mix.
- **The server always wins**: a saved chunk is replaced as soon as the server sends the real one.
- **Light**: a few chunks load per frame, closest first; about 7 KiB per chunk on disk, in zlib-compressed region files.
- **Settings** (Options > Mods > Bobby Horizon): turn it on (it starts **off**), the distance (2 to 64 chunks, 32 by default, never past your render distance), and deleting chunks not seen for a number of days.

Works next to Horizon's own Far terrain: Bobby Horizon shows real chunks within your render distance; Far terrain draws its simplified terrain beyond it.

**Multiplayer.** It only shows what a server already sent you, but some servers forbid mods that keep or extend the terrain you see, and an anticheat may flag them. Check the server's rules before you play with it.

**What it does and doesn't do.** It runs on the client only and sends nothing to any server or anywhere else. It reads the chunks your client already received, and writes them only under `horizon-mod-data/bobby_horizon/` in your game folder (delete that folder to clear the cache). It opens no network connections, starts no programs and reads no other files. It doesn't show anything the server hasn't sent you before.

Native source mod: install it, then build it from the launcher's Mods page and confirm the native-code warning. Each version is pinned to one Horizon Nightly, named in its changelog.

Inspired by [Bobby](https://github.com/Johni0702/bobby) by Johni0702; a clean Rust reimplementation that shares no code with it. LGPL-3.0-or-later, like Bobby."""
authors = ["zClut"]
owners = ["zclut"]
owner_ids = [58002673]
license = "LGPL-3.0-or-later"
source = "https://github.com/zclut/bobby-horizon"
icon = "icons/bobby_horizon.png"
categories = ["optimization", "utility"]
tags = ["chunks", "cache", "client-side", "view-distance", "bobby"]

[[versions]]
version = "0.1.0"
published = "YYYY-MM-DD"
game = "26.3"
file = "bobby_horizon-0.1.0.hmod"
sha256 = "FILL ME"
changelog = "First release. Pinned to Nightly 2026-11-22 (f1bb66f) and Horizon Mixins e59da90."
```
