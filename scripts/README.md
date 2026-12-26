# Silkscreen art scripts

These scripts generate the front silkscreen footprint `Logo:callisto-starburst` (`libs/Logo.pretty/callisto-starburst.kicad_mod`): a halftone photo of the cat with a wavy starburst across the whole board. The source photo is [`docs/img/callisto.png`](../docs/img/callisto.png).

The result is **equivalent, not byte-identical**, to the committed footprint (rerun on 2026-12-25: 437 ink polygons and 405.9 mm² of ink, against 439 and 405.4 mm² committed). You only need to rerun this if you change the art, the board outline or the parts' pads.

| Script | Runs under | What it does |
|---|---|---|
| `halftone.py` | normal Python (venv) | Photo to 1-bit halftone PNG. Dots, holes and gaps are at least 0.2 mm. |
| `compose_and_trace.py` | normal Python (venv) | Merges the cat bitmap and the ray polygons into one board-sized image at 80 px/mm and traces its contours to JSON. |
| `trace_to_footprint.py` | **KiCad's Python** (`pcbnew`) | Contour JSON to a silkscreen footprint (`F.SilkS` polygons). |
| `place_footprint.py` | **KiCad's Python** | Adds a library footprint to a copy of a board. |
| `make_sunburst.py` | **KiCad's Python** | Computes the wavy rays, clips them to the board, knocks out pads and the cat's outline (1 mm gap), adds the halftone fade, and dumps the polygons to JSON. |

Two kinds of Python are needed:

```sh
KP=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3   # macOS path
python3 -m venv .venv && .venv/bin/pip install -r scripts/requirements.txt
V=.venv/bin/python
mkdir -p /tmp/art
```

## Recreate the footprint

Run from the repository root with KiCad closed (nothing here edits the real board).

```sh
# 1. Halftone the cat. Output is 16.55 mm tall; --rotate-ccw puts its base on the right (against J4).
$V scripts/halftone.py docs/img/callisto.png /tmp/art/callisto \
     --pitch 0.5 --height-mm 16.55 --local-contrast 2.0 --rotate-ccw

# 2. Trace the cat alone into a temporary footprint (make_sunburst.py needs it for the cat's outline).
$V scripts/compose_and_trace.py none /tmp/art/callisto_rot90ccw_ink-white-on-black.png /tmp/art/catonly
$KP scripts/trace_to_footprint.py /tmp/art/catonly_trace.json /tmp/art/scratch.pretty callisto-cat 186.025 104.5

# 3. Put it on a scratch copy of the board.
$KP scripts/place_footprint.py Matchstick-4.0.kicad_pcb /tmp/art/scratch.pretty callisto-cat 186.025 104.5 /tmp/art/scratch.kicad_pcb

# 4. Compute the rays. PADS_ONLY=1 knocks out pads and holes only (not whole part outlines). DUMP writes the polygons.
PADS_ONLY=1 DUMP=/tmp/art/rays.json $KP scripts/make_sunburst.py /tmp/art/scratch.kicad_pcb /tmp/art/junk.pretty F

# 5. Merge cat + rays into one image, trace it, and write the final footprint into the project library.
$V scripts/compose_and_trace.py /tmp/art/rays.json /tmp/art/callisto_rot90ccw_ink-white-on-black.png /tmp/art/final
$KP scripts/trace_to_footprint.py /tmp/art/final_trace.json libs/Logo.pretty callisto-starburst 186.025 104.5
```

Then, in KiCad (closed during editing, or reload the board): place `Logo:callisto-starburst` at **X 186.025, Y 104.5**, rotation 0, front side. Hide its reference text and mark it board-only (no schematic symbol). Run ERC and DRC.

## Things that are fixed in the scripts

- **Position of the cat:** the cat is centred at (188.895, 104.5) in `compose_and_trace.py`, with its base against J4's left edge (x = 197.17).
- **Starburst centre:** the swirl is centred on the cat's nose at (190.30, 100.47), set by `ORIGIN` in `make_sunburst.py`. It was read off the halftone image, so move it if you change the cat's size or position.
- **Ray settings** (top of `make_sunburst.py`): 12° period, 6° ink, 22° sway, 34 mm wavelength, 1 mm gap, 0.6 mm edge inset.
- **Board outline:** `make_sunburst.py` reads the extents from the board's Edge.Cuts segments (166.05..206.0, 87.5..121.5).
- **Pad knockouts:** these are rectangles (pad box plus 0.5 mm), which gives the blocky gaps around C2, the switches and J4.
- **Back side:** `make_sunburst.py ... B` generates a back-silk version, but the board does not use it. Back labels and text are plain KiCad text, not generated.
