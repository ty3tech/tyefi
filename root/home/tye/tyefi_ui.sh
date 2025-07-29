#/usr/bin/bash

touch /home/tye/.tyefi_ui
date > /home/tye/.tyefi_ui

source /home/tye/.bashrc

TYEFI_ROOT=/home/tye/src/tyefi

source "$TYEFI_ROOT/lib/utils/util.sh"

pids=$(pgrep -f tyefi_ui)

for pid in $pids; do
	echo "killing existing tyefi_ui proc: $pid"
	kill $pid
done

source "$TYEFI_ROOT/.venv/bin/activate"
python3 "$TYEFI_ROOT/src/tyefi/tyefi_ui.py"

