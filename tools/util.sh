#!/bin/bash

ANSI_START="\e["
ANSI_NORMAL="0"
ANSI_BOLD="1"

ANSI_FG_BLACK="30"
ANSI_FG_RED="31"
ANSI_FG_GREEN="32"
ANSI_FG_YELLOW="33"
ANSI_FG_BLUE="34"
ANSI_FG_MAGENTA="35"
ANSI_FG_CYAN="36"
ANSI_FG_WHITE="37"
ANSI_FG_DEFAULT="39"

ANSI_FG_GRAY=240

ANSI_END="m"
ANSI_RESET="\e[0m"


echo "loading utility functions"


function try()
{
    [[ $- = *e* ]]; SAVED_OPT_E=$?
    set +e
}

function throw()
{
    exit $1
}

function catch()
{
    export ex_code=$?
    (( $SAVED_OPT_E )) && set +e
    return $ex_code
}

function throwErrors()
{
    set -e
}

function ignoreErrors()
{
    set +e
}


SCOPE_CMD=$ENTRY_CMD
SCOPE_DEPTH=0

log() {
    for ((i = 1; i <= SCOPE_DEPTH; i++)); do
        echo -n "    "
    done

    echo $*
}

verbose() {
    if [[ ! -z "$1" ]]; then
        log -e "\e[3;38;5;240m$1\e[0m"
    fi
}

info() {
    if [[ ! -z "$1" ]]; then
        log -e "\e[0;39mINFO: $1\e[0m"
    fi
}

warn() {
    if [[ -z "$1" ]]; then
        log -e "\e[1;33mWARNING\e[0;33m: unexpected warning occured with no information\e[0m"
    else
        log -e "\e[1;33mWARNING\e[0;33m: $1\e[0m"
    fi
}

error() {
    if [[ -z "$1" ]]; then
        log -e "\e[1;31mERROR: unexpected error occured with no information\e[0m"
        envar EXIT_CODE 2
    else
        log -e "\e[1;31mERROR: $1\e[0m"
        
    fi

    if [[ -n "$SCOPE_CMD" ]]; then
        log "ending current command $SCOPE_CMD with exit code $EXIT_CODE"
        end_cmd
    fi
}

fatal() {
    if [[ -n "$2" ]]; then
        envar EXIT_CODE "$2"
    else
        envar EXIT_CODE 1
    fi

    if [[ -z "$1" ]]; then
        envar EXIT_MSG "unexpected fatal error occured with no information"
    else
        envar EXIT_MSG "$1"
    fi
    log -e "\e[1;35mFATAL: $EXIT_MSG\e[0m"
    exit $EXIT_CODE
}

tcd() {
    log "cd to $1"
    cd "$1" || error "cannot cd to dir: $1, it does not exist"
}

cwd() {
    if [[ -z "$1" && "$1" == "-s" ]]; then
        CWD="$(dirname "${BASH_SOURCE[$SCOPE_DEPTH]}")"
        export CWD
        echo "$CWD"
    else
        CWD=$(realpath $(pwd))
        export CWD
        echo "$CWD"
    fi
}

# TODO: remove one of these and consolidate...
envar() {
    if [[ -z "$1" ]]; then
        warn "ERROR: env requires a variable name"
        exit 1
    fi

    if [[ -z "$2" ]]; then
        verbose "VAR: $1=${!1}"
    else
        verbose "VAR: $1=$2"
        export "$1"="$2"
    fi
}

var() {
    envar "$@"
}

run() {
    log "RUNNING: $*"
    eval "$*"
}

import() {
    SCOPE_FILE="$1"
    SCOPE_DIR=$(dirname "$SCOPE_FILE")
    SCOPE_CMD=$(basename "$SCOPE_FILE")
    tcd "$SCOPE_DIR"
    CWD="$SCOPE_DIR"
    export CWD
    verbose "IMPORT: $SCOPE_FILE"

    
    export SCOPE_CMD
    export SCOPE_DIR
    export SCOPE_FILE

    source "$*"
}

begin_cmd() {
    # SCOPE_DEPTH=$((SCOPE_DEPTH + 1))
    # SCOPE_CMD="$*"
    # export SCOPE_CMD
    # CWD=$(cwd)
    # export CWD

    SCOPE_DEPTH=$((SCOPE_DEPTH + 1))

    if [[ -z "$SCOPE_STACK" ]]; then
        SCOPE_STACK=("$SCOPE_CMD")
    else
        SCOPE_STACK+=("$SCOPE_FILE")
    fi

    if [[ -z "$SCOPE_CMD" ]]; then
        SCOPE_FILE="$1"
        SCOPE_DIR=$(dirname "$SCOPE_FILE")
        SCOPE_CMD=$(basename "$SCOPE_FILE")
        info "begin_cmd without import, SCOPE_CMD set to: $SCOPE_CMD"
    else
        info "begin_cmd with import, SCOPE_CMD set to: $SCOPE_CMD"
    fi

    verbose "BEGIN_CMD: $SCOPE_CMD at SCOPE_DEPTH $SCOPE_DEPTH"
    verbose "  [SCOPE_DEPTH]: $SCOPE_DEPTH"
    verbose "  [CWD]: $CWD"
    verbose "  [SCOPE_FILE]: $SCOPE_FILE"
    verbose "  [SCOPE_DIR]: $SCOPE_DIR"
}

end_cmd() {
    if [[ -z "$EXIT_CODE" ]]; then
        EXIT_CODE=0
    fi

    log "END_CMD: $SCOPE_CMD at SCOPE_DEPTH $SCOPE_DEPTH with EXIT_CODE $EXIT_CODE"
    SCOPE_DEPTH=$((SCOPE_DEPTH - 1))

    if [[ "${#SCOPE_STACK[@]}" -gt 0 ]]; then
        SCOPE_CMD="${SCOPE_STACK[${#SCOPE_STACK[@]} - 1]}"
        log "end_cmd resetting SCOPE_CMD to $SCOPE_CMD"
        unset SCOPE_STACK["${#SCOPE_STACK[@]} - 1"]
    else
        warn "end_cmd called while SCOPE_STACK is empty"
    fi

    if [[ ${#SCOPE_STACK[@]} -eq 0 ]]; then
        log "root cmd is ending..."
        log "EXIT_CODE: $EXIT_CODE"

        if [[ -n "$EXIT_MSG" ]]; then
            log "EXIT_MSG: $EXIT_MSG"
        fi
        
        sleep .1
        exit "$EXIT_CODE"
    else
        return "$EXIT_CODE"
    fi
}

get_port_file() {
    # TODO: check if extension was provided and only add it if not
    # echo instead of log so we don't get indentation
    echo "$GTRPAL_DIR"/src/ports/"$T3_PORT"/tools/"$T3_PORT"_"$1".sh
}

import_port_script() {
    PORT_FILE=$(get_port_file "$1")

    # log "running $T3_PORT $1 file $PORT_FILE"
    
    if [ -e "$PORT_FILE" ]; then
        # log "executing $T3_PORT $1 file $PORT_FILE"
        import "$PORT_FILE"
    else
        log "ERROR: $T3_PORT $1 file $PORT_FILE not found"
    fi
}

get_args() {
    if [[ (-z "$1") || (-z "$2")]]; then
        error "get_args requires at least two arguments"
    else
        START=$(($1 + 2))
        END=$(($2 + 2))
        
        echo "START=$START, END=$END"
        
        ARGS=("${@:$START:$((END - START))}")
        
        export ARGS
        echo GET_ARGS RESULT: "${ARGS[@]}"
    fi
}

venv_deactivate () {
    if [[ -z "$VIRTUAL_ENV" ]]; then
        error "no venv is active"
    fi

    log "deactivating py venv $VIRTUAL_ENV"

    # Initialize the variables required by deactivate function
    _OLD_VIRTUAL_PS1="${PS1:-}"
    _OLD_VIRTUAL_PATH="$PATH"
    if [ -n "${PYTHONHOME:-}" ] ; then
        _OLD_VIRTUAL_PYTHONHOME="${PYTHONHOME:-}"
    fi

    # reset old environment variables
    if [ -n "${_OLD_VIRTUAL_PATH:-}" ] ; then
        PATH="${_OLD_VIRTUAL_PATH:-}"
        export PATH
        unset _OLD_VIRTUAL_PATH
    fi
    if [ -n "${_OLD_VIRTUAL_PYTHONHOME:-}" ] ; then
        PYTHONHOME="${_OLD_VIRTUAL_PYTHONHOME:-}"
        export PYTHONHOME
        unset _OLD_VIRTUAL_PYTHONHOME
    fi

    # Call hash to forget past commands. Without forgetting
    # past commands the $PATH changes we made may not be respected
    hash -r 2> /dev/null

    if [ -n "${_OLD_VIRTUAL_PS1:-}" ] ; then
        PS1="${_OLD_VIRTUAL_PS1:-}"
        export PS1
        unset _OLD_VIRTUAL_PS1
    fi

    unset VIRTUAL_ENV
    unset VIRTUAL_ENV_PROMPT

    log "venv deactivated $VIRTUAL_ENV"
    log "PATH=$PATH"
}

venv_activate () {
    env="$1"

    if [[ -z "$env" ]]; then
        CWD=$(cwd)
        verbose "checking for venv from CWD: $CWD/.venv"
        if [[ -d "$CWD/.venv" ]]; then
            env="$CWD/.venv"
            info "using relative venv: $env"
        else
            error "venv_activate requires a venv argument"
            return 1
        fi
    fi

    if [[ -n "$VIRTUAL_ENV" ]]; then
        if [[ "$VIRTUAL_ENV" == "$env" ]]; then
            log "venv $VIRTUAL_ENV is already active"
            return 0
        else
            warn "venv '$VIRTUAL_ENV' is already active, it must be deactivated before activating another"
            venv_deactivate
            if [[ -n "$VIRTUAL_ENV" ]]; then
                error "venv $VIRTUAL_ENV is still active after deactivation"
                return 1
            fi
        fi
    fi

    if [[ -f "$env/bin/activate" ]]; then
        log "activating py venv $env"
        source "$env/bin/activate"
        return 0
    else
        error "venv_activate could not find activate script at $env/bin/activate"
        return 1
    fi
}

capture() {
    result="$("$@")"
    log '%s\n'$result
}

check_for_errors() {
    log "checking for errors agains result: $result"
    # result="$1"
    matches=("$@")
    unset "matches[0]"
    for match in "${matches[@]}"; do
        log "checking for error: $match"
        if [[ "$1" =~ "$match" ]]; then
            error "command error detected: ${BASH_REMATCH[0]}"
            envar EXIT_CODE 1
            break
        fi
    done
}

install_aptdeps() {
    if [[ -z "$1" ]]; then
        error "install_aptdeps requires a depsfile argument"
    else    
        depsfile="$1"
        
        if [ -f "$depsfile" ]; then
            verbose "loading apt dependencies"
            apt_deps="$(cat "$depsfile")"

            # uncomment to install one-by-one
            # for  dep in $apt_deps; do
            #     echo "installing apt dependency $dep"
            # done

            # uncomment to install all at once
            info "installing apt dependencies: $apt_deps"
            sudo apt-get install -y $apt_deps
        else
            warn "no aptdeps file found at $depsfile"
        fi
    fi
}

begin_section() {
    printf "\n\n================================================================================\n"
    echo "${1^^}"
    echo "================================================================================"
}

end_section() {
    printf "================================================================================\n\n"
}

stamp_build_time() {
    if [[ -z "$1" ]]; then
        build_dir=$(cwd)
    else
        build_dir="$1"
    fi

    if [[ -d "$build_dir" ]]; then
        verbose "stamping build time to $build_dir"
        if [[ -z "$BUILD_TIME" ]]; then
            BUILD_TIME=$(date +%s)
            export BUILD_TIME
        fi
        build_file="$build_dir/build_time"
        echo "$BUILD_TIME" > "$build_file"
        verbose "stamped build time $BUILD_TIME to $build_file"
    else
        error "no build directory found at $build_dir"
        return 1
    fi
}

check_for_newer() {
    if [[ -d "$1" ]]; then
        src_dir="$1"    
        # verbose "comparing with src_dir: $src_dir"
    else
        error "no src_dir directory found at $1"
        export CANCEL_BUILD=1
        return 2
    fi
    
    if [[ -d "$2" ]]; then
        dst_dir="$2"

        if [[ -f "$dst_dir/build_time" ]]; then
            src_build_file="$dst_dir/build_time"
            src_build_time=$(cat "$src_build_file")
            verbose "comparing with build_time file: $src_build_file: $src_build_time"
        # else
        #     verbose "no build_time found at $dst_dir/build_time, comparing with individual files in dst_dir: $dst_dir"
        fi
    elif [[ -f "$2" ]]; then
        file_name=$(basename "$2")
        if [[ "$file_name" == "build_time" ]]; then
            src_build_file="$2"
            src_build_time=$(cat "$src_build_file")
            # verbose "comparing with build_time file: $2"
        fi
    elif [[ -z "$2" &&  -f "$1/build_time"  ]]; then
        src_build_file="$1/build_time"
        src_build_time=$(cat "$src_build_file")
    else
        warn "no dst_dir directory specified or build_time found at $1. defaulting to assumption this is a first build."
        export NEWER_FILES=()
        export NEWER_FILES_COUNT=0
        return $NEWER_FILES_COUNT
    fi

    if [[ -z "$3" ]]; then
        # verbose "no pattern specified, searching *.*"
        pattern="*.*"
    else
        pattern="$3"
        # verbose "search pattern: $pattern specified"
    fi

    NEWER_FILES=()

    if [[ -n "$src_build_time" ]]; then
        # info "src_build_time is $src_build_time. checking for any files in $src_dir newer than $src_build_file"
        # find "$dst_dir" -type f -newer "$src_build_file" -name "*.py"
        dst_found=$(find "$src_dir" -type f -newer "$src_build_file" -name "$pattern")
        read -ra dst_files <<< "$dst_found"
        # verbose "found ${dst_files[@]} newer files in $dst_dir"

        for dst_file in "${dst_files[@]}"; do
            # verbose "found $dst_file"
            NEWER_FILES+=("$dst_file")
        done
    else
        # verbose "no src_build_time found at $src_dir/build_time, comparing individual file timestamps..."
        src_files=$(find "$src_dir" -type f -name "$pattern")

        # verbose "found ${src_files} files in $src_dir"

        for src_file in "${src_files[@]}"; do
            src_name=$(basename "$src_file")
            rel_file=${src_file#"$src_dir/"}
            dst_file="$dst_dir/$rel_file"
            # verbose "searching for newer file: $dst_file"

            dst_newer=$(find "$dst_file" -type f -newer "$src_file" -name "$src_name")
            if [[ ! -z "$dst_newer" ]]; then
                NEWER_FILES+=("$dst_newer")
            fi
        done
    fi

    if [[ "${#NEWER_FILES[@]}" -le 0 ]]; then
        verbose "no newer files found in $src_dir"
        NEWER_FILES_COUNT=0
    else
        NEWER_FILES_COUNT=${#NEWER_FILES[@]}
        warn "$NEWER_FILES_COUNT newer files found in $src_dir:"
        for newer_file in "${NEWER_FILES[@]}"; do
            # log "      - $dst_file"
            # log -e "\e[0;35;m$dst_file\e[0m"
            log -e "\e[0;35m    > $newer_file\e[0m"
        done
    fi

    export NEWER_FILES
    return "$NEWER_FILES_COUNT"
}