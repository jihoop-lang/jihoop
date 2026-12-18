#!/bin/sh
# The website build pins the two Linux archives and their SHA-256 digests.
set -eu

die() {
    printf 'jihoop: %s\n' "$*" >&2
    exit 1
}

main() {
    case "$#:${1-}" in
        0:) prefix=${HOME:?Set HOME or pass --prefix DIR}/.local ;;
        2:--prefix) prefix=$2 ;;
        1:--help) echo 'Usage: sh install.sh [--prefix DIR]  (default: $HOME/.local)'; exit 0 ;;
        *) die 'Usage: sh install.sh [--prefix DIR]' ;;
    esac
    case "$prefix" in
        /*) ;;
        *) die 'Use an absolute installation prefix.' ;;
    esac
    case "$(uname -s)-$(uname -m)" in
        Linux-x86_64) arch=x86_64; digest=@X86_64_SHA256@ ;;
        Linux-aarch64|Linux-arm64) arch=aarch64; digest=@AARCH64_SHA256@ ;;
        *) die 'Supported hosts are Linux x86-64 and AArch64.' ;;
    esac
    version=@VERSION@
    case "$version" in @*) die 'Use install.sh from the built website.' ;; esac
    for tool in curl sha256sum tar gzip mktemp mkdir ln readlink mv rm; do
        command -v "$tool" >/dev/null || die "Install $tool first."
    done

    bindir=${prefix%/}/bin
    store=${prefix%/}/share/jihoop
    link=$bindir/jihoop
    previous=
    if [ -e "$link" ] || [ -L "$link" ]; then
        previous=$(readlink "$link" || true)
        case "$previous" in
            "$store"/jihoop-v*/bin/jihoop) ;;
            *) die "Won't replace $link. Move it aside or choose another --prefix." ;;
        esac
    fi

    name=jihoop-v$version-$arch-linux
    dest=$store/$name-$digest
    mkdir -p "$bindir" "$store"
    work=$(mktemp -d "$store/.install.XXXXXXXX")
    trap 'rm -rf "$work"' EXIT
    trap 'exit 1' HUP INT TERM
    if [ ! -d "$dest" ]; then
        echo "Installing jihoop $version for $arch Linux…"
        curl -q -fsSL --proto '=https' --proto-redir '=https' --retry 2 --connect-timeout 15 \
            "https://jihoop-lang.github.io/jihoop/downloads/$name.tar.gz" -o "$work/archive"
        printf '%s  archive\n' "$digest" | (cd "$work" && sha256sum -c -) >/dev/null ||
            die 'Archive checksum mismatch. Download the installer again.'
        tar -xzf "$work/archive" -C "$work"
        mv -T "$work/$name" "$dest"
    fi
    [ ! -L "$dest" ] && [ -x "$dest/bin/jihoop" ] && [ -f "$dest/lib/std/io.jhp" ] &&
        [ -f "$dest/lib/libjihoop/platform.jhp" ] && [ -f "$dest/lib/libmath/algebra.jhp" ] &&
        [ -f "$dest/docs/README.md" ] ||
        die "Incomplete installation. Move $dest aside and run the installer again."

    # Publish all three components at once. Never overwrite a file that
    # appeared while downloading. Leave earlier installations intact.
    if [ -z "$previous" ]; then
        ln -sT "$dest/bin/jihoop" "$link"
    elif [ "$previous" != "$dest/bin/jihoop" ]; then
        ln -s "$dest/bin/jihoop" "$work/jihoop"
        [ "$(readlink "$link")" = "$previous" ] || die "$link changed during installation."
        mv -Tf "$work/jihoop" "$link"
    fi
    echo "Installed jihoop $version at $link"
    if [ "$(command -v jihoop || true)" != "$link" ]; then
        echo "Put $bindir first on PATH to use this installation."
        if [ "$prefix" = "${HOME-}/.local" ]; then
            echo '  export PATH="$HOME/.local/bin:$PATH"'
        fi
    fi
    if [ -n "${JIHOOP_LIB-}${JIHOOP_DOCS-}" ]; then
        echo 'Run "unset JIHOOP_LIB JIHOOP_DOCS" to use the bundled files.'
    fi
    echo '  jihoop init hello && cd hello && jihoop run'
}

# Read the whole installer before making changes when piped to sh.
main "$@"
