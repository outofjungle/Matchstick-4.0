# Silkscreen art scripts

These scripts generate the front silkscreen footprints `Logo:callisto-*` (in `libs/Logo.pretty/`): a halftone photo of the cat with a background radiating from its nose across the whole board. The source photo is [`docs/img/callisto.png`](../docs/img/callisto.png).

## Styles

Every style follows the same rules: centred on the cat's nose, a 1 mm bare gap around the cat, the background starts as small halftone dots next to the cat and becomes solid ink, and pads and holes are knocked out. The finer variants use the JLCPCB standard silkscreen limit (see below). Previews (3D renders on the real board) are in [`docs/img/logo-variants/`](../docs/img/logo-variants/).

| Footprint | `STYLE` | Look |
|---|---|---|
| `callisto-rays` | `rays` | Straight retro sunburst: 36 equal rays. **This is the one on the board.** |
| `callisto-wavy` | `wavy` | Wavy starburst. |
| `callisto-groovy` | `groovy` | 22 twisting, wavy arms, each a wide band plus a thin line (three-tone look). |
| `callisto-spiral` | `spiral` | 12-arm logarithmic spiral. |

Add a style by adding an entry to `STYLES` at the top of `make_sunburst.py` (number of arms, ink wedges as fractions of a period, sway, wavelength, linear and logarithmic twist).

## Print limits

The target is the JLCPCB **standard** silkscreen process: strokes and spacing of at least **0.15 mm**, from [JLCPCB's silkscreen design specifications](https://jlcpcb.com/blog/character-design-specifications). The page gives no minimum for dots specifically, so a dot is treated like a stroke: 0.15 mm diameter with at least 0.15 mm between neighbours, which makes 0.30 mm the finest possible halftone pitch.

- The cat is halftoned at **0.30 mm pitch, 0.15 mm minimum feature, 160 px/mm** (the older art used 0.5 mm and 0.2 mm at 80 px/mm). A pitch of 0.35 mm leaves a little margin if you prefer it.
- The merged bitmap is cleaned once more (`MIN_MM=0.15`: close gaps narrower than 0.15 mm, then remove ink narrower than 0.15 mm) before tracing.
- Always verify the result with `check_min_feature.py` (below).

## Scripts

| Script | Runs under | What it does |
|---|---|---|
| `halftone.py` | normal Python (venv) | Photo to 1-bit halftone PNG. Every dot, hole and gap is at least `--min-feature` mm; `--outline` is the true width of the silhouette ring. |
| `make_sunburst.py` | **KiCad's Python** (`pcbnew`) | Computes the background (`STYLE=wavy\|rays\|groovy\|spiral`), clips it to the board, knocks out pads, holes and the cat's 1 mm gap, adds the halftone fade, and dumps the polygons to JSON. |
| `compose_and_trace.py` | normal Python (venv) | Merges the cat bitmap and the background polygons into one board-sized image (`PPM` px/mm), cleans it to `MIN_MM`, and traces the contours to JSON. |
| `trace_to_footprint.py` | **KiCad's Python** | Contour JSON to a silkscreen footprint (`F.SilkS` polygons). |
| `place_footprint.py` | **KiCad's Python** | Adds a library footprint to a copy of a board. |
| `check_min_feature.py` | normal Python (venv) | Measures the narrowest ink and gap in a finished footprint and exits 1 if any strip or channel is narrower than the limit. |
| `make_button_model.py` | CadQuery (same venv as below) | Writes the simplified 3D STEP model of the SparkFun SMD button, `libs/3d/SparkFun_COM-08720.step`. |
| `make_xiao_model.py` | CadQuery (needs `pip install cadquery`; runs under KiCad's bundled Python 3.9 in a venv) | Writes the simplified 3D STEP model of the XIAO module, `libs/3d/XIAO_ESP32C6.step`. |
| `make_datablock.py` | normal Python (venv) | Slanted label plate with a framed 4-row monospaced logo (`labs-2026`): solid label area, frame, inverted bar, to a contour JSON. |
| `make_wordmark.py` | normal Python (venv) | Retro title lettering (border, infill, halo, drop shadow) to a contour JSON; see below. |
| `swap_logo.py` | **KiCad's Python** | Replaces the front logo footprint on the board with another `callisto-*` style. |
| `swap_title.py` | **KiCad's Python** | Puts a generated back-silk art footprint (`callisto-title`, `matchstick-4.0`) on the board at a given position, replacing an earlier one of the same name. |
| `render_3d.sh` | `kicad-cli` | Regenerates the README's 3D previews (black solder mask, white silkscreen, component models shown). The look is the `matchstick-black` preset in `render-config/10.0/3d_viewer.json`, selected through `KICAD_CONFIG_HOME`, so it does not depend on the 3D-viewer settings of whoever runs it. |
| `render_schematic.sh` | `kicad-cli`, headless Chrome, `python3` | Regenerates `docs/img/schematic.png` for the README: exports the schematic to SVG, crops it to the circuit and rasterises it. Run after a schematic change (metadata-only changes do not alter the picture). |

Two kinds of Python are needed:

```sh
KP=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3   # macOS path
python3 -m venv .venv && .venv/bin/pip install -r scripts/requirements.txt
V=.venv/bin/python
mkdir -p /tmp/art
```

## Recreate a footprint

Run from the repository root with KiCad closed (nothing here edits the real board). The result is **equivalent, not byte-identical**, to a committed footprint. Steps 1 to 3 are shared by all styles; do steps 4 and 5 once per style.

```sh
export PPM=160 MIN_MM=0.15           # 160 px/mm; clean the merged image to 0.15 mm

# 1. Halftone the cat. Output is 16.55 mm tall; --rotate-ccw puts its base on the right (against J4).
$V scripts/halftone.py docs/img/callisto.png /tmp/art/cat --pitch 0.30 --min-feature 0.15 --px-per-mm 160 \
     --height-mm 16.55 --local-contrast 2.0 --outline 0.2 --rotate-ccw

# 2. Trace the cat alone into a temporary footprint (make_sunburst.py needs it for the cat's outline).
$V scripts/compose_and_trace.py none /tmp/art/cat_rot90ccw_ink-white-on-black.png /tmp/art/catonly
$KP scripts/trace_to_footprint.py /tmp/art/catonly_trace.json /tmp/art/scratch.pretty callisto-cat 186.025 104.5

# 3. Put it on a scratch copy of the board.
$KP scripts/place_footprint.py Matchstick-4.0.kicad_pcb /tmp/art/scratch.pretty callisto-cat 186.025 104.5 /tmp/art/scratch.kicad_pcb

# 4. Compute the background for one style (wavy, rays, groovy or spiral).
#    PADS_ONLY=1 knocks out pads and holes only (not whole part outlines). DUMP writes the polygons.
S=spiral
STYLE=$S PADS_ONLY=1 DUMP=/tmp/art/rays_$S.json $KP scripts/make_sunburst.py /tmp/art/scratch.kicad_pcb /tmp/art/junk.pretty F

# 5. Merge cat + background, trace it, write the footprint into the project library, and verify it.
$V scripts/compose_and_trace.py /tmp/art/rays_$S.json /tmp/art/cat_rot90ccw_ink-white-on-black.png /tmp/art/final_$S
$KP scripts/trace_to_footprint.py /tmp/art/final_$S\_trace.json libs/Logo.pretty callisto-$S 186.025 104.5 "Cat halftone + $S background"
$V scripts/check_min_feature.py libs/Logo.pretty/callisto-$S.kicad_mod 0.15 160
```

To use a style, in KiCad (closed during editing, or reload the board): place `Logo:callisto-<style>` at **X 186.025, Y 104.5**, rotation 0, front side, remove the old art footprint, hide its reference text and mark it board-only (no schematic symbol). Run ERC and DRC, then `scripts/render_3d.sh` (see `AGENTS.md`).

## Back title lettering

The CALISTO title on the back is retro 3D lettering in the style of 90s computer-generated logos: heavy slanted sans-serif letters, filled solid, with a solid outline around the whole group and the letters extruded toward the lower right. A bare keyline separates the letters from the extrusion, which is drawn as an outline filled with halftone dots. `make_wordmark.py` builds it as exact vector geometry (sharp corners, straight sweeps) and the result is the footprint `Logo:callisto-title`.

Options of `make_wordmark.py`: `--infill fill|none` (filled or bare letters), `--shadow dots|solid|bands` (extrusion fill; bands are stacked stripes like the reference), `--width`, `--border` 0.15 mm, `--keyline` 0.20 mm, `--extrude-x/-y` 1.1 x 1.5 mm, `--tracking` 0.03 em, dots 0.20 mm at 0.35 mm pitch. Bare pockets under 0.09 mm2 are filled, because they cannot print.

The title font is **Barlow Black Italic** (the wider cut; **Barlow Condensed Black Italic** is used for MATCH / STICK / 4.0), licensed under the SIL Open Font License, from [Google Fonts](https://fonts.google.com/specimen/Barlow). The font files are not in this repository; download them once:

```sh
curl -L -o /tmp/art/Barlow-BlackItalic.ttf https://raw.githubusercontent.com/google/fonts/main/ofl/barlow/Barlow-BlackItalic.ttf
curl -L -o /tmp/art/BarlowCondensed-BlackItalic.ttf https://raw.githubusercontent.com/google/fonts/main/ofl/barlowcondensed/BarlowCondensed-BlackItalic.ttf
```

```sh
# canvas 32.0 x 5.8 mm, centred at (183.2, 91.1): the whole top strip
$V scripts/make_wordmark.py /tmp/art/Barlow-BlackItalic.ttf /tmp/art/title.json --text CALISTO --width 32.0 --height 5.8 --infill fill --shadow dots \
    --tracking 0.28 --extrude-x 1.3 --extrude-y 1.5
$KP scripts/trace_to_footprint.py /tmp/art/title.json libs/Logo.pretty callisto-title 183.2 91.1 "CALISTO title lettering"
$V scripts/check_min_feature.py libs/Logo.pretty/callisto-title.kicad_mod 0.15 160
# put it on the board (removes the previous title), then render the previews
$KP scripts/swap_title.py Matchstick-4.0.kicad_pcb libs/Logo.pretty callisto-title 183.2 91.1
```

**MATCH / STICK / 4.0.** The board name below U2 is the same style on three right-aligned lines (`|` separates the lines; `--align right --anchor right`). The canvas is 13.6 x 10.8 mm centred at (194.6, 115.4):

```sh
$V scripts/make_wordmark.py /tmp/art/BarlowCondensed-BlackItalic.ttf /tmp/art/m40.json --text "MATCH|STICK|4.0" --align right --anchor right \
    --width 13.6 --height 10.8 --infill fill --shadow dots --tracking 0.06 --line-gap 0.25 --extrude-x 1.3 --extrude-y 1.5
$KP scripts/trace_to_footprint.py /tmp/art/m40.json libs/Logo.pretty matchstick-4.0 194.6 115.4 "MATCH STICK 4.0 stacked lettering"
$KP scripts/swap_title.py Matchstick-4.0.kicad_pcb libs/Logo.pretty matchstick-4.0 194.6 115.4
```

The title canvas is the whole top strip on the back (x 167.2 to 199.2, y 88.2 to 94.0): from the XIAO end to J4's first pad, above the XIAO's pin-1 mark. The art is drawn as it reads from the printed side, and the footprint is flipped to B.Cu so KiCad mirrors it correctly.

## Verifying the print limit

`check_min_feature.py FOOTPRINT [LIMIT_MM] [PPM]` rasterises the footprint and removes ink and fills gaps narrower than the limit (default 0.15 mm); whatever changes is a violation. Where two round dots nearly touch, the pinch point is always narrower than any limit, so spots under 0.03 mm² (tips and cusps that print shut) are reported as "pinch points" and tolerated, while real strips and channels fail.

Result for the committed footprints (2026-12-26): `callisto-rays`, `-wavy`, `-groovy` and `-spiral` pass. An earlier footprint (`callisto-starburst`, 0.5 mm pitch) had 70 ink strips narrower than 0.15 mm, because in the older `halftone.py` the silhouette outline was eroded with a diameter where a radius was meant, so a requested 0.25 mm outline was only 0.125 mm wide. This is fixed in the script and that footprint was removed.

## Things that are fixed in the scripts

- **Position of the cat:** the cat is centred at (188.895, 104.5) in `compose_and_trace.py`, with its base against J4's left edge (x = 197.17).
- **Centre of the background:** the pattern is centred on the cat's nose at (190.30, 100.47), set by `ORIGIN` in `make_sunburst.py`. It was read off the halftone image, so move it if you change the cat's size or position.
- **Style settings** (the `STYLES` table in `make_sunburst.py`): arms, ink wedges, sway, wavelength, twist. 1 mm gap around the cat, 0.6 mm edge inset.
- **Halftone fade next to the cat:** 0.5 mm dot lattice at 45°, 5 dot bands growing from 0.16 mm to 0.35 mm diameter, then 4 bands of shrinking bare holes (0.32 mm down to 0.16 mm), 0.5 mm per band, then solid.
- **Board outline:** `make_sunburst.py` reads the extents from the board's Edge.Cuts segments (166.05..206.0, 87.5..121.5).
- **Pad knockouts:** these are rectangles (pad box plus 0.5 mm), which gives the blocky gaps around C2, the switches and J4.
- **Back side:** `make_sunburst.py ... B` generates a back-silk version, but the board does not use it. Back labels and text are plain KiCad text, not generated.

**Maker mark `labs-2026`.** A 18.61 x 5.5 mm parallelogram leaning right by 7 degrees (the angle of Barlow Italic, as in the CALISTO title). The left 12.93 mm is a solid label area to write on; its outer edge stops 1.23 mm short of the silk line at the XIAO's antenna end (x 187.15), the same inset as the logo end has from the line at x 166.15, and it covers the H2 mounting hole (the fab clips silk at the drill). The generator can cut a round clearance out of the plate with `--hole X Y R` (canvas coordinates), which this board does not use; attached to it is the 5.0 mm logo in a 0.15 mm frame: two plain hex rows, a solid bar with LABS knocked out, a plain year row, 1.0 mm cap height, outer corner radius 0.3 mm, all sheared with the plate. The font is Sono (SIL OFL, [Google Fonts](https://fonts.google.com/specimen/Sono)), a monospaced sans-serif with rounded terminals, instantiated at weight 650 (700 passes the 0.15 mm check, 750 does not). The generator drops the dot in Sono's zero, which is too fine for silk. Get the font and make the static instance once:

```sh
mkdir -p /tmp/art && curl -L -o "/tmp/art/Sono-VF.ttf" "https://raw.githubusercontent.com/google/fonts/main/ofl/sono/Sono%5BMONO%2Cwght%5D.ttf"
$V -m fontTools.varLib.instancer /tmp/art/Sono-VF.ttf MONO=1 wght=650 -o /tmp/art/Sono-650.ttf
$V scripts/make_datablock.py /tmp/art/Sono-650.ttf /tmp/art/labs.json --label 12.932
$KP scripts/trace_to_footprint.py /tmp/art/labs.json libs/Logo.pretty labs-2026 176.6537 117.9 "Maker-mark plate: slanted solid label area plus framed 0x76 / 6563 / LABS / 2026 logo; see scripts/"
$V scripts/check_min_feature.py libs/Logo.pretty/labs-2026.kicad_mod 0.15 160
$KP scripts/swap_title.py Matchstick-4.0.kicad_pcb libs/Logo.pretty labs-2026 176.6537 117.9
```

**XIAO and button 3D models.** `libs/3d/XIAO_ESP32C6.step` and `libs/3d/SparkFun_COM-08720.step` are generated, not drawn by hand, so it can be tuned in the script and rebuilt: create a venv from KiCad's Python (`$KP -m venv cq && cq/bin/pip install cadquery`), then `cq/bin/python scripts/make_xiao_model.py libs/3d/XIAO_ESP32C6.step` and `cq/bin/python scripts/make_button_model.py libs/3d/SparkFun_COM-08720.step`. Re-render the previews afterwards.
