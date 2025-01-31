#!/usr/bin/bash

CWD="$TYEFI_ROOT/bin"
source "$CWD/__init.sh"

begin_section "switch_ui.sh"

# INFO: X11 WINDOWS SEARCH
# Jan 27 13:44:39 tyefi python3[46624]: Defaulting to search window name, class, and classname
# Jan 27 13:44:39 tyefi python3[46623]: INFO: 961: 
# Jan 27 13:44:39 tyefi python3[46623]: INFO: 4194304: Chromium clipboard
# Jan 27 13:44:39 tyefi python3[46623]: INFO: 6291457: react-carplay
# Jan 27 13:44:39 tyefi python3[46623]: INFO: 6291459: react-carplay
# Jan 27 13:44:39 tyefi python3[46623]: INFO: 4194307: 
# Jan 27 13:44:39 tyefi python3[46623]: INFO: 4194306: Electron
# Jan 27 13:44:39 tyefi python3[46623]: INFO: 6291460: 

MOODE_WIN_IDS=()
CARPLAY_WIN_IDS=()
CAMERA_WIN_IDS=()
TYEFI_WIN_IDS=()

info "X11 WINDOWS SEARCH"
win_ids=$(xdotool search "(.*?)")
for win_id in $win_ids; do  
    win_name=$(xdotool getwindowname "$win_id")
    if [[ "$win_name" == "$MOODE_PROC_NAME" ]]; then
        MOODE_WIN_IDS+=("$win_id")
        info "found moode window: '$win_name'[$win_id]"
    elif [[ "$win_name" == "$CARPLAY_PROC_NAME" ]]; then
        CARPLAY_WIN_IDS+=("$win_id")
        info "found carplay window: '$win_name'[$win_id]"
    elif [[ "$win_name" == "$CAMERA_PROC_NAME" ]]; then
        CAMERA_WIN_IDS+=("$win_id")
        info "found camera window: '$win_name'[$win_id]"
    elif [[ "$win_name" == "$TYEFI_PROC_NAME" ]]; then
        TYEFI_WIN_IDS+=("$win_id")
        info "found tyefi window: '$win_name'[$win_id]"
    else
        info "found unknown window: '$win_name'[$win_id]"
    fi
done

ACTIVE_WIN=$(xdotool getactivewindow)
info "X11 ACTIVE WINDOW: $ACTIVE_WIN"

info "LIST OF ACTIVE SOUND HW CLIENTS"
lsof /dev/snd/*

if [[ -z "$1" ]]; then
    TARGET_UI=
else
    TARGET_UI="$1"
fi

determine_current_ui() {
    if [[ -f "$HOME/.tyefi_ui" ]]; then
        CURRENT_UI=$(cat ~/.tyefi_ui)
        info "current UI is: $CURRENT_UI"
    else
        warn "unable to determine current UI, looking for running processes"

        MOODE_PID=$(pgrep -f chromium-browser)
        MOODE_PID=$(pgrep -f chromium-browser)
        if [ -z "$MOODE_PID" ]; then
            CARPLAY_PID=$(pgrep -f carplay.appimage)
            CARPLAY_PID=$(pgrep -f carplay.appimage)
            if [ -z "$CARPLAY_PID" ]; then
                warn "unable to find active process for chromium or carplay"
            else
                verbose "carplay is currently running under process $CARPLAY_PID"
                verbose "carplay is currently running under process $CARPLAY_PID"
                export CURRENT_UI="carplay"
            fi
        else
            verbose "moOde is currently running under process $MOODE_PID"
            verbose "moOde is currently running under process $MOODE_PID"
            export CURRENT_UI="moode"
        fi

        if [[ -z "$CURRENT_UI" ]]; then
            warn "unable to determine current UI, defaulting to moOde"
            if [[ -z "$TARGET_UI" ]]; then
                # if not ui was specified, we are going to auto-switch to the next ui
                # so set current_ui to carplay so that the next run will switch to moode
                export CURRENT_UI="carplay"
            else
                # otherwise set the current_ui to moode and switch to the specified ui
                export CURRENT_UI="moode"
            fi
        else
            echo "$CURRENT_UI" > ~/.tyefi_ui
        fi
    fi
}

determine_current_ui

if [[ -z "$CURRENT_UI" ]]; then
    warn "no CURRENT_UI was detected! attempting to determine again..."
    determine_current_ui
    if [[ -z "$CURRENT_UI" ]]; then
        error "still no CURRENT_UI, defaulting to carplay"
        export CURRENT_UI="carplay"
    fi
fi

if [[ -z "$TARGET_UI" ]]; then
    info "no ui specified, auto-switching"

    if [[ "$CURRENT_UI" == "moode" ]]; then
        verbose "current UI is moOde, switching to carplay"
        TARGET_UI="carplay"
    elif [[ "$CURRENT_UI" == "carplay" ]]; then
        verbose "current UI is carplay, switching to moOde"
        TARGET_UI="moode"
    else
        error "unable to determine current UI"
        export CURRENT_UI=
        TARGET_UI=
        exit 1
    if [[ "$CURRENT_UI" == "moode" ]]; then
        verbose "current UI is moOde, switching to carplay"
        TARGET_UI="carplay"
    elif [[ "$CURRENT_UI" == "carplay" ]]; then
        verbose "current UI is carplay, switching to moOde"
        TARGET_UI="moode"
    else
        error "unable to determine current UI"
        export CURRENT_UI=
        TARGET_UI=
        exit 1
    fi
else
    info "target ui specified: $1"
fi


info "CURRENT_UI=$CURRENT_UI"
info "TARGET_UI=$TARGET_UI"

if [[ "$CURRENT_UI" == "$TARGET_UI" ]]; then
    warn "target UI is the same as current UI, no action required"
    exit 0
fi


find_or_run() {
    proc_name="$1"
    run_path="$2"

    current_proc_ids=$(pgrep -f "$proc_name")
    export current_proc_ids
    if [[ -z "$current_proc_ids" ]]; then
        error "CURRENT_UI points to $CURRENT_UI, but no $proc_name proc found, starting new proc"
        source "$run_path"
    fi
}

setup_window() {
    proc_name="$1"
    run_path="$2"
    win_ids="$3"
    action="$4"

    current_proc_ids=$(pgrep -f "$proc_name")
    export current_proc_ids
    if [[ -z "$current_proc_ids" ]]; then
        error "CURRENT_UI points to $CURRENT_UI, but no $proc_name proc found, starting new proc"
        source "$run_path"
    fi

    for win_id in "${win_ids[@]}";do
        info "xdotool action: $action on win_id: $win_id"
        xdotool "$action" "$win_id"
    done
}


if [[ "$CURRENT_UI" == "moode" ]]; then
    setup_window "$MOODE_PROC_NAME" "$CWD/run_moode.sh" "windowminimize" "${MOODE_WIN_IDS[@]}"
    # xdotool windowminimize "$MOODE_WIN_ID"
elif [[ "$CURRENT_UI" == "carplay" ]]; then
    setup_window "$CARPLAY_PROC_NAME" "$CWD/run_carplay.sh" "windowminimize" "${CARPLAY_WIN_IDS[@]}"
    # xdotool windowminimize "$CARPLAY_WIN_ID"
elif [[ "$CURRENT_UI" == "camera" ]]; then
    error "what to do when camera is active ui?"
    setup_window "$CAMERA_PROC_NAME" "$CWD/run_camera.sh" "windowminimize" "${CAMERA_WIN_IDS[@]}"
    info "camera proc ids: $current_proc_ids"
else
    error "unknown or unimplemented CURRENT_UI=$CURRENT_UI" 
fi

if [[ "$TARGET_UI" == "moode" ]]; then
    setup_window "$MOODE_PROC_NAME" "$CWD/run_moode.sh" "windowactivate" "${MOODE_WIN_IDS[@]}"
    # xdotool windowactivate "$MOODE_WIN_IDS"
elif [[ "$TARGET_UI" == "carplay" ]]; then
    setup_window "$CARPLAY_PROC_NAME" "$CWD/run_carplay.sh" "windowactivate" "${CARPLAY_WIN_IDS[@]}" "windowactivate"
    # xdotool windowactivate "$CARPLAY_WIN_IDS"
elif [[ "$TARGET_UI" == "camera" ]]; then
    error "what to do when camera is active ui?"
    setup_window "$CAMERA_PROC_NAME" "$CWD/run_camera.sh" "windowactivate" "${CAMERA_WIN_IDS[@]}"
    info "camera proc ids: $current_proc_ids"
else
    warn "unknown or unimplemented CURRENT_UI=$CURRENT_UI" 
fi

# X11_LOCK_FILE="/tmp/.X0-lock"

# if [[ -f "$X11_LOCK_FILE" ]]; then
#     X11_LOCK=$(cat "$X11_LOCK_FILE")
#     X11_PROC=$(ps -p $X11_LOCK -o comm=)
#     X11_LOCK=${X11_LOCK// /}
#     info "X11 is running with lock process: $X11_LOCK ($X11_PROC)"
#     verbose "attempting to kill X11 server..."
#     kill $X11_LOCK
#     elapsed=0
#     while [[ -f "$X11_LOCK_FILE" ]]; do
#         verbose "waiting for X11 server to stop..."
#         sleep 1
#         elapsed=$((elapsed+1))
#         if [[ $elapsed -gt 5 ]]; then
#             error "X11 server is still running, unable to start UI"
#             export CURRENT_UI=
#             exit 1
#         fi
#     done
# else
#     warn "X11 is not currently running, starting default UI"
# fi


# if [[ -f "$X11_LOCK_FILE" ]]; then
#     error "X11 server is still running, unable to start UI"
#     export CURRENT_UI=
#     exit 1
# else
#     info "X11 lock file has been removed"
# fi

# echo "$TARGET_UI" > ~/.tyefi_ui
# CURRENT_UI=$(cat ~/.tyefi_ui)

# if [[ "$CURRENT_UI" != "$TARGET_UI" ]]; then
#     error "unable to set current UI to target UI: $TARGET_UI. current UI is: $CURRENT_UI"
#     export CURRENT_UI=
#     TARGET_UI=
#     exit 1
# fi

# export CURRENT_UI

# info "restarting xinit..."

# xinit

# if [[ "$TARGET_UI" == "moode" ]]; then
#     log "switching to moOde ui"
#     export CURRENT_UI="moode"
#     echo "moode" > ~/.tyefi_ui
#     import "$CWD/run_moode.sh"
# elif [[ "$TARGET_UI" == "carplay" ]]; then
#     log "switching to carplay ui"
#     export CURRENT_UI="carplay"
#     echo "carplay" > ~/.tyefi_ui
#     import "$CWD/run_carplay.sh"
# elif [[ "$TARGET_UI" == "camera" ]]; then
#     log "switching to camera ui"
#     export CURRENT_UI="camera"
#     echo "camera" > ~/.tyefi_ui
#     import "$CWD/run_camera.sh"
# else
#     error "unable to determine target UI: $TARGET_UI"
#     export CURRENT_UI=
#     exit 1
# fi

end_section