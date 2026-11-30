#!/bin/bash
# go.sh SHOT "log line"  -> focus Resolve, log, start recording SHOT
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) ;; *) echo "Windows only: this script uses gdigrab/ddagrab, PowerShell and taskkill." >&2; exit 1 ;; esac
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "${NV_EDIT_DIR:-.}" || exit 1
[ -n "$2" ] && echo "$1 | $2" >> shots.txt
powershell -NoProfile -ExecutionPolicy Bypass -File "$HERE/focus.ps1" </dev/null >/dev/null 2>&1
"$HERE/rec.sh" "$1"
