#!/usr/bin/bash

source "$TYEFI_ROOT/tools/util.sh"
CWD="$TYEFI_ROOT/bin"

info "killing any existing or leftover ui processes..."
import "$CWD/kill_ui.sh"

export CURRENT_UI=moode

xinit

# "$CWD/run_carplay.sh" & "$CWD/run_moode.sh" & wait
