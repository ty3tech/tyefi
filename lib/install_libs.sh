#!/usr/bin/bash

FORCE_BUILD=0
INSTALL_BEGET=0
INSTALL_DSPTOOLKIT=0
INSTALL_CARPLAY=0
INSTALL_PIOLIB=0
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


TEMP=$(getopt -o 'hfbcdpa' -al '--help,--force,--beget,--dsptoolkit,--carplay,--pio,--all' -n '$package' -- "$@")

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
        -p|--pio)
            INSTALL_PIOLIB=1
            shift
        ;;
        -b|--beget)
            INSTALL_BEGET=1
            shift
        ;;
        -d|--dsptoolkit)
            INSTALL_DSPTOOLKIT=1
            shift
            ;;
        -c|--carplay)
            INSTALL_CARPLAY=1
            shift
            ;;
        -a|--all)
            INSTALL_PIOLIB=1
            INSTALL_BEGET=1
            INSTALL_DSPTOOLKIT=1
            INSTALL_CARPLAY=1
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



FORCE_BUILD=0
INSTALL_BEGET=0
INSTALL_DSPTOOLKIT=0
INSTALL_CARPLAY=0
INSTALL_PIOLIB=0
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


TEMP=$(getopt -o 'hfbcdpa' -al '--help,--force,--beget,--dsptoolkit,--carplay,--pio,--all' -n '$package' -- "$@")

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
        -p|--pio)
            INSTALL_PIOLIB=1
            shift
        ;;
        -b|--beget)
            INSTALL_BEGET=1
            shift
        ;;
        -d|--dsptoolkit)
            INSTALL_DSPTOOLKIT=1
            shift
            ;;
        -c|--carplay)
            INSTALL_CARPLAY=1
            shift
            ;;
        -a|--all)
            INSTALL_PIOLIB=1
            INSTALL_BEGET=1
            INSTALL_DSPTOOLKIT=1
            INSTALL_CARPLAY=1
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
PY_SITE_PKGS="$PY_ENV/lib/python3.11/site-packages"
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



# check_for_newer() {
#     search_dir="$1"
#     verbose "checking for newer files in $search_dir"

#     if [[ ! -d "$1" ]]; then
#         error "no directory found at $search_dir"
#         export CANCEL_BUILD=1
#         return
#     fi

#     if [[ -z "$2" ]]; then
#         build_file="$search_dir/build_time"
#     else
#         build_file="$2"
#     fi

#     if [[ -f "$build_file" ]]; then
#         verbose "build_time file found at $build_file"
#     else
#         error "no build_time file found at $build_file"
#         export CANCEL_BUILD=1
#         return
#     fi
    
#     build_time=$(cat "$build_file")

#     verbose "build_time is $build_time"
#     find "$search_dir" -type f -newer "$build_file" -name "*.py"
#     dst_files=$(find "$search_dir" -type f -newer "$build_file" -name "*.py")

#     if [[ -z "$dst_files" ]]; then
#         info "no files in $1 are newer than $build_time"
#         export CANCEL_BUILD=0
#     else
#         warn "files in $search_dir are newer than $build_time:"
#         for dst_file in $dst_files; do
#             # log "      - $dst_file"
#             # log -e "\e[0;35;m$dst_file\e[0m"
#             log -e "\e[0;35m    > $dst_file\e[0m"
#         done
#         export CANCEL_BUILD=1
#     fi
# }


echo "python virtual environment activated: $VIRTUAL_ENV"


if [[ $((INSTALL_BEGET + INSTALL_DSPTOOLKIT + INSTALL_CARPLAY + INSTALL_PIOLIB)) -eq 0 ]]; then
    info "installing all packages"
    INSTALL_BEGET=1
    INSTALL_DSPTOOLKIT=1
    INSTALL_CARPLAY=1
    INSTALL_PIOLIB=1
fi


if [[ "$INSTALL_PIOLIB" -eq 1 ]]; then
    begin_section "installing rpi5_piolib"
    do_build=0
    envar PIOLIB_ROOT "$LIB_DIR/rpi5_piolib"

    if is_false $FORCE_BUILD; then
        check_for_newer "$PIOLIB_ROOT"

        if [[ "$NEWER_FILES_COUNT" -gt 0 ]]; then
            warn "$TOTAL_NEWER_COUNT source files are newer in piolib:"
            for file in "${TOTAL_NEWER_FILES[@]}"; do
                echo "  $file"
            done
            do_build=1
            import "$LIB_DIR/__install_piolib.sh"
        else
            info "skipping piolib install as it is up to date"
        fi
    else
        do_build=1
        warn "force-building beget libs"
    fi
    
    if is_true $do_build; then
        import "$LIB_DIR/__install_beget.sh"
    fi
    end_section
fi

if [[ "$INSTALL_BEGET" -eq 1 ]]; then
    begin_section "installing beget"

    do_build=0
    
    if is_false $FORCE_BUILD; then
        TOTAL_NEWER_COUNT=0
        TOTAL_NEWER_FILES=()

        for pkg in "beget" "beget_pi" "beget_ui"; do
            check_for_newer "$LIB_DIR/$pkg/src/beget" "./bin/__build/build_time" "*.py"
            TOTAL_NEWER_COUNT=$(( TOTAL_NEWER_COUNT + NEWER_FILES_COUNT ))
            TOTAL_NEWER_FILES+=( "${NEWER_FILES[@]}" )
        done

        if [[ "$TOTAL_NEWER_COUNT" -gt 0 ]]; then
            warn "$TOTAL_NEWER_COUNT source files are newer in beget:"
            for file in "${TOTAL_NEWER_FILES[@]}"; do
                echo "  $file"
            done
            do_build=1
        else
            verbose "beget libs are up to date"
        fi
    else
        do_build=1
        warn "force-building beget libs"
    fi

    if is_true $do_build; then
        import "$LIB_DIR/__install_beget.sh"
    fi
    
    end_section
else
    verbose "skipping beget install"
fi

if [[ "$INSTALL_DSPTOOLKIT" -eq 1 ]]; then
    begin_section "installing dsptoolkit"

    do_build=0
    if is_false $FORCE_BUILD; then
        check_for_newer "$LIB_DIR/hifiberry-dsp"
        if [[ "$NEWER_FILES_COUNT" -gt 0 ]]; then
            warn "$TOTAL_NEWER_COUNT source files are newer in dsptoolkit:"
            for file in "${TOTAL_NEWER_FILES[@]}"; do
                echo "  $file"
            done
            do_build=1
            import "$LIB_DIR/__install_piolib.sh"
        else
            info "skipping piolib install as it is up to date"
        fi
    else
        do_build=1
        warn "force-building beget dsptoolkit"
    fi
    
    if is_true $do_build; then
        import "$LIB_DIR/__install_dsptoolkit.sh"
    fi

    end_section
else
    verbose "skipping dsptoolkit install"
fi

if [[ "$INSTALL_CARPLAY" -eq 1 ]]; then
    begin_section "installing carplay"

    do_build=0
    if is_false $FORCE_BUILD; then
        check_for_newer "$LIB_DIR/carplay"
        if [[ "$NEWER_FILES_COUNT" -gt 0 ]]; then
            warn "$TOTAL_NEWER_COUNT source files are newer in carplay:"
            for file in "${TOTAL_NEWER_FILES[@]}"; do
                echo "  $file"
            done
            do_build=1
            import "$LIB_DIR/__install_carplay.sh"
        else
            info "skipping carplay install as it is up to date"
        fi
    else
        do_build=1
        warn "force-building beget carplay"
    fi
    
    if is_true $do_build; then
        import "$LIB_DIR/__install_carplay.sh"
    fi
    
    end_section
else
    verbose "skipping carplay install"
fi


info "install_libs finished"
