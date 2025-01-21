#!/usr/bin/bash

INSTALL_PKG=0
INSTALL_UNIT=0

if [[ -z "$TYEFI_ROOT" ]]; then
    echo "TYEFI_ROOT is not set, exiting..."
    exit 1
fi

while getopts "pua" OPTION
do
	case $OPTION in
		p)
			echo "-f force_build flat was set"
            INSTALL_PKG=1
			;;
        u)
            INSTALL_UNIT=1
            ;;
        a)
            INSTALL_PKG=1
            INSTALL_UNIT=1
            ;;
		\?)
            echo "invalid option: $OPTION"
            exit 1
			;;
	esac
done




if [[ $((INSTALL_PKG + INSTALL_UNIT)) -eq 0 ]]; then
    echo "no options set, installing all..."
    exit 1
fi


cd "$TYEFI_ROOT" || fatal "cannot cd to tyefi root: $TYEFI_ROOT, it does not exist"
source "$TYEFI_ROOT/tools/util.sh"


# check for any newer source files in libs, and rebuild if necessary
TOTAL_NEWER_COUNT=0
TOTAL_NEWER_FILES=()

for pkg in "beget" "beget_pi" "beget_ui"; do
    check_for_newer "./lib/$pkg/src/beget" "./bin/__build/build_time" "*.py"
    TOTAL_NEWER_COUNT=$(( TOTAL_NEWER_COUNT + NEWER_FILES_COUNT ))
    TOTAL_NEWER_FILES+=( "${NEWER_FILES[@]}" )
done

if [[ "$TOTAL_NEWER_COUNT" -gt 0 ]]; then
    warn "$TOTAL_NEWER_COUNT source files are newer than the build dir:"
    for file in "${TOTAL_NEWER_FILES[@]}"; do
        echo "  $file"
    done
    info "rebuilding beget libs..."
    "$TYEFI_ROOT/lib/install_libs.sh -b"
else
    verbose "beget libs are up to date"
fi


if [[ "$INSTALL_PKG" -eq 1 ]]; then
    begin_section "installing tyefi python package"
        
    venv_activate '' || fatal "cannot activate python virtual environment"

    info "installing tyefi python package"
    SRC_ROOT="$TYEFI_ROOT/src"

    if [[ -f "$SRC_ROOT/aptdeps" ]]; then
        verbose "installing aptdeps"
        install_aptdeps "$SRC_ROOT/aptdeps"
    else
        warn "no aptdeps file found at $SRC_ROOT/aptdeps"
    fi

    info "installing tyefi python package"

    pip3 install -e "$SRC_ROOT" || fatal "cannot install tyefi python package"

    info "successfully installed tyefi python package"

    end_section
fi


if [[ "$INSTALL_UNIT" -eq 1 ]]; then
    begin_section "installing tyefi service"

    if [[ -f /etc/systemd/system/tyefi.service ]]; then
        log "stopping tyefi service"
        sudo systemctl stop tyefi
        sudo rm /etc/systemd/system/tyefi.service
        sudo systemctl daemon-reload
    fi

    sudo cp "$TYEFI_ROOT/root/etc/systemd/system/tyefi.service" /etc/systemd/system/tyefi.service
    sudo systemctl daemon-reload
    sudo systemctl enable tyefi
    sudo systemctl start tyefi
    journalctl -u tyefi -f -n 100
fi