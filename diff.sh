#!/usr/bin/bash


source "$TYEFI_ROOT/tools/util.sh"

# check_for_newer "./.venv/lib/python3.11/site-packages/beget" "./lib/beget/src/beget" "*.py" 
# check_for_newer "./.venv/lib/python3.11/site-packages/beget" "./bin/__build/build_time" "*.py" 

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
fi

# check_for_newer "./lib/beget/src/beget" "./bin/__build/build_time" "*.py" 
# check_for_newer "./lib/beget_pi/src/beget" "./bin/__build/build_time" "*.py" 
# check_for_newer "./lib/beget_ui/src/beget" "./bin/__build/build_time" "*.py" 
# check_for_newer "./.venv/lib/python3.11/site-packages/beget/pi" "./lib/beget_pi/src/beget/pi" "*.py"
# check_for_newer "./.venv/lib/python3.11/site-packages/beget/ui" "./lib/beget_ui/src/beget/ui" "*.py"
