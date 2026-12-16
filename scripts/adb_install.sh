#!/usr/bin/env bash
# Small adb helpers for the "install an MTZ font theme on HyperOS / MIUI" flow.
# No root required. Device: any Xiaomi / Redmi / POCO phone with HyperOS or MIUI.
#
#   ./adb_install.sh push   <local.mtz> [device_dir]   # push + register with MediaStore
#   ./adb_install.sh scan   <device_file>              # register one file with MediaStore
#   ./adb_install.sh open-themes                       # open the Themes app
#   ./adb_install.sh awake                             # keep screen on while USB is attached
#   ./adb_install.sh dump-ui [out.xml]                 # dump UI hierarchy (for coordinates)
#   ./adb_install.sh shot   <out.png>                  # screenshot
set -euo pipefail

ADB="${ADB:-adb}"
THEMES_COMPONENT="com.miui.themestore/com.miui.thememanagerstore.ThemeResourceTabActivity"

case "${1:-}" in
  push)
    local_file="${2:?usage: push <local.mtz> [device_dir]}"
    dev_dir="${3:-/sdcard/Download}"
    base="$(basename "$local_file")"
    "$ADB" push "$local_file" "$dev_dir/$base"
    "$ADB" shell content call --uri content://media/external/file --method scan_file \
      --arg "$dev_dir/$base" >/dev/null
    echo "pushed + scanned: $dev_dir/$base"
    ;;
  scan)
    target="${2:?usage: scan <device_file>}"
    "$ADB" shell content call --uri content://media/external/file --method scan_file --arg "$target" >/dev/null
    echo "scanned: $target"
    ;;
  open-themes)
    "$ADB" shell am start -n "$THEMES_COMPONENT" >/dev/null
    echo "themes opened"
    ;;
  awake)
    "$ADB" shell svc power stayon usb
    "$ADB" shell input keyevent KEYCODE_WAKEUP
    echo "stay-awake on, screen woken"
    ;;
  dump-ui)
    out="${2:-ui.xml}"
    "$ADB" shell uiautomator dump /sdcard/ui.xml >/dev/null 2>&1
    "$ADB" exec-out cat /sdcard/ui.xml > "$out"
    echo "wrote $out"
    ;;
  shot)
    out="${2:?usage: shot <out.png>}"
    "$ADB" exec-out screencap -p > "$out"
    echo "wrote $out"
    ;;
  *)
    echo "usage: $0 {push|scan|open-themes|awake|dump-ui|shot} [args...]" >&2
    exit 1
    ;;
esac
