#!/bin/bash


if [[ -z "$TYEFI_ROOT" ]]; then
    export TYEFI_ROOT="/home/tye/src/tyefi"
fi
source "$TYEFI_ROOT/tools/util.sh"
info "XINIT: TYEFI_ROOT=$TYEFI_ROOT"

info "XINIT: activating virtual environment"
venv_activate "$TYEFI_ROOT/.venv"

# "$TYEFI_ROOT/bin/kill_ui.sh"
source "$TYEFI_ROOT/bin/xinit.sh"


# export CURRENT_UI=$(cat /home/tye/.tyefi_ui)
# export CURRENT_UI=moode
# echo "moode" > /home/tye/.tyefi_ui

# "$TYEFI_ROOT/bin/run_carplay.sh" & "$TYEFI_ROOT/bin/run_moode.sh"

# if [[ ! -z "$CURRENT_UI" ]]; then
#     if [[ "$CURRENT_UI" == "moode" ]]; then
#         echo "XINIT: CURRENT_UI=$CURRENT_UI. loading moode"
#         source $TYEFI_ROOT/bin/run_moode.sh
#     elif [[ "$CURRENT_UI" == "carplay" ]]; then
#         echo "XINIT: CURRENT_UI=$CURRENT_UI. loading carplay"
#         source $TYEFI_ROOT/bin/run_carplay.shs
#     else
#         echo "XINIT: Invalid CURRENT_UI: $CURRENT_UI. loading moode"
#         source $TYEFI_ROOT/bin/run_moode.sh
#     fi
# else
#     echo "XINIT: No CURRENT_UI set. loading moode"
#     source $TYEFI_ROOT/bin/run_moode.sh
# fi