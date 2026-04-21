# Proxy Cropper — GIMP Plugin

GIMP 3.x plugin that removes print bleed from images and applies rounded corners with transparency.

## Install

**Linux / macOS:**

```
chmod +x install.sh
./install.sh
```

**Windows:**

Double-click `install.bat`, or run it from a terminal.

**Manual install:** Copy `proxy-cropper/proxy-cropper.py` into your GIMP plug-ins directory inside a folder named `proxy-cropper`:

| OS      | Path                                                        |
|---------|-------------------------------------------------------------|
| Linux   | `~/.config/GIMP/3.0/plug-ins/proxy-cropper/proxy-cropper.py` |
| macOS   | `~/Library/Application Support/GIMP/3.0/plug-ins/proxy-cropper/proxy-cropper.py` |
| Windows | `%APPDATA%\GIMP\3.0\plug-ins\proxy-cropper\proxy-cropper.py` |

Restart GIMP after installing.

## Usage

Open GIMP, then go to **Filters**:

- **Proxy Cropper (Current Image)** — crops and rounds the open image, exports as PNG
- **Proxy Cropper (Batch Directory)** — processes all PNG/JPEG files in a directory
