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
VENV_DIR="$APPDIR/usr/venv"
APP_DEST="$APPDIR/usr/share/$APP_NAME"
ICON_FILE="assets/sgdb-fetcher.png"
#REMOVE OLDER BUILD
rm -rf "$BUILD_DIR"
mkdir -p "$APPDIR/usr/bin" "$APP_DEST"

cp -r "$SRC_DIR"/* "$APP_DEST/"
find "$APPDIR" -type d -name "__pycache__" -exec rm -rf {} + -o -type f -name "*.pyc" -delete

#CREATE ENV
python3 -m venv --copies "$VENV_DIR"
"$VENV_DIR/bin/pip" install --upgrade pip

if [ -f $REQ_FILE ]; then
    "$VENV_DIR/bin/pip" install -r "$REQ_FILE"
fi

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
"./appimagetool-x86_64.AppImage" "$APPDIR" "$BUILD_DIR/$APP_NAME.appimage"
