# Native build validation

Each version published on Horizon's registry is compiled into the exact Nightly it pins before it is
submitted. CI can't do this step: the launcher only builds native mods on a game prepared from a
Minecraft copy. Newest first.

## 0.1.4

| | |
| --- | --- |
| Source | `main` at `10002df` with the pin moved to this Nightly and the version set to 0.1.4, as the release workflow does |
| Package | `bobby_horizon-0.1.4.hmod`, 39922 bytes, SHA-256 `b116a29a8d37cbef89ca1267db55049c674b181d637166713effdea8fa74d1da` |
| Horizon | Nightly 2026-12-24, build `ee172b7b26ebc080a62d0914363e5e3c4de68c84` (`[native] horizon`), Minecraft 26.4.1 |
| Horizon Mixins | `4b21053b491513f3991272cca1898e39889de06c` (`[native] mixins`) |
| Launcher | horizon-launcher 0.2.111, Rust 1.99.1 (the launcher's own) |
| Host | macOS 26.6.2, aarch64-apple-darwin |
| Date | 2026-12-24, 14:19 UTC |

Steps: `cargo horizon-mod check` on the package (passes, exact-build-only), then the package unpacked into
a folder and compiled into the game in an instance made for this check:

```text
$ horizon-launcher native-build <unpacked package> --instance bobby-build-check --version nightly-2026-12-24-ee172b7
Checking 1 mod
Using the mod tools for the Dec 24 update kept from an earlier build
Prebuilt game: only the mods compile (optimized)
Compiling the mods against the prebuilt game
Compiling bobby_horizon (1 of 1)
Installing the build
Your mods are built (took 4 s).
native-ee172b7-41658c25a502 built and selected for its instance.
```

Exit status 0. The build holds `libbobby_horizon.dylib` (413928 bytes, SHA-256
`eea4b7e4cf1cb27c9c7f4b15c2be472575856402c0b0cb3a38a50d38d8e22687`). This checks that it compiles; this
version was not played.

Unit tests: `src/cache.rs` 6 passed, `src/bridge.rs` 2 passed (`rustc --test`).

## 0.1.1

| | |
| --- | --- |
| Source | commit `e8e32bb126456c6ae086eb7d96c1beba9e8a96c5` (`v0.1.1` is this commit plus this file) |
| Package | `bobby_horizon-0.1.1.hmod`, 39503 bytes, SHA-256 `3555539b4f4beb80ef941c573449464dce73520c237f9898868ecfd7436810f3` (`cargo horizon-mod build`; `docs/` is not packed) |
| Horizon | Nightly 2026-11-22, build `f1bb66f353cf67f2aa4665293fc75c8d91186fc7` (`[native] horizon`) |
| Horizon Mixins | `e59da9094f0c2fdda6c627fe9eff22dec6a906f0` (`[native] mixins`) |
| Launcher | horizon-launcher 0.2.109, Rust 1.99.1 (the launcher's own) |
| Host | macOS 26.6.2, aarch64-apple-darwin (Apple M4) |
| Date | 2026-12-10, 22:31 UTC |

Steps: `cargo horizon-mod check` on the package (passes: native-1, exact-build-only), then the package
copied into the instance's `horizon-native-mods/` and built as a player builds it:

```text
$ horizon-launcher native-build --instance horizon
Checking 1 mod
Using the mod tools for the Nov 22 update kept from an earlier build
Prebuilt game: only the mods compile (optimized)
Compiling the mods against the prebuilt game
Compiling bobby_horizon (1 of 1)
Installing the build
Your mods are built (took 59 s).
native-f1bb66f-9a62344432c7 built and selected for its instance.
```

Exit status 0. The build holds `libbobby_horizon.dylib` (378408 bytes, SHA-256
`71c5257600b5d4ba5858fd60c8477be79cd472132e594a7d6ad586e269307f33`): both mixins
(`forget_remote_columns_body` HEAD, `update_world` HEAD) and the game-side module
(`src/game_side/bobby.rs`, mirrored into `game::network::remote_chunks`) compiled. The build log
has no warning from the mod's code.

Unit tests: `src/cache.rs` 6 passed, `src/bridge.rs` 2 passed (`rustc --test`).

## 0.1.0

Built the same way on 2026-12-10 against the same Nightly (build `native-f1bb66f-9e1caf137dd3`). An
earlier build of it, before block entities were cached, was played on a public server: no gaps past
the server's view distance, a steady frame rate, about 7 KiB per cached chunk on disk.
