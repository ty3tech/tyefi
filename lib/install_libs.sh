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
BUILD_DIR="$CWD/__build"

# DEPS=(asd qwe zxc)

# for val in "${DEPS[@]}"; do
#     echo "Installing $val"
# done

packages=("beget" "beget_ui" "beget_pi")

if [[ -d "$BUILD_DIR" ]]; then
    echo "removing existing build dir $BUILD_DIR"
    rm -rf "$BUILD_DIR"
fi

mkdir "$BUILD_DIR"
touch "$BUILD_DIR/setup.py"
touch "$BUILD_DIR/requirements.txt"

for pkg in "${packages[@]}"; do
    echo "Installing $pkg"
    pkg_path="$CWD/$pkg"
    depsfile="$pkg_path/aptdeps"
    if [ -f "$depsfile" ]; then
        echo "loading apt dependencies"
        apt_deps="$(cat "$depsfile")"

        # for  dep in $apt_deps; do
        #     echo "installing apt dependency $dep"
        # done

        echo "installing apt deps: $apt_deps"
        sudo apt-get install -y $apt_deps
    else
        echo "no aptdeps file found at $depsfile"
    fi

    echo "merging package $pkg into build dir $BUILD_DIR"

    cp -r "$pkg_path/src/" "$BUILD_DIR"

    echo "adding pip dependencies to requirements.txt"
    cat "$pkg_path/pipdeps"
    cat "$pkg_path/pipdeps" >> "$BUILD_DIR/requirements.txt"
done

echo creating setup.py for beget package

cat << EOF > "$BUILD_DIR/setup.py"
from setuptools import setup, find_packages, find_namespace_packages

setup(name='beget',
    version='0.1',
    description='Begotten core library',
    url='https://begottenmedia.com',
    author='tye',
    author_email='tye@begottenmedia.com',
    license='MIT',
    packages=find_namespace_packages('beget.*'),
    package_dir={"":"src"},
    zip_safe=False
)
EOF

echo installing beget package

"$TYEFI_ROOT/.venv/bin/pip3" install -r "$BUILD_DIR/requirements.txt" -e $BUILD_DIR



DSPTOOLKIT_ROOT="$TYEFI_ROOT/lib/hifiberry-dsp"
echo "DSPTOOLKIT_ROOT set to $DSPTOOLKIT_ROOT"


if [[ ! -d "$DSPTOOLKIT_ROOT" ]]; then
    error "hifiberry-dsp not found at $DSPTOOLKIT_ROOT. are submodules initialized?"
    echo "cloning hifiberry-dsp to $DSPTOOLKIT_ROOT"
    git clone git@github.com:tye-begotten/hifiberry-dsp.git "$DSPTOOLKIT_ROOT"
fi


CARPLAY_ROOT="$CWD/carplay"

echo "installing react carplay package"
import "$CARPLAY_ROOT/setup-tyefi.sh"
