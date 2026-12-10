# Source this to use the project-local cargo-horizon-mod:
#   source tools/horizon-env.sh
# Everything Cargo downloads or builds for the tool stays in $BOBBY_TOOLS (default ~/.bobby-horizon-tools).
_bobby_root="$(cd "$(dirname "${BASH_SOURCE[0]:-${(%):-%x}}")/.." && pwd)"
export BOBBY_TOOLS="${BOBBY_TOOLS:-$HOME/.bobby-horizon-tools}"
export CARGO_HOME="$BOBBY_TOOLS/cargo-home"
export PATH="$BOBBY_TOOLS/bin:$HOME/.cargo/bin:$PATH"
unset _bobby_root
