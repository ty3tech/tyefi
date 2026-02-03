#!/usr/bin/bash


source "$TYEFI_ROOT/tools/util.sh"
CWD="$TYEFI_ROOT/bin"

begin_section "restart_ui.sh"

info "killing any UI processes..."
bash "$TYEFI_ROOT/bin/kill_ui.sh"

info "restarting UI..."
bash "$TYEFI_ROOT/bin/start_ui.sh"

info "restart_ui.sh completed."

end_section