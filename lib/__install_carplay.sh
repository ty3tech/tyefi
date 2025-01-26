#!/usr/bin/bash

check_for_newer_build "$CARPLAY_ROOT"

echo "installing react carplay package"
import "$CARPLAY_ROOT/setup-tyefi.sh"

stamp_build_time "$CARPLAY_ROOT"
