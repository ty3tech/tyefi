#!/usr/bin/bash

source "$TYEFI_ROOT/tools/util.sh"

if [[ -f /etc/systemd/system/tyefi.service ]]; then
    log "stopping tyefi service"
    sudo systemctl stop tyefi
    sudo rm /etc/systemd/system/tyefi.service
    sudo systemctl daemon-reload
fi

sudo cp "$TYEFI_ROOT/root/etc/systemd/system/tyefi.service" /etc/systemd/system/tyefi.service
sudo systemctl daemon-reload
sudo systemctl enable tyefi
sudo systemctl start tyefi
journalctl -u tyefi -f -n 100