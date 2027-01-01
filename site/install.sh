#!/bin/sh
# The website build pins the two Linux archives and their SHA-256 digests.
set -eu

die() {
    printf 'jihoop: %s\n' "$*" >&2
    exit 1
}

# Only replace links owned by this installer. The caller captures the
# previous target before downloading and verifies it again at publication.
publish() {
    if [ -z "$2" ]; then
        ln -sT "$dest/bin/$1" "$bindir/$1"
    elif [ "$2" != "$dest/bin/$1" ]; then
        ln -s "$dest/bin/$1" "$work/$1"
        [ "$(readlink "$bindir/$1")" = "$2" ] || die "$bindir/$1 changed during installation."
        mv -Tf "$work/$1" "$bindir/$1"
    fi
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

    checker=$bindir/jproof
    previous_checker=
    if [ -e "$checker" ] || [ -L "$checker" ]; then
        previous_checker=$(readlink "$checker" || true)
        case "$previous_checker" in
            "$store"/jihoop-v*/bin/jproof) ;;
            *) previous_checker=skip ;;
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
    [ ! -L "$dest" ] && [ -x "$dest/bin/jihoop" ] && [ -x "$dest/bin/jproof" ] &&
        [ -f "$dest/lib/std/io.jhp" ] &&
        [ -f "$dest/lib/libjihoop/platform.jhp" ] && [ -f "$dest/docs/kernel.md" ] &&
        [ -f "$dest/docs/README.md" ] ||
        die "Incomplete installation. Move $dest aside and run the installer again."

    publish jihoop "$previous"
    echo "Installed jihoop $version at $link"
    if [ "$previous_checker" = skip ]; then
        echo "Left $checker untouched. Use $dest/bin/jproof for this version."
    else
        publish jproof "$previous_checker"
        echo "Installed jproof at $checker"
    fi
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
