#!/usr/bin/bash

echo "TY3: python virtual environment activated: $VIRTUAL_ENV"


BUILD_DIR="$BIN_DIR/__build"
SITE_PKGS_DIR="$PY_SITE_PKGS/ty3"
PKG_DIR="$BUILD_DIR/src/ty3"


verbose "removing existing beget package"
pip3 uninstall -y ty3



info installing ty3 package

"$PY_BIN/pip3" install -r "$BUILD_DIR/requirements.txt" "$BUILD_DIR"

verbose "updating build time"
stamp_build_time "$BUILD_DIR"
stamp_build_time "$SITE_PKGS_DIR"
