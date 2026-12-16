# README figures — the visual system

Every figure in the top-level `README.md` is an SVG **generated** from the
Python in this folder: `python3 docs/readme/src/build.py` writes them to
`docs/readme/`, and `python3 docs/readme/src/build.py --check` exits 1 when a
committed figure (or a generated README table) differs from what the sources
produce. Never hand-edit a generated `.svg`: the next build overwrites it.

The benchmark charts and tables are built from `data/*.json`, where every row
carries the file, line and verbatim quote it came from. A number that is not in
the data is not in the README.

A figure or block whose name starts with `_` (the kit demo,
`diagrams/_demo.py`, or an experiment) is scratch: `build.py --only _demo`
writes it to `src/_render/`, never to `docs/readme/` or into the README.

## Canvas

- **Width 1000**, height as needed (a multiple of 4). GitHub shows the README
  at roughly 880-1000 px, so one unit is about one pixel.
- **Every figure is a self-contained dark card**, so it reads the same on
  GitHub's light and dark themes: `rect` at (0.5, 0.5), `width-1` x
  `height-1`, `rx` 18, filled with a vertical gradient `#12161b` -> `#0c0f13`,
  stroke `#262c35` 1 px.
- Margins 32 left and right. Header: title baseline y=50, subtitle baseline
  y=76, a 44 x 3 brand-red rule at (32, 88). Content starts at y=108. Footer:
  the source line's baseline sits 16 above the bottom edge, and content stops
  56 above the bottom (40 clear above the source line; 15 more per extra
  source line; 32 when there is no source line). A card is never shorter
  than its header.

## Brand

- The **header badge** (vector, `assets/voodoo-badge.svg`) sits top-right
  in every header: 34 tall, right edge at `width-32`, centred on the title
  block. It is an ORIGINAL drawing, not 3dfx's logo artwork: a generic chip
  glyph whose four dies stand for the V5 6000's four VSA-100 chips, and the
  words "3dfx" / "VOODOO" set in Liberation Sans Bold (SIL Open Font License
  1.1) converted to outlines. The words identify the hardware; never draw or
  embed a vendor's logo artwork. The kit inlines the badge through an
  allowlist - static shapes and gradients only, lettering as outlines (a
  `<text>`, script, link or animation is refused).

## Type

| use | family | size / weight | ink |
|---|---|---|---|
| title | sans | 26 / 700 | primary |
| subtitle | sans | 15 / 400 | secondary |
| node title | sans | 16 / 600 | primary |
| node detail | sans or mono | 13.5 / 400 | secondary |
| edge label | sans | 12.5 / 400 | secondary |
| group label | sans, UPPERCASE, letter-spacing 1.2 | 12 / 700 | `#8c97a4` |
| footnote / source | sans | 12 / 400 | muted |
| body text | sans | 13.5 / 400 | secondary |
| legend | sans | 13 / 400 | secondary |
| badge | sans | 12.5 / 400 | secondary |
| stat value | sans | 28 / 600 | primary |
| stat unit | sans | 15 / 400 | secondary |
| stat label | sans | 13 / 400 | secondary |
| category label | sans | 13.5 / 400 | secondary |
| tick label | sans | 12.5 / 400 | secondary |
| axis title | sans | 12.5 / 400 | muted |
| value label | sans | 12.5 / 600 | primary |
| reference label | sans | 12 / 600 | secondary |
| chart note | sans | 12 / 400 | muted |

- Three weights only: 400, 600 and 700. A face missing 500 would fall back
  to a different weight on each platform.
- **sans** = `'Helvetica Neue', Helvetica, Arial, 'Liberation Sans', Arimo,
  'Nimbus Sans', sans-serif` — metric-compatible faces on macOS, Windows and
  Linux, so layouts hold.
- **mono** = `'SF Mono', Menlo, Consolas, 'Liberation Mono', Cousine,
  monospace` — for file, function and register names.
- Inks: primary `#eef1f4`, secondary `#a9b3be`, muted `#7a8592`.
- **Text never overflows its box.** The kit sizes every box with a generous
  per-character estimate (wide and capital letters count more, accented and
  other non-ASCII letters never less than their measured width) and raises
  when a label does not fit with 12 % to spare. Where text is only PLACED - the
  gaps between legend keys, the padding inside a badge - it uses the measured
  Arial/Liberation advances, so spacing reads even. Baselines are computed
  (`y = centre + 0.35 * size`), never left to `dominant-baseline`, which
  engines render differently.
- Text that XML cannot carry (control characters) is refused, not dropped.

## Identity colours — one meaning in every figure

| role | hex | used for |
|---|---|---|
| OpenGL ICD | `#338ced` | our MesaFX ICD, `opengl32.dll` |
| Glide | `#e76624` | `glide3x.dll`, `glide2x.dll` |
| kernel driver | `#00a888` | vcr-kmd: `vcrmp.sys` + `vcrdd.dll` |
| vendor / vintage | `#d28e05` | AmigaMerlin, the vintage H5 lane |
| AI and chat | `#e24d8b` | the chat brain, models, shared memory |
| agent and fleet | `#0aac23` | the retro agent, fleet boxes |
| hardware | `#9887ef` | VSA-100, the board, the monitor |
| neutral | `#8b96a3` | games, Windows, files |

- **Node:** `rect` rx 10; fill = the identity colour mixed 16 % into the panel
  `#161b21`; stroke = the identity colour at 75 % opacity, 1.5 px; a 5 px accent
  bar inside the left edge in the identity colour; title in primary ink, detail
  in secondary ink.
- **Group:** `rect` rx 14, fill white at 2.5 % opacity, dashed stroke
  `#3a434f` 1.25 px (`6 4`), label at its top-left.
- **Edge:** 1.75 px `#8a95a2` with a filled arrowhead; dashed (`5 4`) for an
  optional or alternative path; a label sits on a pill (fill `#0f1216`, stroke
  `#2a313b`, rx 8) on the middle of the longest segment - or beside it (right
  of a vertical, above a horizontal) when the segment is too short to show
  the line and its arrowhead on both sides of the pill.

## Charts

Charts follow the data-visualisation method this repo uses (form first, colour
last, colour validated by script, one axis, thin marks, a table view).

- Plot panel `#151a20` inside the card; gridlines `#252c35` 1 px; baseline and
  axis `#4a535e`; tick labels 12.5 px secondary ink; axis titles 12.5 px muted.
- **Stack colours, fixed order — the colour follows the driver stack in every
  chart, never its rank:**

  | slot | stack | hex |
  |---|---|---|
  | 1 | all ours (our ICD + our Glide + our kernel driver) | `#338ced` |
  | 2 | AmigaMerlin (the vendor-derived reference driver) | `#e76624` |
  | 3 | hybrid (our ICD over the vendor Glide or kernel driver) | `#00a888` |
  | 4 | vintage H5 lane | `#d28e05` |
  | 5 | published third-party result | `#e24d8b` |

  Validated with the dataviz `validate_palette.js --mode dark --surface
  #151a20`: lightness, chroma, adjacent CVD separation (worst ΔE 11.1),
  normal-vision floor (worst ΔE 21.1) and 3:1 contrast all pass.
- Bars 18-22 thick (18 when bars are grouped, 22 alone), zero-based, 4 px
  rounded at the data end and square at the baseline, 2 px gap between
  neighbours. Values at the bar end in primary ink. Text never wears the
  series colour. A delta (negative values) grows LEFT of a zero line drawn in
  the axis colour inside the plot, its value label left of its end.
- Dot plots: markers at least 8 units with a 2-unit ring in the panel colour,
  each stack in its own shape as well as its colour; markers that would cover
  each other fan into lanes, top to bottom in stack-slot order in every row.
  A dot encodes position, not length, so a dot plot may start its axis above
  zero (`zero=False`) - say so in the axis title.
- Line charts: 2-unit lines; every point marked up to 20 positions, only each
  line's last point past that. A direct label (value, then name) at each
  line's end names it, so such a chart has no legend.
- An axis always holds every value it plots, and every value label fits
  inside the plot: a fixed domain that cannot do both fails the build.
- **Numbers are exact.** A value label prints the value with the fewest
  decimals (at most 4) that show every value of the chart exactly - 146.8 and
  99.0 - or the figure chooses a rounding (`value_format`). Tick labels carry
  the decimals their STEP needs, so no two read alike; an axis reaching
  10,000 counts in K and 1,000,000 in M. Negative numbers take a true minus
  (`−`, U+2212).
- A legend whenever a chart has two series or more, directly ABOVE the chart
  it keys (a figure may carry several charts), in stack order.
- **Every chart has a table twin in the README** (the table view), generated
  from the same data: `build.py` registers `<figure>-table-<n>` for the n-th
  chart of each figure and writes it between
  `<!-- readme:gen <figure>-table-<n> -->` markers. Missing markers fail the
  build and `--check`; a `MARKDOWN` entry of the same name replaces the
  automatic table.
- A README image cannot hover, so there are no tooltips: the value labels and
  the table carry the numbers.

## Safe SVG for GitHub

GitHub shows a repository SVG through `<img>`, which blocks scripts and
external loads. So: no `<script>`, no `<foreignObject>`, no external `href`,
no web fonts, no raster `<image>`. Every figure has `role="img"`, a `<title>`
and a `<desc>`, named by `aria-labelledby` (the title) and
`aria-describedby` (the description, which also carries every chart's data);
coordinates carry at most two decimals; target size < 60 KB.

## Checking a figure

`python3 docs/readme/src/render.py [name ...]` renders each SVG with headless
Chrome at 900 px wide on GitHub's light (`#ffffff`) and dark (`#0d1117`) page
colours into `docs/readme/src/_render/` (not committed), plus a contact sheet;
a name is looked up in `docs/readme/` and then in `src/_render/`, so
`render.py _demo` shows the kit demo. Look at every PNG before committing: the
build checks geometry, not taste.
