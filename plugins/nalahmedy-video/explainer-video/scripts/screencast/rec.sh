#!/bin/bash
# usage: rec.sh NAME -> stops the current shot (if any) and starts recording NAME ; rec.sh stop
# MPEG-TS so a hard kill still leaves a clean file.
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) ;; *) echo "Windows only: this script uses gdigrab/ddagrab, PowerShell and taskkill." >&2; exit 1 ;; esac
cd "${NV_EDIT_DIR:-.}" || exit 1
if ffmpeg -v error -f lavfi -i color=black:s=256x256 -frames:v 1 -c:v h264_nvenc -f null - >/dev/null 2>&1; then ENC='h264_nvenc -preset p4 -cq 19'; else ENC='libx264 -preset veryfast -crf 19'; fi
mkdir -p rec
WD="$(pwd -W)"
if [ -f rec.pid ]; then
  sleep 1.2
  taskkill //PID "$(cat rec.pid)" //F >/dev/null 2>&1
  rm -f rec.pid
  sleep 0.5
fi
[ "$1" = "stop" ] && exit 0
cat > rec_start.ps1 <<EOF
\$a = '-hide_banner -v error -y -f gdigrab -framerate 30 -draw_mouse 0 -i "title=${NV_REC_WINDOW:-DaVinci Resolve by Blackmagic Design - 21.1.1}" -c:v $ENC -g 30 -f mpegts $WD/rec/$1.ts'
\$p = Start-Process -FilePath ffmpeg -ArgumentList \$a -WindowStyle Hidden -PassThru
[IO.File]::WriteAllText('$WD/rec.pid', [string]\$p.Id)
EOF
powershell -NoProfile -ExecutionPolicy Bypass -File rec_start.ps1 </dev/null >/dev/null 2>&1
sleep 0.8
echo "rec $1 pid $(cat rec.pid)"
