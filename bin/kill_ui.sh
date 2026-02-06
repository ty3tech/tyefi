#!/usr/bin/bash


source "$TYEFI_ROOT/tools/util.sh"
CWD="$TYEFI_ROOT/bin"

begin_section "kill_ui.sh"

# APP_NAMES=
# APP_PROCS=()

# if [[ -n "$1" ]]; then
#     info "kill_ui.sh got input args: $*"
#     APP_PROCS=()
#     for name in $1; do
#         info "got input arg to kill app: $name"
#         APP_NAMES+=("$name")
#     done
# fi

# if [[ -z "${APP_PROCS[*]}" ]]; then
#     info "no app args provided, killing all"
#     # APP_NAMES=("chromium-browser" "carplay" "tyefi")
#     APP_NAMES=("chromium-browser" "carplay")
# fi

# for app_name in "${APP_NAMES[@]}"; do
#     info "killing procs for app: $app_name"
#     APP_PROCS+=("$(pgrep -f "$app_name")")
# done

# KILL_MOODE=0
# KILL_CARPLAY=0
# KILL_CAMERA=0
# KILL_TYEFI=0
# KILL_TYEFI_UI=0
# KILL_X11=0

# if [[ -z "$*" ]]; then
#     KILL_TYEFI_UI=1
#     KILL_MOODE=1
#     KILL_CARPLAY=1
#     KILL_CAMERA=1
#     KILL_X11=1
# else
#     for arg in $@; do
#         echo "got arg: $arg"
#         if [[ "$arg" == "moode" ]]; then
#             KILL_MOODE=1
#         elif [[ "$arg" == "carplay" ]]; then
#             KILL_CARPLAY=1
#         elif [[ "$arg" == "camera" ]]; then
#             KILL_CAMERA=1
#         elif [[ "$arg" == "tyefi" ]]; then
#             KILL_TYEFI=1
#         elif [[ "$arg" == "tyefi_ui" ]]; then
#             KILL_TYEFI_UI=1
#         elif [[ "$arg" == "x11" ]]; then
#             KILL_X11=1
#         else
#             error "unknown arg: $arg"
#         fi
#     done
# fi

# MOODE_PID=$(pgrep -f chromium-browser)
# MOODE_PID+=$(pgrep -f chrome_crashpad)
# CARPLAY_PID=$(pgrep -f carplay)
# CAMERA_PID=() # TODO: find out proc name
# TYEFI_PID=$(pgrep -f tyefi)
TYEFI_UI_PID=$(pgrep -f tyefi_ui)
APP_PROCS=("$TYEFI_UI_PID")

# if is_true $KILL_MOODE; then
#     APP_PROCS+=("$MOODE_PID")
# fi
# if is_true $KILL_CARPLAY; then
#     APP_PROCS+=("$CARPLAY_PID")
# fi
# if is_true $KILL_CAMERA; then
#     APP_PROCS+=("$CAMERA_PID")
# fi
# if is_true $KILL_TYEFI; then
#     APP_PROCS+=("$TYEFI_PID")
# fi
# if is_true $KILL_TYEFI_UI; then
#     APP_PROCS+=("$TYEFI_UI_PID")
# fi

if [[ -z "${APP_PROCS[*]}" ]]; then
    warn "no CURRENT_UI was detected, nothing to kill =("
else
    for app in "${APP_PROCS[@]}"; do
        info "killing app procs: $app..."
        for pid in $app; do
            info "killing pid: $pid"
            sudo kill "$pid"
        done
    done
fi

# if is_true $KILL_X11; then
#     info "killing x11..."

#     X11_LOCK_FILE="/tmp/.X0-lock"

#     if [[ -f "$X11_LOCK_FILE" ]]; then
#         X11_LOCK=$(cat "$X11_LOCK_FILE")
#         X11_PROC=$(ps -p "$X11_LOCK" -o comm=)
#         X11_LOCK=${X11_LOCK// /}
#         info "X11 is running with lock process: $X11_LOCK ($X11_PROC)"
#         verbose "attempting to kill X11 server..."
#         kill "$X11_LOCK"
#         elapsed=0
#         while [[ -f "$X11_LOCK_FILE" ]]; do
#             verbose "waiting for X11 server to stop..."
#             sleep 1
#             elapsed=$((elapsed+1))
#             if [[ $elapsed -gt 5 ]]; then
#                 error "X11 server is still running, unable to verify was properly killed"
#                 break
#             fi
#         done
#         info "X11 lock file has been removed"
#     else
#         info "X11 is not currently running"
#     fi
# fi

info "kill_ui.sh completed."

end_section