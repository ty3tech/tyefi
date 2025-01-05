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
export CWD="$TYEFI_ROOT/lib"
export BUILD_DIR="$CWD/__build"
