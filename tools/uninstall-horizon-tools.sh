#!/usr/bin/env bash
# Removes the project-local Horizon tooling installed by tools/install-horizon-tools.sh:
#   $BOBBY_TOOLS  (default ~/.bobby-horizon-tools) cargo-horizon-mod binary, its source clone, CARGO_HOME and build cache
#   .horizon/   the SDK that `cargo horizon-mod` fetched for this mod
#   target/     this mod's build output
#   <game home>/cargo-horizon-mod/  the tool's release-list cache, only that subfolder:
#               the rest of the game home (worlds, options, mods) is the player's and stays
# Then lists other files outside the project that changed since the install, so nothing is left unseen.
# Usage: tools/uninstall-horizon-tools.sh [--dry-run]
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
dry=0
[[ "${1:-}" == "--dry-run" ]] && dry=1

tools="${BOBBY_TOOLS:-$HOME/.bobby-horizon-tools}"
targets=("$tools" "$root/.horizon" "$root/target")
# The game home: macOS, then Linux (XDG). Only the tool's own subfolder is removed.
for home in "$HOME/Library/Application Support/horizon" "${XDG_DATA_HOME:-$HOME/.local/share}/horizon"; do
  targets+=("$home/cargo-horizon-mod")
done

marker="$tools/.marker"
audit="$(mktemp -t bobby-audit)"
if [[ -f "$marker" ]]; then
  # Places a Rust build or the SDK fetch could write to outside the project.
  for d in "$HOME/.cargo" "$HOME/.rustup" "$HOME/Library/Caches" "$HOME/Library/Application Support" "$HOME/.cache" "$HOME/.config" "$HOME/.local/share"; do
    [[ -d "$d" ]] && find "$d" -newer "$marker" -type f 2>/dev/null \
      | grep -i -E 'horizon|bobby' \
      | grep -v -F -e '/claude-cli-nodejs/' -e '/cargo-horizon-mod/' >> "$audit" || true
  done
fi

for p in "${targets[@]}"; do
  if [[ -e "$p" ]]; then
    if (( dry )); then echo "would remove $p"; else rm -rf "${p:?}"; echo "removed $p"; fi
  fi
done

if [[ -s "$audit" ]]; then
  echo
  echo "Other files named horizon/bobby changed since the install (not removed: playing Horizon also writes there, check them):"
  cat "$audit"
else
  echo "No horizon/bobby files found outside the project."
fi
rm -f "$audit"
