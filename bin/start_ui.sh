#!/usr/bin/bash

source "$TYEFI_ROOT/tools/util.sh"
CWD="$TYEFI_ROOT/bin"

begin_section "start_ui.sh"

# info "killing any existing or leftover ui processes..."
# import "$CWD/kill_ui.sh"

# export CURRENT_UI=moode

# "$CWD/run_carplay.sh" & "$CWD/run_moode.sh" & wait
info "xinit: activating python virtual environment..."
venv_activate "$TYEFI_ROOT/.venv"

tyefi_ui

end_section