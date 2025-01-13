#!/usr/bin/bash

FORCE_BUILD=0
INSTALL_BEGET=0
INSTALL_DSPTOOLKIT=0
INSTALL_CARPLAY=0
SHOW_HELP=0
EXIT_CODE=0

if [[ -z "$package" ]]; then
    package="install_libs.sh"
    verbose "package set to $package"
else
    verbose "package is $package"
fi

while getopts "fh" OPTION
do
	case $OPTION in
		f)
			echo "-f force_build flat was set"
            FORCE_BUILD=1
			;;
        h)
            SHOW_HELP=1
            ;;
		\?)
            SHOW_HELP=1
			EXIT_CODE=1
			;;
	esac
done


TEMP=$(getopt -o 'hfbcd' --long '--help,--force,--beget,--dsptoolkit,--carplay' -n '$package' -- "$@")

if [ $? -ne 0 ]; then
    echo 'invalid arguments, terminating...' >&2
    exit 1
fi

# Note the quotes around "$TEMP": they are essential!
eval set -- "$TEMP"
unset TEMP


while test $# -gt 0; do
    case "$1" in
        -h|--help)
            echo "$package - rebuilds all submodules and installs them"
            echo " "
            echo "$package [options] application [arguments]"
            echo " "
            echo "options:"
            echo "-h, --help                show this help message"
            echo "-f, --force               force a rebuild of the library"
            echo "-b, --beget               install beget library"
            echo "-d, --dsptoolkit          install dsptoolkit library"
            echo "-c, --carplay             install carplay library"
            exit 0
            ;;
        -f)
            shift
            FORCE_BUILD=1
        ;;
        -b|--beget)
            export INSTALL_BEGET=1
            shift
        ;;
        -d|--dsptoolkit)
            export INSTALL_DSPTOOLKIT=1
            shift
            ;;
            -c|--carplay)
            export INSTALL_CARPLAY=1
            shift
        ;;
        '--')
            shift
            break
        ;;
        *)
            error "invalid option $1"
            break
        ;;
    esac
done

echo 'Remaining arguments:'
for arg; do
        echo "--> '$arg'"
done



if [[ -z "$TYEFI_ROOT" ]]; then
    echo "TYEFI_ROOT is not set"
    echo "is $PWD the root of the tyefi project? (y/n)"
    read -r ANSWER
    if [[ "$ANSWER" == "y" ]]; then
        echo "continuing install, please set TYEFI_ROOT in .bashrc or other environment file"
        export TYEFI_ROOT=$PWD
    else
        echo "aborting install, please set TYEFI_ROOT to the root of the tyefi project"
        exit 1
    fi
fi

echo "TYEFI_ROOT set to $TYEFI_ROOT"

source "$TYEFI_ROOT/tools/util.sh"

LIB_DIR="$TYEFI_ROOT/lib"
BIN_DIR="$TYEFI_ROOT/bin"
PY_ENV="$TYEFI_ROOT/.venv"
PY_BIN="$PY_ENV/bin"
CARPLAY_ROOT="$LIB_DIR/carplay"
DSPTOOLKIT_ROOT="$LIB_DIR/hifiberry-dsp"


if [[ ! -d "$PY_ENV" ]]; then
    info "installing python virtual environment at $PY_ENV"
    python3 -m venv --system-site-packages "$PY_ENV"
else
    verbose "python virtual environment already exists at $PY_ENV"
fi

if [[ ! -z "$VIRTUAL_ENV" && "$VIRTUAL_ENV" != "$PY_ENV" ]]; then
    echo "deactivating existing virtual environment: $VIRTUAL_ENV"
    deactivate
fi

if [[ -z "$VIRTUAL_ENV" ]]; then
    source "$PY_BIN/activate"

    if [[ "$VIRTUAL_ENV" != "$PY_ENV" ]]; then
        echo "error activating virtual environment"
        exit 1
    fi
fi

echo "python virtual environment activated: $VIRTUAL_ENV"


check_for_newer() {
    verbose "checking for newer files in $1"

    if [[ ! -d "$1" ]]; then
        error "no directory found at $1"
        export CANCEL_BUILD=1
        return
    fi

    if [[ ! -f "$1/build_time" ]]; then
        warn "no build_time file found at $2"
        export CANCEL_BUILD=0
        return
    fi
    build_file="$1/build_time"
    build_time=$(cat "$build_file")
    dst_files=$(find "$1" -type f -newer "$build_file" -name "*.py")

    if [[ -z "$dst_files" ]]; then
        info "no files in $1 are newer than $build_time"
        export CANCEL_BUILD=0
    else
        warn "files in $1 are newer than $build_time"
        log $dst_files
        export CANCEL_BUILD=1
    fi
}


begin_section() {
    printf "\n\n--------------------------------------------------------------------------------\n"
    echo "${1^^}"
    echo "--------------------------------------------------------------------------------"
}

end_section() {
    printf "--------------------------------------------------------------------------------\n\n"
}


if [[ $(($INSTALL_BEGET + $INSTALL_DSPTOOLKIT + $INSTALL_CARPLAY)) -eq 0 ]]; then
    info "installing all packages"
    INSTALL_BEGET=1
    INSTALL_DSPTOOLKIT=1
    INSTALL_CARPLAY=1
fi

if [[ "$INSTALL_BEGET" -eq 1 ]]; then
    begin_section "installing beget"
    import "$LIB_DIR/__install_beget.sh"
    end_section
else
    verbose "skipping beget install"
fi

if [[ "$INSTALL_DSPTOOLKIT" -eq 1 ]]; then
    begin_section "installing dsptoolkit"
    import "$LIB_DIR/__install_dsptoolkit.sh"
    end_section
else
    verbose "skipping dsptoolkit install"
fi

if [[ "$INSTALL_CARPLAY" -eq 1 ]]; then
    begin_section "installing carplay"
    import "$LIB_DIR/__install_carplay.sh"
    end_section
else
    verbose "skipping carplay install"
fi


info "install_libs finished"
