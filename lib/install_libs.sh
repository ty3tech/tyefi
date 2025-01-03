#!/usr/bin/bash

if [[ -z "$TYEFI_ROOT" ]]; then
    echo "TYEFI_ROOT is not set"
    echo "is $PWD the root of the tyefi project? (y/n)"
    read -r ANSWER
    if [[ "$ANSWER" == "y" ]]; then
        echo "continuing install, please set TYEFI_ROOT in .bashrc or other environment file"
        export TYEFI_ROOT=$PWD
    else
        echo "aborting install, please set TYEFI_ROOT to the root of the tyefi project"
        exit 1
    fi
fi

echo "TYEFI_ROOT set to $TYEFI_ROOT"

source "$TYEFI_ROOT/tools/util.sh"
CWD="$TYEFI_ROOT/lib"

# DEPS=(asd qwe zxc)

# for val in "${DEPS[@]}"; do
#     echo "Installing $val"
# done

packages=("beget" "beget_ui" "beget_pi")

for pkg in "${packages[@]}"; do
    echo "Installing $pkg"
    pkg_path="$CWD/$pkg"
    depsfile="$pkg_path/aptdeps"
    if [ -f "$depsfile" ]; then
        echo "loading apt dependencies"
        apt_deps="$(cat "$depsfile")"

        for  dep in $apt_deps; do
            echo "installing $dep"
        done

        echo "installing apt deps: $apt_deps"
        # sudo apt-get install -y $apt_deps
    else
        echo "no aptdeps file found at $depsfile"
    fi
done

# "$TYEFI_ROOT/.venv/bin/pip3" install -e ./beget

# "$TYEFI_ROOT/.venv/bin/pip3" install -e ./beget_ui
# "$TYEFI_ROOT/.venv/bin/pip3" install -e ./beget_pi


DSPTOOLKIT_ROOT="$TYEFI_ROOT/lib/hifiberry/dsptoolkit"
echo "DSPTOOLKIT_ROOT set to $DSPTOOLKIT_ROOT"


if [[ ! -d "$DSPTOOLKIT_ROOT" ]]; then
    echo "cloning hifiberry-dsp to $DSPTOOLKIT_ROOT"
    git clone git@github.com:tye-begotten/hifiberry-dsp.git "$DSPTOOLKIT_ROOT"
fi