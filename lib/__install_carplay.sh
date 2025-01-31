#!/usr/bin/bash


echo "installing react carplay package"
# import "$CARPLAY_ROOT/setup-tyefi.sh"

#Set path to copy appimage and autolaunch location
APPIMAGE_PATH="$TYEFI_ROOT/bin/carplay.appimage"


#create udev rule thats specific to carlinkit device
FILE=/etc/udev/rules.d/52-nodecarplay.rules
if [[ ! -f "$FILE" ]]; then
    info "Creating udev rules"
    echo "SUBSYSTEM==\"usb\", ATTR{idVendor}==\"1314\", ATTR{idProduct}==\"152*\", MODE=\"0660\", GROUP=\"plugdev\"" | sudo tee $FILE
    if [[ $? -eq 0 ]]; then
		echo -e rules created'\n'
		else
		echo -e unable to create rules'\n'
	fi
fi

# CHECK_PATTERN=("*.ts" "*.tsx")
check_for_newer "$CARPLAY_ROOT/src" "$CARPLAY_ROOT/build_time"

if [[ "$NEWER_FILES_COUNT" -gt 0 ]]; then
    info "carplay src files have changed, rebuilding react-carplay..."
    tcd "$CARPLAY_ROOT"
    npm run build:linux

	img_file="$CARPLAY_ROOT/dist/react-carplay-4.0.6-arm64.AppImage"
	if [[ -z "$img_file" ]]; then
		error "No AppImage found in $CARPLAY_ROOT/dist"
	else
		if [[ -f "$APPIMAGE_PATH" ]]; then
			info "removing existing carplay bin"
			rm -f "$APPIMAGE_PATH"
		fi

		info "copying new carplay bin from $img_file to $APPIMAGE_PATH..."
		cp "$img_file" "$APPIMAGE_PATH"
	fi
fi

if [[ -f "$APPIMAGE_PATH" ]]; then
	echo "carplay AppImage found at $APPIMAGE_PATH, skipping install"
else
	echo "carplay AppImage not found at $APPIMAGE_PATH, installing"

	echo "checking for fuse packages"

	REQUIRED_PKG="fuse"
	PKG_OK=$(dpkg-query -W --showformat='${Status}\n' $REQUIRED_PKG|grep "install ok installed")
	echo Checking for $REQUIRED_PKG: $PKG_OK
	if [ "" = "$PKG_OK" ]; then
	echo "No $REQUIRED_PKG. Setting up $REQUIRED_PKG."
	sudo apt-get --yes install $REQUIRED_PKG
	fi

	REQUIRED_PKG="libfuse2"
	PKG_OK=$(dpkg-query -W --showformat='${Status}\n' $REQUIRED_PKG|grep "install ok installed")
	echo Checking for $REQUIRED_PKG: $PKG_OK
	if [ "" = "$PKG_OK" ]; then
	echo "No $REQUIRED_PKG. Setting up $REQUIRED_PKG."
	sudo apt-get --yes install $REQUIRED_PKG
	fi

	echo "Downloading AppImage to $APPIMAGE_PATH"

	if getconf LONG_BIT | grep -q '64'; then
		echo "64 Bit Detected"
		curl -L https://github.com/rhysmorgan134/react-carplay/releases/download/v4.0.5/react-carplay-4.0.5-arm64.AppImage --output $APPIMAGE_PATH
	else
		echo "32 Bit OS not supported"
		exit 1
	fi

	echo "Download Done"

	echo "Creating executable"
	sudo chmod +x $APPIMAGE_PATH

	# echo "Creating Autostart File"

	# # sudo bash -c "echo '[Desktop Entry]
	# # Name=File Manager
	# # Exec=/home/$USER/Desktop/Carplay.AppImage
	# # Type=Application' > /etc/xdg/autostart/carplay.desktop"
fi

stamp_build_time "$CARPLAY_ROOT"

echo "All Done"
