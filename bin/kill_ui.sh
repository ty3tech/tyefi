#!/usr/bin/bash

source "$TYEFI_ROOT/tools/util.sh"
CWD="$TYEFI_ROOT/bin"

MOODE_PID=$(pgrep -f chromium-browser)
CARPLAY_PID=$(pgrep -f carplay)
TYEFI_PID=$(pgrep -f tyefi)
APP_PROCS=("$MOODE_PID" "$CARPLAY_PID" "$TYEFI_PID")

if [[ -z "$MOODE_PID" && -z "$CARPLAY_PID" && -z "$TYEFI_PID" ]]; then
    warn "no CURRENT_UI was detected, nothing to kill =("
else
    for app in "${APP_PROCS[@]}"; do
        for pid in $app; do
            info "killing pid: $pid"
            kill "$app"
        done
    done
fi

X11_LOCK_FILE="/tmp/.X0-lock"

if [[ -f "$X11_LOCK_FILE" ]]; then
    X11_LOCK=$(cat "$X11_LOCK_FILE")
    X11_PROC=$(ps -p "$X11_LOCK" -o comm=)
    X11_LOCK=${X11_LOCK// /}
    info "X11 is running with lock process: $X11_LOCK ($X11_PROC)"
    verbose "attempting to kill X11 server..."
    kill "$X11_LOCK"
    elapsed=0
    while [[ -f "$X11_LOCK_FILE" ]]; do
        verbose "waiting for X11 server to stop..."
        sleep 1
        elapsed=$((elapsed+1))
        if [[ $elapsed -gt 5 ]]; then
            error "X11 server is still running, unable to verify was properly killed"
            break
        fi
    done
    info "X11 lock file has been removed"
else
    info "X11 is not currently running"
fi

info "kill_ui.sh completed."