#!/bin/sh
# Regenerate docs/img/schematic.png (the schematic picture used in the README).
# Exports the schematic to SVG with kicad-cli, crops the view to the circuit and rasterises it with headless
# Chrome (macOS path below; override with CHROME=/path/to/chrome). Run after any schematic change.
# Needs kicad-cli (KiCad 10, override with KICAD_CLI=/path/to/kicad-cli), Chrome and python3.
set -e
cd "$(dirname "$0")/.."
KICAD_CLI=${KICAD_CLI:-$(command -v kicad-cli || echo /Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli)}
CHROME=${CHROME:-"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"}
OUT=${OUT:-docs/img/schematic.png}
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
"$KICAD_CLI" sch export svg --exclude-drawing-sheet -o "$TMP" Matchstick-4.0.kicad_sch >/dev/null 2>&1
python3 -I - "$TMP" <<'PY'
import re, sys
d = sys.argv[1]
t = open(d + "/Matchstick-4.0.svg").read()
# crop the A4 page to the circuit (mm): x 30..274, y 28..153
t = re.sub(r'width="[^"]*" height="[^"]*" viewBox="[^"]*"', 'width="2440" height="1250" viewBox="30 28 244 125"', t, count=1)
open(d + "/crop.svg", "w").write(t)
open(d + "/crop.html", "w").write('<html><body style="margin:0;background:#f5f4ef"><img src="crop.svg" width="2440" height="1250" style="display:block"></body></html>')
PY
"$CHROME" --headless=new --disable-gpu --hide-scrollbars --window-size=2440,1250 --force-device-scale-factor=1.5 \
  --screenshot="$TMP/out.png" "file://$TMP/crop.html" >/dev/null 2>&1
mv "$TMP/out.png" "$OUT"
echo "Rendered $OUT"
