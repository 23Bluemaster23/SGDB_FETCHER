#!/bin/sh
set -eu

#APP VAR
APP_NAME="SGDB_FETCHER"
ICON_NAME="sgdb-fetcher"
MAIN_SCRIPT="app.py"

#BUILD VAR
REQ_FILE="requirements.txt"
SRC_DIR="src"
BUILD_DIR="build"
APPDIR="$BUILD_DIR/APPDIR"
APP_DEST="$APPDIR/usr/share/$APP_NAME"
ICON_FILE="assets/sgdb-fetcher.png"
#REMOVE OLDER BUILD
rm -rf "$BUILD_DIR"
mkdir -p "$APPDIR/usr/bin" "$APP_DEST"

cp -r "$SRC_DIR"/* "$APP_DEST/"
find "$APPDIR" -type d -name "__pycache__" -exec rm -rf {} + -o -type f -name "*.pyc" -delete

#CREATE ENV
cd "$BUILD_DIR"
wget https://github.com/niess/python-appimage/releases/download/python3.15/python3.15.1-cp315-cp315t-manylinux_2_28_x86_64.AppImage
chmod +x "python3.15.1-cp315-cp315t-manylinux_2_28_x86_64.AppImage"
"./python3.15.1-cp315-cp315t-manylinux_2_28_x86_64.AppImage" --appimage-extract
cd ..
chmod -R a+rX "$BUILD_DIR/squashfs-root/"
cp -r "$BUILD_DIR/squashfs-root/opt/" "$APPDIR"
cp -r "$BUILD_DIR/squashfs-root/usr/" "$APPDIR"
"$APPDIR/usr/bin/pip3" install -r requirements.txt
#COPY ICON
if [ -f "$ICON_FILE" ]; then
    cp "$ICON_FILE" "$APPDIR/$ICON_NAME.png"
    mkdir -p "$APPDIR/usr/share/icons/hicolor/256x256/apps"
    cp "$ICON_FILE" "$APPDIR/usr/share/icons/hicolor/256x256/apps/$ICON_NAME.png"
fi

#COPY DESKTOP AND APPRUN
cp "$APP_NAME.desktop" $APPDIR
cp "AppRun" $APPDIR

#BUILD APPIMAGE
cd "$BUILD_DIR"
wget https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-x86_64.AppImage
chmod +x "appimagetool-x86_64.AppImage"
"./appimagetool-x86_64.AppImage" "APPDIR/" "$APP_NAME.appimage"
