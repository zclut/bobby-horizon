#!/usr/bin/env bash
# Installs cargo-horizon-mod in $BOBBY_TOOLS only (default ~/.bobby-horizon-tools; no ~/.cargo changes).
# Not inside the mod folder: `cargo horizon-mod` packs that folder and refuses stray files.
#   $BOBBY_TOOLS/src         shallow clone of horizon-rust/horizon at REV
#   $BOBBY_TOOLS/cargo-home  CARGO_HOME: crates.io index and downloaded crates
#   $BOBBY_TOOLS/target      build cache
#   $BOBBY_TOOLS/bin         the cargo-horizon-mod binary
# Undo with tools/uninstall-horizon-tools.sh.
# Usage: tools/install-horizon-tools.sh [REV]   (default: main)
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
rev="${1:-main}"
tools="${BOBBY_TOOLS:-$HOME/.bobby-horizon-tools}"
mkdir -p "$tools"
[[ -f "$tools/.marker" ]] || { touch "$tools/.marker"; date -u +%Y-%m-%dT%H:%M:%SZ > "$tools/INSTALLED_AT"; }

if [[ ! -d "$tools/src/.git" ]]; then
  git clone --depth 1 --branch "$rev" https://github.com/horizon-rust/horizon "$tools/src"
fi
git -C "$tools/src" rev-parse HEAD > "$tools/SOURCE_REV"

export CARGO_HOME="$tools/cargo-home"
export CARGO_TARGET_DIR="$tools/target"
"$HOME/.cargo/bin/cargo" install --locked --path "$tools/src/crates/cargo-horizon-mod" --root "$tools"

echo "installed: $tools/bin/cargo-horizon-mod (source $(cat "$tools/SOURCE_REV"))"
echo "use it with: source tools/horizon-env.sh"
