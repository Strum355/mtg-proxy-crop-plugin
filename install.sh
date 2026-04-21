#!/usr/bin/env bash
set -euo pipefail

PLUGIN_NAME="proxy-cropper"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SRC="$SCRIPT_DIR/$PLUGIN_NAME/$PLUGIN_NAME.py"

if [ ! -f "$SRC" ]; then
    echo "Error: $SRC not found."
    exit 1
fi

case "$(uname -s)" in
    Linux*)  PLUG_DIR="$HOME/.config/GIMP/3.0/plug-ins" ;;
    Darwin*) PLUG_DIR="$HOME/Library/Application Support/GIMP/3.0/plug-ins" ;;
    *)
        echo "Error: Unsupported OS. On Windows, use install.bat instead."
        exit 1
        ;;
esac

DEST="$PLUG_DIR/$PLUGIN_NAME"
mkdir -p "$DEST"
cp "$SRC" "$DEST/$PLUGIN_NAME.py"
chmod +x "$DEST/$PLUGIN_NAME.py"

echo "Installed to: $DEST/$PLUGIN_NAME.py"
echo "Restart GIMP to load the plugin."
