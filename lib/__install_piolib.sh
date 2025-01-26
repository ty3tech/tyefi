#!/usr/bin/bash

if [[ -z "$PIOLIB_ROOT" ]]; then
    error "PIOLIB_ROOT not set"
    exit 1
else
    var PIOLIB_BUILD_DIR "$PIOLIB_ROOT/build"

    if [[ -d "$PIOLIB_BUILD_DIR" ]]; then
        verbose "removing existing build directory at $PIOLIB_BUILD_DIR"
        rm -rf "$PIOLIB_BUILD_DIR"
    fi
    verbose "recreating build directory at $PIOLIB_BUILD_DIR"
    mkdir "$PIOLIB_BUILD_DIR"
    tcd "$PIOLIB_ROOT"
    verbose "calling cmake"
    # cmake -S . -B ./build
    # cmake --build /home/tye/src/tyefi/lib/rpi5_piolib/build/ws2812 --config Debug --clean-first --verbose --target all --
    cmake --build "$PIOLIB_BUILD_DIR" --config Debug --clean-first --verbose --target all --
    tcd "$PIOLIB_ROOT"
    verbose "installing piolib python package into venv: $VIRTUAL_ENV"
    pip3 install -v -r ./requirements.txt .
    tcd "$LIB_DIR"

    stamp_build_time "$PIOLIB_ROOT"
fi