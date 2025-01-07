#!/usr/bin/bash

source "$TYEFI_ROOT/tools/util.sh"
CWD="$TYEFI_ROOT/bin"

if [[ -z "$1" ]]; then
    error "no ui specified, auto-switching"

    if [[ -f "~/.tyefi_ui" ]]; then
        export CURRENT_UI=$(cat ~/.tyefi_ui)
        log "current UI is: $CURRENT_UI"
    else
        warn "unable to determine current UI, looking for running processes"

        MOODE_PID=$(pidof "chromium-browser")
        if [ -z "$MOODE_PID" ]; then
            CARPLAY_PID=$(pidof "carplay.appimage")
            if [ -z "$CARPLAY_PID" ]; then
                warn "unable to find active process for chromium or carplay"
            else
                log "carplay is currently running under process $CARPLAY_PID"
                export CURRENT_UI="carplay"
            fi
        else
            log "moOde is currently running under process $MOODE_PID"
            export CURRENT_UI="moode"
        fi

        if [[ -z "$CURRENT_UI" ]]; then
            warn "unable to determine current UI, defaulting to moOde"
            # set to carplay so that the next run will switch to moode
            export CURRENT_UI="carplay"
        else
            echo "$CURRENT_UI" > ~/.tyefi_ui
        fi

        if [[ "$CURRENT_UI" == "moode" ]]; then
            log "current UI is moOde, switching to carplay"
            export TARGET_UI="carplay"
        elif [[ "$CURRENT_UI" == "carplay" ]]; then
            log "current UI is carplay, switching to moOde"
            export TARGET_UI="moode"
        else
            error "unable to determine current UI"
            export CURRENT_UI=
            exit 1
        fi
    fi
else
    log "target ui specified: $1"
    export TARGET_UI="$1"
fi
    

X11_LOCK_FILE="/tmp/.X0-lock"

if [[ -f "$X11_LOCK_FILE" ]]; then
    X11_LOCK=$(cat "$X11_LOCK_FILE")
    X11_PROC=$(ps -p $X11_LOCK -o comm=)
    X11_LOCK=${X11_LOCK// /}
    log "X11 is running with lock process: $X11_LOCK ($X11_PROC)"
    log "attempting to kill X11 server..."
    kill $X11_LOCK
    elapsed=0
    while [[ -f "$X11_LOCK_FILE" ]]; do
        log "waiting for X11 server to stop..."
        sleep 1
        elapsed=$((elapsed+1))
        if [[ $elapsed -gt 5 ]]; then
            error "X11 server is still running, unable to start UI"
            export CURRENT_UI=
            exit 1
        fi
    done
else
    warn "X11 is not currently running, starting default UI"
fi


if [[ -f "$X11_LOCK_FILE" ]]; then
    error "X11 server is still running, unable to start UI"
    export CURRENT_UI=
    exit 1
fi

if [[ "$TARGET_UI" == "moode" ]]; then
    log "switching to moOde ui"
    export CURRENT_UI="moode"
    echo "moode" > ~/.tyefi_ui
    import "$CWD/run_moode.sh"
elif [[ "$TARGET_UI" == "carplay" ]]; then
    log "switching to carplay ui"
    export CURRENT_UI="carplay"
    echo "carplay" > ~/.tyefi_ui
    import "$CWD/run_carplay.sh"
elif [[ "$TARGET_UI" == "camera" ]]; then
    log "switching to camera ui"
    export CURRENT_UI="camera"
    echo "camera" > ~/.tyefi_ui
    import "$CWD/run_camera.sh"
else
    error "unable to determine target UI: $TARGET_UI"
    export CURRENT_UI=
    exit 1
fi

