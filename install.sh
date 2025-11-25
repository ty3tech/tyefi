#!/usr/bin/bash

INSTALL_TYEFI=0
INSTALL_UNIT=0
CHECK_FOR_NEWER=0
FORCE_BUILD=0

INSTALL_LIB_ARGS=

if [[ -z "$TYEFI_ROOT" ]]; then
    echo "TYEFI_ROOT is not set, exiting..."
    exit 1
fi

while getopts "tuafpbdc" OPTION
do
	case $OPTION in
		t)
			echo "-f force_build flat was set"
            INSTALL_TYEFI=1
			;;
        u)
            INSTALL_UNIT=1
            ;;
        a)
            INSTALL_TYEFI=1
            INSTALL_UNIT=1
            INSTALL_LIB_ARGS+=" -a"
            ;;
        f)
            FORCE_BUILD=1
            INSTALL_LIB_ARGS+=" -f"
            ;;
        p)
            INSTALL_LIB_ARGS+=" -p"
            shift
            ;;
        b)
            INSTALL_LIB_ARGS+=" -b"
            shift
            ;;
        d)
            INSTALL_LIB_ARGS+=" -d"
            shift
            ;;
        c)
            INSTALL_LIB_ARGS+=" -c"
            shift
        ;;
		\?)
            echo "invalid option: $OPTION"
            exit 1
			;;
	esac
done



PY_BIN="$TYEFI_ROOT/.venv/bin"

cd "$TYEFI_ROOT" || fatal "cannot cd to tyefi root: $TYEFI_ROOT, it does not exist"
source "$TYEFI_ROOT/tools/util.sh"

venv_activate '' || fatal "cannot activate python virtual environment"

verbose "checking for modifications in libs..."


# # check for any newer source files in libs, and rebuild if necessary
# check_for_newer "./lib/rpi5_piolib"

# if [[ $NEWER_FILES_COUNT -gt 0 ]]; then
#     info "rebuilding rpi5_piolib, files have changed since last build..."
#     "$TYEFI_ROOT/lib/install_libs.sh" -p
#     verify_build_result
# else
#     verbose "rpi5_piolib is up to date"
# fi


# TOTAL_NEWER_COUNT=0
# TOTAL_NEWER_FILES=()

# for pkg in "beget" "beget_pi" "beget_ui"; do
#     check_for_newer "./lib/$pkg/src/beget" "./bin/__build/build_time" "*.py"
#     TOTAL_NEWER_COUNT=$(( TOTAL_NEWER_COUNT + NEWER_FILES_COUNT ))
#     TOTAL_NEWER_FILES+=( "${NEWER_FILES[@]}" )
# done

# if [[ "$TOTAL_NEWER_COUNT" -gt 0 ]]; then
#     warn "$TOTAL_NEWER_COUNT source files are newer than the build dir:"
#     for file in "${TOTAL_NEWER_FILES[@]}"; do
#         echo "  $file"
#     done
#     info "rebuilding beget libs..."
#     "$TYEFI_ROOT/lib/install_libs.sh" -b $FORCE_BUILD
#     verify_build_result
# else
#     verbose "beget libs are up to date"
# fi



if [[ $((INSTALL_TYEFI + INSTALL_UNIT)) -eq 0 ]]; then
    echo "no options set, checking for and building any updated packages..."
    CHECK_FOR_NEWER=1
    # INSTALL_TYEFI=1
    # exit 1
    if [[ -z "$INSTALL_LIB_ARGS" ]]; then
        INSTALL_LIB_ARGS+=" -a"
    fi
fi

if [[ -n "$INSTALL_LIB_ARGS" ]]; then
    verbose "installing libs with args: $INSTALL_LIB_ARGS"
    "$TYEFI_ROOT/lib/install_libs.sh" "$INSTALL_LIB_ARGS"
fi


SRC_ROOT="$TYEFI_ROOT/src"

if [[ $CHECK_FOR_NEWER -eq 1 ]]; then
    check_for_newer "$SRC_ROOT"

    if [[ $NEWER_FILES_COUNT -gt 0 ]]; then
        info "tyefi python package has been modified, rebuilding..."
        INSTALL_TYEFI=1
    else
        verbose "tyefi python package is up to date, skipping build step"
    fi
fi


if [[ "$INSTALL_TYEFI" -eq 1 ]]; then
    begin_section "installing tyefi python package"
        
    info "installing tyefi python package"

    # TODO: get this working with requirements.txt
    # pip install --extra-index-url=https://dl.fontawesome.com/fontawesome-free/python/simple/ fontawesome_free

    if [[ -f "$SRC_ROOT/aptdeps" ]]; then
        verbose "installing aptdeps"
        install_aptdeps "$SRC_ROOT/aptdeps"
    else
        warn "no aptdeps file found at $SRC_ROOT/aptdeps"
    fi

    info "installing tyefi python package"

    tcd "$SRC_ROOT"
    # "$PY_BIN/pip3" install setuptools
    "$PY_BIN/pip3" install -e . || fatal "cannot install tyefi python package"
    # "$PY_BIN/python3" ./setup.py install --e


    info "successfully installed tyefi python package"

    stamp_build_time "$SRC_ROOT"

    end_section
fi

# TODO: auto-update service unit when package changes unless forced off
# sudo cp "$TYEFI_ROOT/root/home/tye/.xinitrc" ~/.xinitrc

if [[ "$INSTALL_UNIT" -eq 1 ]]; then
    begin_section "installing tyefi service"

    if [[ -f /etc/systemd/system/tyefi.service ]]; then
        info "stopping tyefi service"
        sudo systemctl stop tyefi
        sudo rm /etc/systemd/system/tyefi.service
        sudo systemctl daemon-reload
    fi

    if [[ -f /etc/systemd/system/tyefi_ui.service ]]; then
        info "stopping tyefi_ui service"
        sudo systemctl stop tyefi_ui
        sudo rm /etc/systemd/system/tyefi_ui.service
        sudo systemctl daemon-reload
    fi
    # info "killing any remaining ui procs or x11 servers"
    # "$TYEFI_ROOT/bin/kill_ui.sh"

    sudo cp "$TYEFI_ROOT/root/home/tye/tyefi.sh" /home/tye/tyefi.sh
    sudo cp "$TYEFI_ROOT/root/etc/systemd/system/tyefi.service" /etc/systemd/system/tyefi.service
    sudo cp "$TYEFI_ROOT/root/home/tye/tyefi_ui.sh" /home/tye/tyefi_ui.sh
    sudo cp "$TYEFI_ROOT/root/home/tye/Desktop/tyefi_ui.desktop" /home/tye/Desktop/tyefi_ui.desktop
    # sudo cp "$TYEFI_ROOT/root/etc/systemd/system/tyefi_ui.service" /etc/systemd/system/tyefi_ui.service
    sudo systemctl daemon-reload
    sudo systemctl enable tyefi
    # sudo systemctl enable tyefi_ui
    sudo systemctl start tyefi
    # sudo systemctl start tyefi_ui
    journalctl -u tyefi -f -n 100
fi