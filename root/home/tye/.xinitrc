#!/bin/bash


if [[ -z "$TYEFI_ROOT" ]]; then
    export TYEFI_ROOT="/home/tye/src/tyefi"
fi
echo "XINIT: TYEFI_ROOT=$TYEFI_ROOT"

export CURRENT_UI=$(cat /home/tye/.tyefi_ui)

if [[ ! -z "$CURRENT_UI" ]]; then
    if [[ "$CURRENT_UI" == "moode" ]]; then
        echo "XINIT: CURRENT_UI=$CURRENT_UI. loading moode"
        source $TYEFI_ROOT/bin/run_moode.sh
    elif [[ "$CURRENT_UI" == "carplay" ]]; then
        echo "XINIT: CURRENT_UI=$CURRENT_UI. loading carplay"
        source $TYEFI_ROOT/bin/run_carplay.sh
    else
        echo "XINIT: Invalid CURRENT_UI: $CURRENT_UI. loading moode"
        source $TYEFI_ROOT/bin/run_moode.sh
    fi
else
    echo "XINIT: No CURRENT_UI set. loading moode"
    source $TYEFI_ROOT/bin/run_moode.sh
fi
