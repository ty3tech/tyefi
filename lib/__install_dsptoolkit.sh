#!/usr/bin/bash


if [[ -z "$DSPTOOLKIT_ROOT" ]]; then
    error "DSPTOOLKIT_ROOT not set"
    exit 1
else
    echo "DSPTOOLKIT_ROOT set to $DSPTOOLKIT_ROOT"

    SITE_PKGS_DIR="$PY_SITE_PKGS/hifiberrydsp"

    if [[ -d "$SITE_PKGS_DIR" ]]; then
        check_for_newer_build "$SITE_PKGS_DIR"
    fi

    if [[ ! -d "$DSPTOOLKIT_ROOT" ]]; then
        error "hifiberry-dsp not found at $DSPTOOLKIT_ROOT. are submodules initialized?"
        echo "cloning hifiberry-dsp to $DSPTOOLKIT_ROOT"
        git clone git@github.com:tye-begotten/hifiberry-dsp.git "$DSPTOOLKIT_ROOT"
    else
        verbose "cleaning up hifiberry-dsp build artifacts"
        for dir in \("build" "hifiberrydsp.egg-info" "hifiberrydsp/__pycache__"\); do
            rm -rf "$DSPTOOLKIT_ROOT:?/$dir"
        done
    fi

    echo "installing dsptoolkit"
    # "$TYEFI_ROOT/.venv/bin/pip3" install -e "$CWD/hifiberry-dsp"
    import "$DSPTOOLKIT_ROOT/install-dsptoolkit-tyefi"

    stamp_build_time "$DSPTOOLKIT_ROOT"
    stamp_build_time "$SITE_PKGS_DIR"
fi