#!/usr/bin/env bash
# Run after: pyinstaller copyright_guard.spec (onedir build)
# Fixes com.apple.installer.pagecontroller error -1 on macOS.

set -e
DIR=dist/copyright-guard
APP=$DIR/copyright-guard
if [[ ! -f "$APP" ]]; then
  echo "Not found: $APP. Run: pyinstaller copyright_guard.spec"
  exit 1
fi
echo "Removing quarantine from $DIR..."
xattr -cr "$DIR"
echo "Signing $APP (ad-hoc)..."
codesign --force --deep --sign - "$APP"
echo "Done. Run: ./$APP  or open $DIR in Finder and double-click copyright-guard."
exit 0
