#!/usr/bin/bash


source "$TYEFI_ROOT/tools/util.sh"

tcd "$TYEFI_ROOT/dsp"

if [[ -z "$1" ]]; then
    echo "no profile name specified, defaulting to 'tyefi'"
    prof_name="tyefi"
else
    echo "updating using profile name: $1"
    prof_name="$1"
fi

prof_dir="./profiles/$prof_name"

if [[ ! -d "$prof_dir" ]]; then
    info "profile folder '$prof_dir' does not exist, creating it"
    mkdir "$prof_dir"
fi

rsync -v --progress "tye@dato:/mnt/ssd1/home/tye/tyefi/dsp/profiles/$prof_name/*" "$prof_dir/"

prof_file="$prof_dir/$prof_name.xml"
params_file="$prof_dir/$prof_name.params"

if [[ -f "$prof_file" && -f "$params_file" ]]; then
    info "copying raw profile file to dsp root"
    cp "$prof_file" .
    prof_file="./$prof_name.xml"

    info "merging parameters into profile: $params_file -> $prof_file"
    mergeparameters "$prof_file" "$params_file"

    info "installing profile: $prof_file"
    dsptoolkit install-profile "$prof_file"
    checksum=$(dsptoolkit get-checksum)
    info "profile checksum: $checksum"

    meta="<metadata type=\"checksum\">$checksum</metadata>"
    info "adding checksum metadata to profile"
    sed -i "/<\/beometa>/i $meta" "$prof_file"

    info "re-installing profile with checksum: $checksum"
    dsptoolkit install-profile "$prof_file"
    checksum2=$(dsptoolkit get-checksum)

    if [[ "$checksum" == "$checksum2" ]]; then
        info "profile installed successfully"
    else
        error "profile checksums do not match! $checksum != $checksum2"
        exit 1
    fi
else
    error "profile files not found at $prof_dir"
    exit 1
fi