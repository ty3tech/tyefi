#!/usr/bin/bash


packages=("beget" "beget_ui" "beget_pi")

if [[ -d "$BUILD_DIR" ]]; then
    echo "removing existing build dir $BUILD_DIR"
    rm -rf "$BUILD_DIR"
fi

mkdir "$BUILD_DIR"
touch "$BUILD_DIR/setup.py"
touch "$BUILD_DIR/requirements.txt"



for pkg in "${packages[@]}"; do
    echo "Installing $pkg"
    pkg_path="$CWD/$pkg"
    depsfile="$pkg_path/aptdeps"
    if [ -f "$depsfile" ]; then
        echo "loading apt dependencies"
        apt_deps="$(cat "$depsfile")"

        # for  dep in $apt_deps; do
        #     echo "installing apt dependency $dep"
        # done

        echo "installing apt deps: $apt_deps"
        sudo apt-get install -y $apt_deps
    else
        echo "no aptdeps file found at $depsfile"
    fi

    echo "checking for modified build files..."
    build_files=$(find "$pkg_path/src" -type f -newer "$BUILD_DIR/build_time" -print)

    echo "merging package $pkg into build dir $BUILD_DIR"

    cp -r "$pkg_path/src/" "$BUILD_DIR"


    echo "adding pip dependencies to requirements.txt"
    cat "$pkg_path/pipdeps"
    cat "$pkg_path/pipdeps" >> "$BUILD_DIR/requirements.txt"
done

echo creating setup.py for beget package

cat << EOF > "$BUILD_DIR/setup.py"
from setuptools import setup, find_packages, find_namespace_packages

setup(name='beget',
    version='0.1',
    description='Begotten core library',
    url='https://begottenmedia.com',
    author='tye',
    author_email='tye@begottenmedia.com',
    license='MIT',
    packages=find_namespace_packages('beget.*'),
    package_dir={"":"src"},
    zip_safe=False
)
EOF

echo installing beget package

"$TYEFI_ROOT/.venv/bin/pip3" install -r "$BUILD_DIR/requirements.txt" -e $BUILD_DIR

date > "$BUILD_DIR/build_time"

