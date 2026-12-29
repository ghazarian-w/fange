#!/usr/bin/env bash
set -euo pipefail

PREFIX="${PREFIX:-$HOME/.local}"
MODE="link"
ACTION="install"

usage() {
    cat <<'EOF'
Usage: ./install.sh [OPTIONS]

Install Fange (Favorites Are Not Good Enough) scripts into PREFIX/bin.

Options:
  --prefix DIR    Installation prefix (default: ~/.local)
  --link          Symlink scripts from this repository (default)
  --copy          Copy scripts and lib/ into PREFIX
  --uninstall     Remove installed Fange scripts from PREFIX/bin
  -h, --help      Show this help message
EOF
}

while (( $# > 0 )); do
    case "$1" in
        --prefix)
            [[ $# -ge 2 ]] || { echo "install.sh: --prefix requires a directory" >&2; exit 2; }
            PREFIX="$2"
            shift 2
            ;;
        --link)
            MODE="link"
            shift
            ;;
        --copy)
            MODE="copy"
            shift
            ;;
        --uninstall)
            ACTION="uninstall"
            shift
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            echo "install.sh: unknown option: $1" >&2
            usage >&2
            exit 2
            ;;
    esac
done

repo_root=$(realpath -e -- "${BASH_SOURCE[0]}")
repo_root=${repo_root%/*}
bin_dir="$PREFIX/bin"
lib_dir="$PREFIX/lib"

if [[ $ACTION == uninstall ]]; then
    for src in "$repo_root"/bin/fange-*; do
        name=${src##*/}
        rm -f -- "$bin_dir/$name"
    done
    rm -f -- "$lib_dir/fange_tagio.py" "$lib_dir/fange_config.py"
    echo "Uninstalled Fange from $PREFIX"
    exit 0
fi

# Check runtime dependencies
if ! command -v python3 >/dev/null 2>&1; then
    echo "install.sh: warning: python3 not found in PATH" >&2
elif ! python3 -c "import mutagen" >/dev/null 2>&1; then
    echo "install.sh: warning: Python package 'mutagen' is not installed." >&2
    echo "  Install it with: python3 -m pip install -r $repo_root/requirements.txt" >&2
fi

mkdir -p -- "$bin_dir"

if [[ $MODE == link ]]; then
    for src in "$repo_root"/bin/fange-*; do
        name=${src##*/}
        ln -sfn -- "$src" "$bin_dir/$name"
    done
    echo "Linked Fange commands into $bin_dir"
else
    mkdir -p -- "$lib_dir"
    for src in "$repo_root"/bin/fange-*; do
        name=${src##*/}
        install -m 755 -- "$src" "$bin_dir/$name"
    done
    install -m 644 -- "$repo_root/lib/fange_tagio.py" "$lib_dir/fange_tagio.py"
    install -m 644 -- "$repo_root/lib/fange_config.py" "$lib_dir/fange_config.py"
    echo "Copied Fange commands into $bin_dir and library into $lib_dir"
fi

case ":$PATH:" in
    *":$bin_dir:"*) ;;
    *)
        echo "Note: $bin_dir is not in your PATH. Add:" >&2
        echo "  export PATH=\"$bin_dir:\$PATH\"" >&2
        ;;
esac
