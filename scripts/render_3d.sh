#!/bin/sh
# Regenerate the 3D preview images used in the README (docs/img/3d-top.png, docs/img/3d-bottom.png).
# Run after ANY change to Matchstick-4.0.kicad_pcb, then commit the images with the board.
# Needs kicad-cli (KiCad 10). Override with KICAD_CLI=/path/to/kicad-cli; OUT_DIR changes the output folder.
# The look (black solder mask, white silkscreen, component models shown) comes from the preset in
# scripts/render-config, so the result does not depend on anyone's own KiCad 3D-viewer settings.
set -e
cd "$(dirname "$0")/.."
KICAD_CLI=${KICAD_CLI:-$(command -v kicad-cli || echo /Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli)}
OUT_DIR=${OUT_DIR:-docs/img}
mkdir -p "$OUT_DIR"
for side in top bottom; do
  KICAD_CONFIG_HOME="$PWD/scripts/render-config" "$KICAD_CLI" pcb render --side "$side" --quality high \
    --width 2000 --height 1700 --background opaque --preset matchstick-black \
    -o "$OUT_DIR/3d-$side.png" Matchstick-4.0.kicad_pcb
done
echo "Rendered $OUT_DIR/3d-top.png and $OUT_DIR/3d-bottom.png"
