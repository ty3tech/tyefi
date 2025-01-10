#!/usr/bin/bash



echo "DSPTOOLKIT_ROOT set to $DSPTOOLKIT_ROOT"

if [[ ! -d "$DSPTOOLKIT_ROOT" ]]; then
    error "hifiberry-dsp not found at $DSPTOOLKIT_ROOT. are submodules initialized?"
    echo "cloning hifiberry-dsp to $DSPTOOLKIT_ROOT"
    git clone git@github.com:tye-begotten/hifiberry-dsp.git "$DSPTOOLKIT_ROOT"
fi

echo "installing dsptoolkit"
# "$TYEFI_ROOT/.venv/bin/pip3" install -e "$CWD/hifiberry-dsp"
import "$DSPTOOLKIT_ROOT/install-dsptoolkit-tyefi"
