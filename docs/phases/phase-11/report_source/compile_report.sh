#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
"${TECTONIC:-/home/michael/.cache/drivescene-tex/tectonic}" --keep-logs --keep-intermediates main.tex
cp main.pdf DriveScene_V2_Phase11_Technical_Report.pdf
