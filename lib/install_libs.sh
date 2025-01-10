#!/usr/bin/bash

FORCE_BUILD=0
SHOW_HELP=0
EXIT_CODE=0

while getopts "fh" OPTION
do
	case $OPTION in
		f)
			echo "-f force_build flat was set"
            FORCE_BUILD=1
			;;
        h)
            SHOW_HELP=1
            ;;
		\?)
            SHOW_HELP=1
			EXIT_CODE=1
			;;
	esac
done

if [[ "$SHOW_HELP" -eq 1 ]]; then
    echo "rebuilds all submodules and installs them."
    echo "usage: install_libs.sh [-f] [-h]"
    echo "options:"
    echo "  -f force a rebuild of the library"
    echo "  -h show this help message"
    exit $EXIT_CODE
fi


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
PY_ENV="$TYEFI_ROOT/.venv"
PY_BIN="$PY_ENV/bin"
CARPLAY_ROOT="$CWD/carplay"
DSPTOOLKIT_ROOT="$CWD/hifiberry-dsp"


if [[ ! -d "$PY_ENV" ]]; then
    info "installing python virtual environment at $PY_ENV"
    sudo python3 -m venv --system-site-packages "$PY_ENV"
else
    verbose "python virtual environment already exists at $PY_ENV"
fi

if [[ -z "$VIRTUAL_ENV" ]]; then
    echo "activating python virtual environment"
    source "$PY_BIN/activate"
else
    echo "python virtual environment already activated"
fi


check_for_newer() {
    verbose "checking for newer files in $1"

    if [[ ! -d "$1" ]]; then
        error "no directory found at $1"
        export CANCEL_BUILD=1
        return
    fi

    if [[ ! -f "$1/build_time" ]]; then
        warn "no build_time file found at $2"
        export CANCEL_BUILD=0
        return
    fi
    build_file="$1/build_time"
    build_time=$(cat "$build_file")
    dst_files=$(find "$1" -type f -newer "$build_file" -name "*.py")

    if [[ -z "$dst_files" ]]; then
        info "no files in $1 are newer than $build_time"
        export CANCEL_BUILD=0
    else
        warn "files in $1 are newer than $build_time"
        log $dst_files
        export CANCEL_BUILD=1
    fi
}


check_for_newer "$BUILD_DIR"

if [[ "$CANCEL_BUILD" -eq 1 ]]; then
    if [[ "$FORCE_BUILD" -eq 1 ]]; then
        warn "force build flag set, continuing build"
    else
        fatal "build dir is newer than source files, aborting install_libs until source files are updated.\nremove $BUILD_DIR/build_time or use -f to force a rebuild."
    fi
fi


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

    echo "checking for modified build files..."
    build_files=$(find "$pkg_path/src" -type f -newer "$BUILD_DIR/build_time" -print)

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

date > "$BUILD_DIR/build_time"



echo "DSPTOOLKIT_ROOT set to $DSPTOOLKIT_ROOT"

if [[ ! -d "$DSPTOOLKIT_ROOT" ]]; then
    error "hifiberry-dsp not found at $DSPTOOLKIT_ROOT. are submodules initialized?"
    echo "cloning hifiberry-dsp to $DSPTOOLKIT_ROOT"
    git clone git@github.com:tye-begotten/hifiberry-dsp.git "$DSPTOOLKIT_ROOT"
fi

echo "installing dsptoolkit"
# "$TYEFI_ROOT/.venv/bin/pip3" install -e "$CWD/hifiberry-dsp"
import "$DSPTOOLKIT_ROOT/install-dsptoolkit"


echo "installing react carplay package"
import "$CARPLAY_ROOT/setup-tyefi.sh"


echo "install_libs finished"