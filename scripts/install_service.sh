sudo systemctl stop tyefi.service
sudo cp /home/pi/src/begotten/tyefi/scripts/tyefi.service /etc/systemd/system
sudo systemctl daemon-reload
sudo systemctl enable tyefi.service
sudo systemctl restart tyefi.service