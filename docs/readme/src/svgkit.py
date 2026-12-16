"""svgkit - the shared figure kit for the README's generated SVGs.

STYLE.md (this folder) is the binding design spec and this module is its
executable form: every token below is copied from it, and
tests/python/test_readme_figures.py pins the stack and identity colours to the
tables there. Change STYLE.md first, then this file.

A figure is a short module in diagrams/ that builds a Figure:

    from svgkit import Figure

    def stack():
        f = Figure('stack', title='Our stack on the Voodoo 5 6000',
                   subtitle='Every layer between the game and the board',
                   source='Source: voodoo-cleanroom/README.md')
        icd = f.node(32, 108, 288, 72, 'OpenGL ICD', 'opengl32.dll', role='icd')
        glide = f.node(32, 216, 288, 72, 'Glide 3', 'glide3x.dll', role='glide')
        f.connect(icd, glide, label='triangles')
        return f

    FIGURES = [stack]

Conventions
-----------
* Units are SVG user units on a 1000-wide canvas, about one pixel each in the
  README. Boxes are (x, y, w, h) with (x, y) the TOP-LEFT corner. Text
  positions are BASELINES unless v='middle' (then y is the visual centre and
  the baseline is computed as y + 0.35 * size, as STYLE.md requires).
* Node, group and chip geometry sits on the 4-unit grid; use columns() and
  rows() to divide the 936-wide content area.
* Colour follows meaning, never position: a node takes an identity ROLE
  ('icd', 'glide', 'kernel', 'vendor', 'ai', 'agent', 'hardware', 'neutral'),
  a chart series takes a STACK key ('all-ours', 'amigamerlin', 'hybrid',
  'vintage', 'published'). Series are dicts keyed by stack; their order and
  colour come from STACK_ORDER, whatever order the caller wrote them in.
* Text never wears a data colour, and brand red belongs to the logo and the
  header rule only. The kit refuses both.
* Nothing is drawn wrong quietly. Figure.svg() raises LayoutError - naming the
  figure and the label - when a label does not fit its box with 12 % to spare,
  when two things overlap, when an edge runs through a box, when a node
  straddles a group border, or when anything leaves the 32-unit margins.
* Output is deterministic: ids are prefixed with the figure name, numbers
  carry at most two decimals, and nothing depends on time or dict order.

API at a glance (the docstrings carry the detail)
-------------------------------------------------
Figure(name, title=, subtitle=, source=, height=None, desc=None)
    width is 1000, always; height None = fit the content. Header, card, logo
    and footer are drawn for you; f.note(sentence) adds to the <desc> screen
    readers get; f.tables() is {'<name>-table-<n>': markdown} for every chart.
f.node(x, y, w, h, title, detail=None, role=, detail_mono=, align=, wrap_detail=)
f.group(x, y, w, h, label)            -> Box; .inner() is the area for its nodes
f.edge(points, label=, dashed=, color=, arrow='end'|'start'|'both'|None,
       route='straight'|'elbow'|'hv'|'vh', label_at=)
f.connect(a, b, label=, sides=None (facing sides) or ('bottom', 'top'), t=(0.5, 0.5))
    points are (x, y) or a Box's anchors: box.top / .bottom / .left / .right,
    box.port(side, t), box.ports(side, n). Arrowheads take the edge colour.
    A label sits on the longest segment, or beside it when that segment is too
    short to show the line on both sides of the pill.
f.text(x, y, s, size=, weight=, ink='primary'|'secondary'|'muted'|'group',
       family='sans'|'mono', anchor=, v='baseline'|'middle', upper=)
f.textblock(x, y, s, width)  f.pill(x, y, s)  f.badge(x, y, s, role=)
f.stat(x, y, value, label, w=, h=, unit=, role=)  f.divider(x1, y, x2)
f.legend(items, x=, y=, kind='bar'|'dot'|'line'|'node')
f.hbar(categories, series, unit=, axis_title=, reference=(v, label),
       missing='skip'|'gap', legend=True|'always'|False, domain_max= or
       domain=(lo, hi), category_title=, group_title=)
    negative values (a delta) grow left of a zero line inside the plot.
f.dotplot(categories, series, unit=, value_labels='ends'|'max'|'all'|None,
          zero=True|False, domain=, category_title=, group_title=)
f.lines(x_labels, series, unit=, y_title=, x_title=, step=, zero=, domain=,
        notes=[(i, text)], markers='auto'|True|False, end_labels=True)
    categories: labels or (group, label) pairs; series: {stack key: [value or
    None]}. Charts stack below the content unless given x/y/w; each returns a
    Chart whose .markdown() is the table twin STYLE.md requires. Value labels
    print every value exactly (value_format= chooses a rounding instead).
f.next_y(gap) f.columns(n) / columns(n) / rows(n, h): layout helpers.
text_width(), advance(), fits(), require_fit(), wrap(): the label estimator.
tick_label(), value_formatter(), md_table(), resolve_colour(): the formatting
and colour rules, for a figure module that draws its own table or mark.
"""

from __future__ import annotations

import math
import os
import re
import unicodedata
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(HERE, 'assets', 'voodoo-badge.svg')


class LayoutError(Exception):
    """A figure that would draw something wrong: overflow, collision, margins."""


# --------------------------------------------------------------------------
# Tokens - copied from STYLE.md
# --------------------------------------------------------------------------

WIDTH = 1000
MARGIN = 32
TITLE_BASELINE = 50
SUBTITLE_BASELINE = 76
RULE = (32, 88, 44, 3)           # x, y, w, h of the brand-red header rule
CONTENT_TOP = 108
FOOTER_INSET = 16                # the source line's baseline sits this far above the bottom
FOOTER_RESERVE = 56              # content bottom to card bottom with a one-line source
FOOTER_LINE = 15                 # ... and this much more for a second source line
BOTTOM_PAD = 32                  # content bottom to card bottom with no source line
LOGO_HEIGHT = 34
LOGO_CENTER_Y = 54               # centre of the title block (title cap top to subtitle baseline)
LOGO_GAP = 24                    # clear space between header text and the logo
GRID = 4                         # node, group and chip geometry snaps to this
SPARE = 0.12                     # a label must fit its box with 12 % to spare
GAP = 24                         # default vertical gap between stacked content blocks
CHART_GAP = 32                   # ... and before a chart stacked below other content
DOT_LANE = 12                    # dotplot: vertical pitch between dodged markers
BAR = (18, 22)                   # bar thickness range (STYLE.md "Charts")
LINE_MARKERS_MAX = 20            # lines(): past this many x positions, mark the ends only
BRAND_RED_DE = 20                # a colour within this CIE76 distance of brand red reads as it

SANS = ("'Helvetica Neue', Helvetica, Arial, 'Liberation Sans', Arimo, 'Nimbus Sans', "
        "sans-serif")
MONO = "'SF Mono', Menlo, Consolas, 'Liberation Mono', Cousine, monospace"

INK = {
    'primary': '#eef1f4',
    'secondary': '#a9b3be',
    'muted': '#7a8592',
    'group': '#8c97a4',
}
BRAND_RED = '#e3262e'

CARD = {'top': '#12161b', 'bottom': '#0c0f13', 'stroke': '#262c35', 'rx': 18}
NODE = {'panel': '#161b21', 'mix': 0.16, 'stroke_opacity': 0.75, 'stroke_width': 1.5,
        'rx': 10, 'accent': 5, 'pad': 20, 'pad_right': 16}
GROUP = {'fill': '#ffffff', 'fill_opacity': 0.025, 'stroke': '#3a434f',
         'stroke_width': 1.25, 'dash': '6 4', 'rx': 14}
EDGE = {'color': '#8a95a2', 'width': 1.75, 'dash': '5 4', 'head_length': 10,
        'head_width': 8, 'radius': 8}
PILL = {'fill': '#0f1216', 'stroke': '#2a313b', 'rx': 8, 'height': 22, 'pad': 9}
CHIP = {'fill': '#151a20', 'stroke': '#262c35', 'rx': 12}
HAIRLINE = '#262c35'
CHART = {'panel': '#151a20', 'grid': '#252c35', 'axis': '#4a535e', 'rx': 12,
         'reference': '#8b96a3'}

# (size, weight) for every row of STYLE.md's type table. No face in the font
# stack has a medium (500) weight, so only 400, 600 and 700 are used: 600 and
# 700 both render with the bold face.
TYPE = {
    'title': (26, 700),
    'subtitle': (15, 400),
    'node_title': (16, 600),
    'node_detail': (13.5, 400),
    'edge_label': (12.5, 400),
    'group_label': (12, 700),
    'footnote': (12, 400),
    'body': (13.5, 400),
    'legend': (13, 400),
    'badge': (12.5, 400),
    'stat_value': (28, 600),
    'stat_unit': (15, 400),
    'stat_label': (13, 400),
    'category': (13.5, 400),
    'tick': (12.5, 400),
    'axis_title': (12.5, 400),
    'value': (12.5, 600),
    'reference': (12, 600),
    'note': (12, 400),
}

# Identity colours - one meaning in every figure (STYLE.md).
IDENTITY = {
    'icd': '#338ced',
    'glide': '#e76624',
    'kernel': '#00a888',
    'vendor': '#d28e05',
    'ai': '#e24d8b',
    'agent': '#0aac23',
    'hardware': '#9887ef',
    'neutral': '#8b96a3',
}
IDENTITY_LABEL = {
    'icd': 'OpenGL ICD',
    'glide': 'Glide',
    'kernel': 'Kernel driver',
    'vendor': 'Vendor / vintage',
    'ai': 'AI and chat',
    'agent': 'Agent and fleet',
    'hardware': 'Hardware',
    'neutral': 'Games, Windows, files',
}
ROLE_ALIASES = {
    'opengl': 'icd', 'vintage': 'vendor', 'chat': 'ai', 'fleet': 'agent',
    'game': 'neutral', 'windows': 'neutral', 'file': 'neutral', 'board': 'hardware',
}

# Stack colours, fixed order - the colour follows the driver stack in every
# chart, never its rank (STYLE.md "Charts"). Validated (dataviz
# validate_palette.js --mode dark --surface #151a20, adjacent pairs).
STACKS = (
    ('all-ours', '#338ced', 'All ours'),
    ('amigamerlin', '#e76624', 'AmigaMerlin'),
    ('hybrid', '#00a888', 'Hybrid'),
    ('vintage', '#d28e05', 'Vintage H5'),
    ('published', '#e24d8b', 'Published'),
)
STACK_ORDER = tuple(s[0] for s in STACKS)
STACK_COLOR = {s[0]: s[1] for s in STACKS}
STACK_LABEL = {s[0]: s[2] for s in STACKS}
# A second, colour-free channel for the marks where any two stacks can sit side
# by side (dots, line markers): the palette passes the all-pairs check only for
# its first three slots, so every stack also owns a marker shape.
STACK_SHAPE = {
    'all-ours': 'circle',
    'amigamerlin': 'square',
    'hybrid': 'diamond',
    'vintage': 'triangle',
    'published': 'hexagon',
}

_DATA_COLOURS = {c.lower() for c in list(IDENTITY.values()) + list(STACK_COLOR.values())}
_DATA_COLOURS.add(BRAND_RED)


# --------------------------------------------------------------------------
# Small helpers: numbers, escaping, colour
# --------------------------------------------------------------------------

def num(v):
    """Format a number for SVG: at most two decimals, no trailing zeros."""
    if isinstance(v, bool):
        raise TypeError('a bool is not a coordinate')
    if isinstance(v, int):
        return str(v)
    r = round(float(v), 2)
    if r == 0:
        return '0'
    s = ('%.2f' % r).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


_XML_ILLEGAL = re.compile('[\x00-\x08\x0b\x0c\x0e-\x1f￾￿\ud800-\udfff]')


def xml_problem(s):
    """Why `s` cannot appear in an XML document, or None when it can.

    XML 1.0 has no way to write a C0 control other than tab, newline and
    carriage return (a bell, a form feed), nor U+FFFE/U+FFFF or a lone
    surrogate: an SVG holding one does not parse at all.
    """
    m = _XML_ILLEGAL.search(str(s))
    if m:
        return 'contains U+%04X, which an XML document cannot carry' % ord(m.group(0))
    return None


def esc(s):
    """Escape text for an XML attribute or text node (LayoutError if XML cannot hold it)."""
    s = str(s)
    bad = xml_problem(s)
    if bad:
        raise LayoutError('text %r %s' % (s[:40], bad))
    return (s.replace('&', '&amp;').replace('<', '&lt;')
            .replace('>', '&gt;').replace('"', '&quot;'))


def _minus(s):
    """Text with a typographic minus (U+2212) for each hyphen-minus that signs a number."""
    return re.sub(r'(?<![\w.,])-(?=\.?\d)', '−', str(s))


def _tag(name, attrs, body=None):
    parts = [name]
    for k, v in attrs.items():
        if v is None or v is False:
            continue
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            v = num(v)
        parts.append('%s="%s"' % (k, esc(v)))
    head = ' '.join(parts)
    if body is None:
        return '<%s/>' % head
    return '<%s>%s</%s>' % (head, body, name)


def _rgb(hexcolour):
    h = hexcolour.lstrip('#')
    if len(h) == 3:
        h = ''.join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(colour, base, amount):
    """`amount` of `colour` mixed into `base` (0 = base, 1 = colour)."""
    return '#%02x%02x%02x' % tuple(
        int(round(b + (c - b) * amount)) for c, b in zip(_rgb(colour), _rgb(base)))


def role_colour(role):
    """The identity colour of a node role (STYLE.md 'Identity colours')."""
    key = ROLE_ALIASES.get(role, role)
    if key not in IDENTITY:
        raise ValueError('unknown role %r - use one of %s' % (role, ', '.join(IDENTITY)))
    return IDENTITY[key]


def series_colour(key):
    """The colour of a stack key or, failing that, of an identity role."""
    if key in STACK_COLOR:
        return STACK_COLOR[key]
    return role_colour(key)


def _lab(hexcolour):
    """CIELAB (D65) coordinates of an sRGB '#rrggbb' colour."""
    def lin(c):
        c /= 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(c) for c in _rgb(hexcolour))
    xyz = ((0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047,
           0.2126 * r + 0.7152 * g + 0.0722 * b,
           (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883)

    def f(t):
        return t ** (1 / 3) if t > 216 / 24389 else (24389 / 27 * t + 16) / 116
    fx, fy, fz = (f(t) for t in xyz)
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def near_brand_red(hexcolour):
    """True for brand red and anything close enough to read as it (CIE76 dE < 20).

    The identity colour nearest to it, Glide orange, sits at dE 28.
    """
    return math.dist(_lab(hexcolour), _lab(BRAND_RED)) < BRAND_RED_DE


def resolve_colour(c, what='colour'):
    """A caller's colour: an identity role, a stack key or a '#rrggbb' hex.

    Every colour a figure module supplies comes through here, and brand red -
    or anything that reads as it - is refused: it belongs to the logo and the
    header rule only (STYLE.md "Brand").
    """
    if not isinstance(c, str):
        raise ValueError('%s must be a role, a stack key or a #rrggbb hex, not %r' % (what, c))
    if c.startswith('#'):
        if not re.fullmatch(r'#[0-9a-fA-F]{6}', c):
            raise ValueError('%s %r is not a #rrggbb hex' % (what, c))
        if near_brand_red(c):
            raise LayoutError('%s %s reads as brand red, which belongs to the logo and the '
                              'header rule only' % (what, c))
        return c.lower()
    return series_colour(c)


def _ink(ink):
    colour = INK.get(ink, ink)
    if not isinstance(colour, str) or not re.fullmatch(r'#[0-9a-fA-F]{6}', colour):
        raise ValueError('ink must be one of %s or a #rrggbb hex, not %r' % (', '.join(INK), ink))
    if colour.lower() in _DATA_COLOURS or near_brand_red(colour):
        raise LayoutError('text never wears a data or brand colour (%s); use an ink '
                          'and put a coloured mark beside the text' % colour)
    return colour


def snap(v, grid=GRID):
    """Round to the nearest multiple of `grid`."""
    return int(round(v / grid)) * grid


def _ceil_to(v, step):
    return int(math.ceil(v / step - 1e-9)) * step


# --------------------------------------------------------------------------
# Text metrics
# --------------------------------------------------------------------------
# STYLE.md: sans 0.56 em per character, bold 0.60, mono 0.62, wide glyphs
# heavier. Measured against Liberation Sans / Nimbus Sans (Arial and
# Helvetica metrics; Helvetica Neue is within a few per cent): lowercase
# averages 0.49 em (bold 0.54), digits 0.556 in every weight, CAPITALS 0.68 -
# so capitals are counted heavier too, digits at the regular rate even in bold,
# and the narrowest glyphs lighter. Every factor below
# keeps the estimate at or above the real advance of the glyphs it covers.

_WIDE = {'W': 1.75, '@': 1.85, 'M': 1.55, 'm': 1.6, 'w': 1.4, '%': 1.6, '&': 1.3,
         '\u2014': 1.8, '\u2026': 1.8, '\u2192': 1.8, '\u2190': 1.8, '\u00d7': 1.05}
_NARROW = frozenset("iljIft.,:;!'|()[]/ -`\u00b7")
_CAPS_XL = frozenset('GOQ')
_CAPS_L = frozenset('CDHNRU')

# Advance widths (1/1000 em) of Liberation Sans Regular and Bold - metric-
# compatible with Arial, which matches Helvetica - measured with PIL from the
# fonts on the dev host. Used to PLACE things (advance()) and as a floor under
# the estimate for non-ASCII characters; fit checks use text_width().
_ADV_CHARS = (''.join(map(chr, range(32, 127))) + ''.join(map(chr, range(160, 256))) +
              '\u2013\u2014\u2018\u2019\u201c\u201d\u2022\u2026\u2190\u2192\u2212'
              '\u2264\u2265\u2248\u03bc\u2009\u2032\u2033')
_ADV_REG_W = (
    '278,278,355,556,556,889,667,191,333,333,389,584,278,333,278,278,556,556,556,556,556,556,'
    '556,556,556,556,278,278,584,584,584,556,1015,667,667,722,722,667,611,778,722,278,500,667,'
    '556,833,722,778,667,778,722,667,611,722,667,944,667,667,611,278,278,278,469,556,333,556,'
    '556,500,556,556,278,556,556,222,222,500,222,833,556,556,556,556,333,500,278,556,500,722,'
    '500,500,500,334,260,334,584,278,333,556,556,556,556,260,556,333,737,370,556,584,0,737,552,'
    '400,549,333,333,333,576,537,333,333,333,365,556,834,834,834,611,667,667,667,667,667,667,'
    '1000,722,667,667,667,667,278,278,278,278,722,722,778,778,778,778,778,584,778,722,722,722,'
    '722,667,667,611,556,556,556,556,556,556,889,500,556,556,556,556,278,278,278,278,556,556,'
    '556,556,556,556,556,549,611,556,556,556,556,500,556,500,556,1000,222,222,333,333,350,1000,'
    '1000,1000,584,549,549,549,576,200,188,354')
_ADV_BOLD_W = (
    '278,333,474,556,556,889,722,238,333,333,389,584,278,333,278,278,556,556,556,556,556,556,'
    '556,556,556,556,333,333,584,584,584,611,975,722,722,722,722,667,611,778,722,278,556,722,'
    '611,833,722,778,667,778,722,667,611,722,667,944,667,667,611,333,278,333,584,556,333,556,'
    '611,556,611,556,333,611,611,278,278,556,278,889,611,611,611,611,389,556,333,611,556,778,'
    '556,556,500,389,280,389,584,278,333,556,556,556,556,280,556,333,737,370,556,584,0,737,552,'
    '400,549,333,333,333,576,556,333,333,333,365,556,834,834,834,611,722,722,722,722,722,722,'
    '1000,722,667,667,667,667,278,278,278,278,722,722,778,778,778,778,778,584,778,722,722,722,'
    '722,667,667,611,556,556,556,556,556,556,889,556,556,556,556,556,278,278,278,278,611,611,'
    '611,611,611,611,611,549,611,611,611,611,611,556,611,556,556,1000,278,278,500,500,350,1000,'
    '1000,1000,584,549,549,549,612,200,240,479')
_ADV_REG = dict(zip(_ADV_CHARS, (int(w) for w in _ADV_REG_W.split(','))))
_ADV_BOLD = dict(zip(_ADV_CHARS, (int(w) for w in _ADV_BOLD_W.split(','))))
assert len(_ADV_REG) == len(_ADV_BOLD) == len(_ADV_CHARS) == 209
HELVETICA_NEUE_SLACK = 1.04      # Helvetica Neue runs a few per cent wider than Arial


def _est_em(ch, weight):
    """The estimate for one character, in em (see text_width)."""
    base = 0.60 if weight >= 600 else 0.56
    probe = ch
    if ord(ch) > 0x7e and ch not in _WIDE:
        # an accented letter is as wide as its base letter (an E-acute like an E)
        decomposed = unicodedata.normalize('NFD', ch)[0]
        if decomposed.isascii() and decomposed.isalpha():
            probe = decomposed
    if probe in _WIDE:
        f = _WIDE[probe]
    elif probe in _NARROW:
        f = 0.6
    elif 'A' <= probe <= 'Z':
        f = 1.4 if probe in _CAPS_XL else 1.3 if probe in _CAPS_L else 1.2
    elif '0' <= probe <= '9':
        f = 0.56 / base                 # tabular 0.556 em in every weight
    elif ord(probe) >= 0x2000:
        f = 1.8
    elif probe.isupper():
        f = 1.3
    else:
        f = 1.0
    em = base * f
    if ord(ch) > 0x7e:                  # never below the measured glyph (an AE, a sharp s)
        measured = (_ADV_BOLD if weight >= 600 else _ADV_REG).get(ch)
        if measured is not None:
            em = max(em, measured / 1000.0 * HELVETICA_NEUE_SLACK)
    return em


def text_width(text, size, weight=400, family='sans', letter_spacing=0.0):
    """Estimated advance width of `text` in user units (deliberately generous).

    This is what every FIT check uses: it stays at or above the real advance
    in Helvetica Neue, Helvetica, Arial, Liberation Sans, Arimo and Nimbus
    Sans. To place things by their real width use advance().
    """
    text = str(text)
    if family == 'mono':
        em = 0.62 * len(text)
    else:
        em = sum(_est_em(ch, weight) for ch in text)
    return em * size + letter_spacing * len(text)


def advance(text, size, weight=400, family='sans', letter_spacing=0.0):
    """The real advance of `text` in Arial / Helvetica metrics, in user units.

    For PLACING things where an even gap matters - the space after a legend
    key, a badge's padding. A box that must HOLD the text is sized with
    text_width(), which covers the wider fonts a reader may have instead.
    """
    text = str(text)
    if family == 'mono':
        return (0.6 * size + letter_spacing) * len(text)
    table = _ADV_BOLD if weight >= 600 else _ADV_REG
    em = 0.0
    for ch in text:
        w = table.get(ch)
        em += w / 1000.0 if w is not None else _est_em(ch, weight)
    return em * size + letter_spacing * len(text)


def fits(text, width, size, weight=400, family='sans', letter_spacing=0.0):
    """True when `text` fits `width` with the kit's 12 % to spare."""
    return text_width(text, size, weight, family, letter_spacing) * (1 + SPARE) <= width + 1e-6


def require_fit(figure, what, text, width, size, weight=400, family='sans', letter_spacing=0.0):
    """Raise LayoutError naming the figure and the label when it does not fit."""
    if not fits(text, width, size, weight, family, letter_spacing):
        need = text_width(text, size, weight, family, letter_spacing) * (1 + SPARE)
        raise LayoutError('figure %r: %s %r needs %d units (12 %% spare included) '
                          'but its box leaves %d' % (figure, what, str(text), math.ceil(need), width))


def wrap(text, width, size=13.5, weight=400, family='sans', letter_spacing=0.0):
    """Break `text` into lines that each fit `width` (with the 12 % spare).

    Explicit newlines are kept. A single word wider than the box is split at
    '/', '\\', '_', '.' or '-' if that helps, otherwise LayoutError.
    """
    lines = []
    for para in str(text).split('\n'):
        words = para.split()
        if not words:
            lines.append('')
            continue
        cur = ''
        for word in words:
            for piece in _split_long(word, width, size, weight, family, letter_spacing):
                trial = piece if not cur else cur + ' ' + piece
                if piece.startswith('\0'):
                    piece = piece[1:]
                    trial = cur + piece if cur else piece
                if fits(trial, width, size, weight, family, letter_spacing):
                    cur = trial
                else:
                    if cur:
                        lines.append(cur)
                    if not fits(piece, width, size, weight, family, letter_spacing):
                        raise LayoutError('cannot wrap %r: %r alone is wider than %d'
                                          % (text, piece, width))
                    cur = piece
        lines.append(cur)
    return lines


def _split_long(word, width, size, weight, family, letter_spacing):
    """Yield `word`, or its pieces when it cannot fit a line on its own.

    Continuation pieces carry a leading NUL so wrap() joins them without a space.
    """
    if fits(word, width, size, weight, family, letter_spacing):
        yield word
        return
    pieces = re.findall(r'[^/\\_.\-]+[/\\_.\-]*|[/\\_.\-]+', word)
    for i, p in enumerate(pieces):
        yield p if i == 0 else '\0' + p


# --------------------------------------------------------------------------
# Geometry
# --------------------------------------------------------------------------

_SIDES = {'top': (0, -1), 'bottom': (0, 1), 'left': (-1, 0), 'right': (1, 0)}


class Anchor(tuple):
    """A point (x, y) that also knows which side of which box it leaves from."""

    def __new__(cls, x, y, side=None, owner=None):
        a = super().__new__(cls, (float(x), float(y)))
        a.side = side
        a.owner = owner
        return a

    @property
    def x(self):
        return self[0]

    @property
    def y(self):
        return self[1]


class Box:
    """An axis-aligned box with anchor helpers."""

    def __init__(self, x, y, w, h, label=''):
        self.x, self.y, self.w, self.h = x, y, w, h
        self.label = label

    x2 = property(lambda s: s.x + s.w)
    y2 = property(lambda s: s.y + s.h)
    cx = property(lambda s: s.x + s.w / 2)
    cy = property(lambda s: s.y + s.h / 2)
    bottom_y = property(lambda s: s.y + s.h)
    top = property(lambda s: s.port('top'))
    bottom = property(lambda s: s.port('bottom'))
    left = property(lambda s: s.port('left'))
    right = property(lambda s: s.port('right'))

    def port(self, side, t=0.5):
        """A point on `side` ('top', 'bottom', 'left', 'right') at fraction t."""
        if side == 'top':
            return Anchor(self.x + self.w * t, self.y, 'top', self)
        if side == 'bottom':
            return Anchor(self.x + self.w * t, self.y + self.h, 'bottom', self)
        if side == 'left':
            return Anchor(self.x, self.y + self.h * t, 'left', self)
        if side == 'right':
            return Anchor(self.x + self.w, self.y + self.h * t, 'right', self)
        raise ValueError('side must be top, bottom, left or right')

    def ports(self, side, n):
        """n anchors spread evenly along one side."""
        return [self.port(side, (i + 1) / (n + 1)) for i in range(n)]

    def __repr__(self):
        return '%s(%r, %s, %s, %s, %s)' % (type(self).__name__, self.label, num(self.x),
                                           num(self.y), num(self.w), num(self.h))


class Node(Box):
    """A component box (see Figure.node)."""


class Group(Box):
    """A dashed container (see Figure.group)."""

    def inner(self, pad=16, top=40):
        """The content box inside the group, below its label: (x, y, w, h)."""
        return (self.x + pad, self.y + top, self.w - 2 * pad, self.h - top - pad)


class Edge:
    """A drawn connector: its routed points and its label box (if any)."""

    def __init__(self, points, label, label_box):
        self.points = points
        self.label = label
        self.label_box = label_box


class _Rec:
    """A registered box for the layout checks.

    Every box is checked against the margins, the header and the footer;
    only those with collide=True also take part in the overlap checks.
    """

    __slots__ = ('kind', 'label', 'x0', 'y0', 'x1', 'y1', 'owner', 'collide')

    def __init__(self, kind, label, x0, y0, x1, y1, owner=None, collide=True):
        self.kind, self.label = kind, label
        self.x0, self.y0, self.x1, self.y1 = x0, y0, x1, y1
        self.owner = owner
        self.collide = collide


def _overlap(a, b, tol=0.5):
    return (min(a.x1, b.x1) - max(a.x0, b.x0) > tol and
            min(a.y1, b.y1) - max(a.y0, b.y0) > tol)


def _inside(a, b, tol=0.5):
    """a entirely inside b."""
    return (a.x0 >= b.x0 - tol and a.x1 <= b.x1 + tol and
            a.y0 >= b.y0 - tol and a.y1 <= b.y1 + tol)


def _seg_hits_rect(p, q, r, shrink=1.5):
    """Liang-Barsky: does segment p-q enter rectangle r (shrunk by `shrink`)?"""
    x0, y0, x1, y1 = r.x0 + shrink, r.y0 + shrink, r.x1 - shrink, r.y1 - shrink
    if x1 <= x0 or y1 <= y0:
        return False
    dx, dy = q[0] - p[0], q[1] - p[1]
    t0, t1 = 0.0, 1.0
    for pp, qq in ((-dx, p[0] - x0), (dx, x1 - p[0]), (-dy, p[1] - y0), (dy, y1 - p[1])):
        if abs(pp) < 1e-12:
            if qq < 0:
                return False
            continue
        t = qq / pp
        if pp < 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
        if t0 > t1:
            return False
    return t1 - t0 > 1e-6


def _text_rec(kind, label, x, baseline, width, size, anchor='start', owner=None):
    if anchor == 'middle':
        x0 = x - width / 2
    elif anchor == 'end':
        x0 = x - width
    else:
        x0 = x
    return _Rec(kind, label, x0, baseline - 0.76 * size, x0 + width, baseline + 0.24 * size, owner)


def columns(n, gap=24, x=MARGIN, w=WIDTH - 2 * MARGIN):
    """Split [x, x+w] into n equal columns: [(x, w), ...] on the 4-unit grid.

    The last column absorbs the rounding so the row ends exactly at x + w.
    """
    each = (w - gap * (n - 1)) / n
    cols = []
    cx = x
    for i in range(n):
        cw = snap(each) if i < n - 1 else (x + w) - cx
        cols.append((cx, cw))
        cx += cw + gap
    return cols


def rows(n, h, gap=24, y=CONTENT_TOP):
    """n rows of height h: [y0, y1, ...] top edges, gap apart."""
    return [y + i * (h + gap) for i in range(n)]


# --------------------------------------------------------------------------
# Marker shapes (dots, line markers, legend keys)
# --------------------------------------------------------------------------

def _shape(shape, cx, cy, size, fill, grow=0.0):
    """One marker of nominal `size` centred on (cx, cy), offset outward by `grow`."""
    r = size / 2.0
    if shape == 'circle':
        return _tag('circle', {'cx': cx, 'cy': cy, 'r': r + grow, 'fill': fill})
    if shape == 'square':
        s = size * 0.886 + 2 * grow                      # same area as the circle
        return _tag('rect', {'x': cx - s / 2, 'y': cy - s / 2, 'width': s, 'height': s,
                             'rx': 1.5 + grow, 'fill': fill})
    if shape == 'diamond':
        hd = size * 0.886 / math.sqrt(2) + grow * math.sqrt(2)
        pts = [(cx, cy - hd), (cx + hd, cy), (cx, cy + hd), (cx - hd, cy)]
    elif shape == 'triangle':
        a = r * math.sqrt(4 * math.pi / math.sqrt(3))    # same area as the circle
        rho = a / (2 * math.sqrt(3)) + grow               # inradius, centred on the centroid
        a = rho * 2 * math.sqrt(3)
        pts = [(cx, cy - 2 * rho), (cx + a / 2, cy + rho), (cx - a / 2, cy + rho)]
    elif shape == 'hexagon':
        big = r * math.sqrt(2 * math.pi / (3 * math.sqrt(3))) + grow / (math.sqrt(3) / 2)
        pts = [(cx + big * math.sin(math.radians(60 * k)),
                cy - big * math.cos(math.radians(60 * k))) for k in range(6)]
    else:
        raise ValueError('unknown marker shape %r' % shape)
    d = 'M' + 'L'.join('%s,%s' % (num(px), num(py)) for px, py in pts) + 'Z'
    return _tag('path', {'d': d, 'fill': fill})


def _dodge(xs, min_sep, pitch):
    """Vertical offsets that stop markers at x positions `xs` covering each other.

    `xs` is in stack-slot order (all-ours first). Points closer than
    `min_sep` chain into a cluster. Inside a cluster the points take lanes
    in SLOT order, each the first lane holding nothing within `min_sep` of
    it, and the cluster's lanes are centred on the row - so whenever stacks
    collide they stack top to bottom in slot order, the same in every row.
    A point with no close neighbour stays on the row line (offset 0).
    """
    offs = [0.0] * len(xs)
    clusters, cur = [], []
    for i in sorted(range(len(xs)), key=lambda i: (xs[i], i)):
        if cur and xs[i] - xs[cur[-1]] >= min_sep:
            clusters.append(cur)
            cur = []
        cur.append(i)
    if cur:
        clusters.append(cur)
    for cluster in clusters:
        lanes, lane_of = [], {}
        for i in sorted(cluster):                      # slot order
            for li, members in enumerate(lanes):
                if all(abs(xs[i] - xs[j]) >= min_sep for j in members):
                    members.append(i)
                    lane_of[i] = li
                    break
            else:
                lanes.append([i])
                lane_of[i] = len(lanes) - 1
        k = len(lanes)
        for i, li in lane_of.items():
            offs[i] = (li - (k - 1) / 2) * pitch
    return offs


def _marker(shape, cx, cy, size, fill, ring):
    """A marker with a 2-unit ring in the surface colour beneath it."""
    out = []
    if ring:
        out.append(_shape(shape, cx, cy, size, ring, grow=2))
    out.append(_shape(shape, cx, cy, size, fill))
    return ''.join(out)


# --------------------------------------------------------------------------
# The logo
# --------------------------------------------------------------------------

_SVG_NS = 'http://www.w3.org/2000/svg'
_XLINK_NS = 'http://www.w3.org/1999/xlink'
# The logo is inlined into every figure, so it is held to an ALLOWLIST: static
# shapes, gradients and clip paths, nothing that runs, animates, fetches or
# depends on a font. Anything else - <script>, <set>, <animate>, <image>,
# <text>, <filter>, <pattern>, a nested <svg>, an on* handler - is refused.
_LOGO_TAGS = frozenset({'g', 'defs', 'path', 'rect', 'circle', 'ellipse', 'line', 'polyline',
                        'polygon', 'linearGradient', 'radialGradient', 'stop', 'clipPath',
                        'use'})
_LOGO_TEXT_TAGS = frozenset({'text', 'tspan', 'textPath'})
_DROP_TAGS = frozenset({'title', 'desc', 'metadata', 'style'})   # dropped with their content
_LOGO_PAINT = frozenset({
    'fill', 'fill-opacity', 'fill-rule', 'stroke', 'stroke-width', 'stroke-opacity',
    'stroke-linecap', 'stroke-linejoin', 'stroke-miterlimit', 'stroke-dasharray',
    'stroke-dashoffset', 'opacity', 'clip-path', 'clip-rule', 'stop-color', 'stop-opacity',
    'color', 'display', 'visibility', 'paint-order', 'shape-rendering', 'vector-effect'})
_LOGO_ATTRS = _LOGO_PAINT | frozenset({
    'id', 'class', 'style', 'href', 'd', 'x', 'y', 'width', 'height', 'cx', 'cy', 'r', 'rx',
    'ry', 'x1', 'y1', 'x2', 'y2', 'fx', 'fy', 'fr', 'points', 'transform', 'offset',
    'gradientUnits', 'gradientTransform', 'spreadMethod', 'clipPathUnits'})
# editor and accessibility attributes that carry nothing visible: dropped
_LOGO_IGNORED = re.compile(r'(?:aria-[\w-]+|role|data-[\w-]+|version|focusable|tabindex)$')
_NUM_RE = re.compile(r'-?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?')
_ROUND_ATTRS = {'x', 'y', 'width', 'height', 'cx', 'cy', 'r', 'rx', 'ry', 'x1', 'y1',
                'x2', 'y2', 'points', 'stroke-width', 'transform', 'd'}
_LOGO_CACHE = {}


def _local(name):
    return name.rsplit('}', 1)[-1] if '}' in name else name


def _round_numbers(value):
    return _NUM_RE.sub(lambda m: num(float(m.group(0))), value)


_PATH_ARGS = {'M': 2, 'L': 2, 'H': 1, 'V': 1, 'C': 6, 'S': 4, 'Q': 4, 'T': 2, 'A': 7, 'Z': 0}
_PATH_NUM = re.compile(r'[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?')


def _round_path(d):
    """Path data with every number at two decimals.

    A real parser, because arc flags may be written without separators
    ("a5 5 0 011 1" is flags 0 and 1, then x=1): a plain number regex would
    read "011" as one number and corrupt the arc.
    """
    out, i, n = [], 0, len(d)
    cmd, argi = None, 0
    while i < n:
        c = d[i]
        if c in ' \t\r\n,':
            i += 1
            continue
        if c.isalpha():
            if c.upper() not in _PATH_ARGS:
                raise LayoutError('logo path has an unknown command %r' % c)
            cmd, argi = c, 0
            out.append(c)
            i += 1
            continue
        if cmd is None or _PATH_ARGS[cmd.upper()] == 0:
            raise LayoutError('logo path data has a number where a command belongs: %r'
                              % d[max(0, i - 10):i + 10])
        if cmd.upper() == 'A' and argi % 7 in (3, 4):
            if c not in '01':
                raise LayoutError('logo path has a bad arc flag %r' % c)
            out.append(c)
            i += 1
            argi += 1
            continue
        m = _PATH_NUM.match(d, i)
        if not m:
            raise LayoutError('logo path data unreadable at %r' % d[i:i + 12])
        out.append(num(float(m.group(0))))
        i = m.end()
        argi += 1
    return ' '.join(out)


def _round_transform(value):
    """A transform with two-decimal numbers - refused when that would distort it.

    Translations lose at most 0.005 units; a scale or rotation coefficient
    that two decimals cannot hold within 0.5 % (a potrace 0.0123 scale)
    would visibly change the logo, so that asks for the transform to be
    flattened in the asset instead.
    """
    def sub(m):
        v = float(m.group(0))
        r = round(v, 2)
        if 0 < abs(v) < 1 and abs(r - v) > 0.005 * abs(v):
            raise LayoutError('logo transform %r cannot keep two decimals without distortion; '
                              'flatten the transform in the asset' % value)
        return num(v)
    return _NUM_RE.sub(sub, value)


class _Logo:
    """The vector logo: viewBox and sanitised inner elements, ids re-prefixed per figure."""

    def __init__(self, path):
        if not os.path.exists(path):
            raise LayoutError('logo %s is missing - every header places it' % path)
        root = ET.parse(path).getroot()
        if _local(root.tag) != 'svg':
            raise LayoutError('logo %s is not an <svg>' % path)
        vb = root.get('viewBox')
        if vb is None:
            w, h = root.get('width'), root.get('height')
            if not (w and h):
                raise LayoutError('logo %s has neither a viewBox nor width/height' % path)
            vb = '0 0 %s %s' % (re.sub(r'[a-z]+$', '', w), re.sub(r'[a-z]+$', '', h))
        self.vb = [float(t) for t in re.split(r'[\s,]+', vb.strip())]
        if len(self.vb) != 4 or self.vb[2] <= 0 or self.vb[3] <= 0:
            raise LayoutError('logo %s has an unusable viewBox %r' % (path, vb))
        self.path = path
        self.classes = {}
        self.ids = set()
        self._walk(root, is_root=True)
        self.children = [c for c in root if isinstance(c.tag, str) and self._kept(c)]
        # paint set on the root <svg> (fill="#fff", a class) is inherited by
        # every shape: keep it on a <g> around them, or the logo turns black
        self.root_paint = {}
        for k, v in root.attrib.items():
            name = _local(k)
            if k.startswith('{'):
                continue
            if name.lower().startswith('on'):
                raise LayoutError('logo %s: the root <svg %s=...> is an event handler'
                                  % (path, name))
            if name in _LOGO_PAINT:
                self.root_paint[name] = v
            elif name in ('style', 'class'):
                self.root_paint[name] = v

    @staticmethod
    def _kept(el):
        """Drawn (as opposed to dropped): an SVG element that is not metadata."""
        ns = el.tag[1:].split('}')[0] if el.tag.startswith('{') else _SVG_NS
        return ns == _SVG_NS and _local(el.tag) not in _DROP_TAGS

    def _walk(self, el, is_root=False):
        """Check every element against the allowlist; collect <style> classes and ids."""
        for child in el:
            if not isinstance(child.tag, str):          # a comment or processing instruction
                continue
            ns = child.tag[1:].split('}')[0] if child.tag.startswith('{') else _SVG_NS
            tag = _local(child.tag)
            if ns != _SVG_NS:
                continue                    # sodipodi:namedview, inkscape:..., rdf: dropped whole
            if tag == 'style':
                self._parse_style(child.text or '')
                continue
            if tag in _DROP_TAGS:
                continue
            if tag in _LOGO_TEXT_TAGS:
                raise LayoutError('logo %s draws <%s>: convert the lettering to outlines (paths) - '
                                  'a README image cannot rely on the reader\'s fonts'
                                  % (self.path, tag))
            if tag not in _LOGO_TAGS:
                raise LayoutError('logo %s contains <%s>, which is not on the logo allowlist (%s)'
                                  % (self.path, tag, ', '.join(sorted(_LOGO_TAGS))))
            if child.get('id'):
                self.ids.add(child.get('id'))
            self._walk(child)

    def _check_css(self, decls, where):
        """'prop: value; ...' with every property a paint property and nothing loaded."""
        out = []
        for part in decls.split(';'):
            if not part.strip():
                continue
            if ':' not in part:
                raise LayoutError('logo %s: unreadable CSS %r in %s' % (self.path, part.strip(), where))
            prop, value = (s.strip() for s in part.split(':', 1))
            if prop.lower() not in _LOGO_PAINT:
                raise LayoutError('logo %s: CSS property %r in %s is not on the logo allowlist'
                                  % (self.path, prop, where))
            low = value.lower()
            if (re.search(r'url\(\s*["\']?(?!#)', low) or '@import' in low or
                    'expression(' in low or 'javascript:' in low):
                raise LayoutError('logo %s: %s: %s in %s loads something external'
                                  % (self.path, prop, value, where))
            out.append('%s:%s' % (prop.lower(), ' '.join(value.split())))
        return ';'.join(out)

    def _parse_style(self, css):
        css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
        for sel, body in re.findall(r'([^{}]+)\{([^{}]*)\}', css):
            sels = [s.strip() for s in sel.split(',')]
            if not all(re.fullmatch(r'\.[A-Za-z_][\w-]*', s) for s in sels):
                raise LayoutError('logo %s uses CSS the kit cannot inline: %r'
                                  % (self.path, sel.strip()))
            decl = self._check_css(body, 'the <style> rule %s' % sel.strip())
            for s in sels:
                prev = self.classes.get(s[1:])
                self.classes[s[1:]] = decl if not prev else prev + ';' + decl
        rest = re.sub(r'[^{}]+\{[^{}]*\}', '', css).strip()
        if rest:
            raise LayoutError('logo %s has CSS the kit cannot inline: %r' % (self.path, rest[:40]))

    @property
    def aspect(self):
        return self.vb[2] / self.vb[3]

    def _fix_refs(self, value, prefix):
        def sub_url(m):
            ref = m.group(1)
            if ref not in self.ids:
                raise LayoutError('logo %s refers to url(#%s), which it does not define - it '
                                  'would pick up an element of the figure around it'
                                  % (self.path, ref))
            return 'url(#%s)' % (prefix + ref)
        return re.sub(r'url\(\s*#([^)\s]+)\s*\)', sub_url, value)

    def _serialise(self, el, prefix):
        tag = _local(el.tag)
        attrs = {}
        style_from_class = []
        for k, v in el.attrib.items():
            ns = k[1:].split('}')[0] if k.startswith('{') else None
            name = _local(k)
            if ns == _XLINK_NS and name == 'href':
                name = 'href'
            elif ns is not None:
                continue                                    # inkscape:, sodipodi:, xml:space ...
            if name.lower().startswith('on'):
                raise LayoutError('logo %s: <%s %s=...> is an event handler; a README image '
                                  'may not carry one' % (self.path, tag, name))
            if _LOGO_IGNORED.match(name):
                continue
            if name not in _LOGO_ATTRS:
                raise LayoutError('logo %s: attribute %r on <%s> is not on the logo allowlist'
                                  % (self.path, name, tag))
            if name == 'class':
                style_from_class.extend(self.classes[c] for c in v.split() if c in self.classes)
                continue
            if name == 'id':
                v = prefix + v
            elif name == 'href':
                if not v.startswith('#'):
                    raise LayoutError('logo has an external href %r' % v)
                if v[1:] not in self.ids:
                    raise LayoutError('logo %s: <%s href=%r> names an id the logo does not '
                                      'define' % (self.path, tag, v))
                v = '#' + prefix + v[1:]
            else:
                if name == 'style':
                    v = self._check_css(v, 'the style of a <%s>' % tag)
                v = self._fix_refs(v, prefix)
                low = v.lower()
                if (re.search(r'url\(\s*["\']?(?!#)', low) or '@import' in low or
                        'javascript:' in low):
                    raise LayoutError('logo attribute %s=%r loads something external' % (name, v))
                if name == 'd':
                    v = _round_path(v)
                elif name == 'transform' or name == 'gradientTransform':
                    v = _round_transform(v)
                elif name in _ROUND_ATTRS:
                    v = _round_numbers(v)
            attrs[name] = ' '.join(v.split())
        if style_from_class:
            # CSS from a <style> class is inlined here, AFTER the attribute pass,
            # so its url(#id) references need the same re-prefixing and checks
            merged = self._fix_refs(';'.join(style_from_class), prefix)
            if re.search(r'url\(\s*["\']?(?!#)', merged) or '@import' in merged:
                raise LayoutError('logo CSS %r loads something external' % merged)
            attrs['style'] = merged + (';' + attrs['style'] if attrs.get('style') else '')
        kids = ''.join(self._serialise(c, prefix) for c in el
                       if isinstance(c.tag, str) and self._kept(c))
        if el.text and el.text.strip():
            raise LayoutError('logo %s: <%s> holds text %r; a logo element carries none'
                              % (self.path, tag, el.text.strip()[:20]))
        if not kids:
            return _tag(tag, attrs)
        return _tag(tag, attrs, kids)

    def markup(self, prefix, x_right, y_center, height):
        """(svg markup, (x, y, w, h)) with the logo fitted to `height`.

        A nested <svg> does the scaling through its own viewBox, so no number
        in the figure needs more than two decimals (a scale() factor would).
        """
        w = round(height * self.aspect, 2)
        x, y = x_right - w, y_center - height / 2
        body = ''.join(self._serialise(c, prefix + '-logo-') for c in self.children)
        if self.root_paint:
            wrapper = ET.Element('{%s}g' % _SVG_NS, self.root_paint)
            body = self._serialise(wrapper, prefix + '-logo-')[:-2] + '>' + body + '</g>' \
                if body else ''
        return _tag('svg', {'x': x, 'y': y, 'width': w, 'height': height,
                            'viewBox': ' '.join(num(v) for v in self.vb)}, body), (x, y, w, height)


def load_logo(path=LOGO_PATH):
    """The parsed logo (cached per path and modification time)."""
    key = (path, os.path.getmtime(path) if os.path.exists(path) else None)
    if key not in _LOGO_CACHE:
        _LOGO_CACHE[key] = _Logo(path)
    return _LOGO_CACHE[key]


# --------------------------------------------------------------------------
# Chart helpers
# --------------------------------------------------------------------------

def nice_step(raw):
    """The 1-2-2.5-5 step at or above `raw`."""
    if raw <= 0:
        return 1
    e = math.floor(math.log10(raw))
    f = raw / 10 ** e
    for n in (1, 2, 2.5, 5, 10):
        if f <= n + 1e-9:
            step = n * 10 ** e
            return int(step) if float(step).is_integer() else step
    return 10 ** (e + 1)


def _next_step(step):
    e = math.floor(math.log10(step))
    f = round(step / 10 ** e, 6)
    for n in (1, 2, 2.5, 5, 10):
        if n > f + 1e-9:
            s = n * 10 ** e
            return int(s) if float(s).is_integer() else s
    return 10 ** (e + 1)


def decimals(v, most=6):
    """The fewest decimals (0..most) that write `v` exactly, or None when none do."""
    v = float(v)
    for d in range(most + 1):
        if abs(round(v, d) - v) <= 1e-9 * max(1.0, abs(v)):
            return d
    return None


def ticks(lo, hi, step):
    """Tick values from lo to hi, each an exact whole multiple of step."""
    k0, k1 = int(round(lo / step)), int(round(hi / step))
    return [k * step for k in range(k0, k1 + 1)]


def domain_step(lo, hi):
    """A 1-2-2.5-5 step that divides the fixed axis lo-hi into 2-10 whole steps
    (both ends on a tick), preferring about five; None when there is none."""
    for n in (5, 4, 6, 3, 8, 2, 10, 7, 9):
        s = nice_step((hi - lo) / n)
        if abs(lo / s - round(lo / s)) < 1e-9 and abs(hi / s - round(hi / s)) < 1e-9 and \
                2 <= round((hi - lo) / s) <= 10:
            return s
    return None


def tick_label(v, step, top):
    """One axis number, with the decimals the STEP needs, so neighbours never read alike.

    `top` is the largest magnitude on the axis: from 10,000 the axis counts
    in K, from 1,000,000 in M (trailing zeros trimmed there: 2.5K, 5K).
    The origin is written 0. Negative numbers take a typographic minus.
    """
    big = abs(top)
    if abs(v) < abs(step) * 1e-9:
        return '0'
    if big >= 1e6 and step >= 1e5:
        div, suffix = 1e6, 'M'
    elif big >= 1e4 and step >= 1e3:
        div, suffix = 1e3, 'K'
    else:
        div, suffix = 1, ''
    if suffix:
        d = decimals(step / div) or 0
        s = '{:.{d}f}'.format(v / div, d=d)
        if d:
            s = s.rstrip('0').rstrip('.')
        return _minus(s + suffix)
    d = decimals(step)
    return _minus('{:,.{d}f}'.format(v, d=6 if d is None else d))


def tick_labels(values, step, top):
    """tick_label() for a whole axis; LayoutError if two ticks would read alike."""
    out = [tick_label(v, step, top) for v in values]
    if len(set(out)) != len(out):
        raise LayoutError('axis ticks %s read alike; the step %r is too fine to print'
                          % (out, step))
    return out


def value_formatter(spec, values):
    """A formatter for value labels: a callable, a '{:.1f}'-style string, or auto.

    Auto writes every value EXACTLY, with the same decimals across the chart:
    integers stay whole, otherwise the fewest decimals (up to 4) that show
    every value exactly - 146.8 and 99.0, 0.125 as 0.125. A value that needs
    more than 4 decimals raises LayoutError: choose the rounding yourself
    with value_format, so the chart never prints a rounded number as if exact.
    """
    if callable(spec):
        return spec
    if isinstance(spec, str):
        return lambda v: spec.format(v)
    need = 0
    for v in values:
        d = decimals(v, 4)
        if d is None:
            raise LayoutError('the value %r needs more than 4 decimals to print exactly; pass '
                              'value_format (e.g. "{:.1f}") to choose the rounding' % (v,))
        need = max(need, d)
    return lambda v: '{:,.{d}f}'.format(v, d=need)


def with_unit(text, unit):
    if not unit:
        return text
    return text + unit if unit[0] in '%\u00d7' else text + ' ' + unit


_MD_RULE = {'l': ':---', 'left': ':---', 'r': '---:', 'right': '---:',
            'c': ':---:', 'center': ':---:', 'centre': ':---:'}


def md_table(header, body, align=None):
    """A GitHub markdown table. `align`: 'l'/'left', 'r'/'right' or 'c'/'center'
    per column (default: all left)."""
    def cell(v):
        return str(v).replace('|', '\\|').replace('\n', ' ')
    align = align or ['l'] * len(header)
    if len(align) != len(header):
        raise ValueError('md_table: %d alignments for %d columns' % (len(align), len(header)))
    bad = [a for a in align if a not in _MD_RULE]
    if bad:
        raise ValueError('md_table: unknown alignment %r (use l, r or c)' % bad[0])
    lines = ['| ' + ' | '.join(cell(h) for h in header) + ' |',
             '| ' + ' | '.join(_MD_RULE[a] for a in align) + ' |']
    for row in body:
        row = list(row)
        if len(row) != len(header):
            raise ValueError('md_table: a row has %d cells for %d columns: %r'
                             % (len(row), len(header), row))
        lines.append('| ' + ' | '.join(cell(v) for v in row) + ' |')
    return '\n'.join(lines)


def _norm_categories(categories):
    out = []
    for c in categories:
        if isinstance(c, (tuple, list)):
            if len(c) != 2:
                raise ValueError('a grouped category is (group, label), not %r' % (c,))
            out.append((str(c[0]), str(c[1])))
        else:
            out.append((None, str(c)))
    return out


class Chart:
    """What a chart plotted - enough to write its table twin (Chart.markdown).

    Figure.tables() names the twins '<figure>-table-<n>' (n counts the
    figure's charts from 1) and build.py writes each into the README between
    its <!-- readme:gen NAME --> markers.
    """

    def __init__(self, kind, categories, series, labels, unit, fmt, box, x_title=None,
                 category_title=None, group_title=None):
        self.kind = kind
        self.categories = categories          # [(group or None, label)]
        self.series = series                  # [(stack key, [values])] in stack order
        self.labels = labels                  # {stack key: legend label}
        self.unit = unit
        self.fmt = fmt
        self.box = box
        self.x_title = x_title
        self.category_title = category_title
        self.group_title = group_title

    def markdown(self, category_title=None, group_title=None):
        """The chart as a markdown table - the README's table view of it.

        The column titles default to the ones the chart was drawn with
        (category_title= / group_title= on the chart call).
        """
        category_title = category_title or self.category_title
        group_title = group_title or self.group_title
        grouped = any(g for g, _ in self.categories)
        unit = (' (%s)' % self.unit) if self.unit else ''
        if self.kind == 'lines':
            head = [category_title or self.x_title or 'Version']
        else:
            head = ([group_title or 'Group'] if grouped else []) + [category_title or 'Category']
        head += [self.labels[k] + unit for k, _ in self.series]
        body = []
        for i, (g, label) in enumerate(self.categories):
            row = ([g or ''] if grouped and self.kind != 'lines' else []) + [label]
            for _, vals in self.series:
                v = vals[i]
                row.append('\u2014' if v is None else self.fmt(v))
            body.append(row)
        align = ['l'] * (len(head) - len(self.series)) + ['r'] * len(self.series)
        return md_table(head, body, align)


# --------------------------------------------------------------------------
# The figure
# --------------------------------------------------------------------------

_LAYERS = ('group', 'edge', 'node', 'chart', 'label')
_SOLID_KINDS = {'node', 'chip', 'pill', 'text', 'legend', 'chart'}


class Figure:
    """One README figure: a dark card with a header, content and a source line.

    height=None sizes the card to its content (a multiple of 4); a given
    height is checked instead.
    """

    def __init__(self, name, width=WIDTH, height=None, title='', subtitle='', source='',
                 desc=None, logo=LOGO_PATH):
        if not isinstance(name, str) or not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_-]*', name):
            raise ValueError('figure name %r must be a file-name-safe id' % (name,))
        if width != WIDTH or isinstance(width, bool):
            raise LayoutError('figure %r: the canvas is %d wide (STYLE.md "Canvas"), not %r'
                              % (name, WIDTH, width))
        if height is not None:
            ok = (isinstance(height, (int, float)) and not isinstance(height, bool) and
                  height > 0 and float(height).is_integer() and int(height) % 4 == 0)
            if not ok:
                raise LayoutError('figure %r: height %r must be a positive multiple of 4'
                                  % (name, height))
            height = int(height)
        self.name = name
        self.width = width
        self.height = height
        self.title = title
        self.subtitle = subtitle
        self.source = source
        self.desc = desc
        for what, s in (('title', title), ('subtitle', subtitle), ('source', source),
                        ('desc', desc or '')):
            self._clean(what, s)
        self.charts = []
        self._notes = []
        self._layers = {k: [] for k in _LAYERS}
        self._markers = {}
        self._recs = []
        self._edges = []
        self._bottom = None
        self._n_edges = 0
        self._logo = load_logo(logo) if logo else None
        self._header_check()

    # ---- geometry the designers use -------------------------------------
    @property
    def left(self):
        return MARGIN

    @property
    def right(self):
        return self.width - MARGIN

    @property
    def inner_width(self):
        return self.width - 2 * MARGIN

    def next_y(self, gap=GAP):
        """Where the next stacked block starts: below everything placed so far."""
        if self._bottom is None:
            return CONTENT_TOP
        return _ceil_to(self._bottom + gap, GRID)

    def columns(self, n, gap=24, x=None, w=None):
        return columns(n, gap, self.left if x is None else x, self.inner_width if w is None else w)

    def note(self, sentence):
        """Add a sentence to the figure's <desc> (screen-reader text)."""
        self._clean('note', sentence)
        self._notes.append(sentence.strip())

    def tables(self):
        """{block name: markdown}: the table twin of every chart, '<figure>-table-<n>'.

        build.py writes each into README.md between <!-- readme:gen NAME -->
        markers (STYLE.md: every chart has a table twin in the README).
        """
        return {'%s-table-%d' % (self.name, i + 1): c.markdown()
                for i, c in enumerate(self.charts)}

    # ---- internals --------------------------------------------------------
    def _fail(self, msg):
        raise LayoutError('figure %r: %s' % (self.name, msg))

    def _clean(self, what, s):
        bad = xml_problem(s)
        if bad:
            self._fail('%s %r %s' % (what, str(s)[:40], bad))

    def _colour(self, c, what):
        try:
            return resolve_colour(c, what)
        except LayoutError as e:
            self._fail(str(e))

    def _fit(self, what, text, width, size, weight=400, family='sans', ls=0.0):
        require_fit(self.name, what, text, width, size, weight, family, ls)

    def _on_grid(self, what, label, *vals):
        bad = [v for v in vals if abs(v / GRID - round(v / GRID)) > 1e-9]
        if bad:
            self._fail('%s %r is off the %d-unit grid (%s); use snap() or columns()'
                       % (what, label, GRID, ', '.join(num(b) for b in bad)))

    def _positive(self, what, label, w, h):
        if not (w > 0 and h > 0):
            self._fail('%s %r has width %s and height %s; both must be positive'
                       % (what, label, num(w), num(h)))

    def _rec(self, kind, label, x0, y0, x1, y1, owner=None, collide=True):
        """Register a box: margin-checked always, overlap-checked when it collides."""
        rec = _Rec(kind, label, x0, y0, x1, y1, owner, collide)
        self._recs.append(rec)
        self._bottom = y1 if self._bottom is None else max(self._bottom, y1)
        return rec

    def _emit(self, layer, markup):
        self._layers[layer].append(markup)

    def _text_el(self, x, y, s, size, weight=400, ink='primary', family='sans',
                 anchor='start', letter_spacing=0.0, opacity=None):
        self._clean('text', s)
        attrs = {'x': x, 'y': y, 'font-size': size}
        if family == 'mono':
            attrs['font-family'] = MONO
        if weight != 400:
            attrs['font-weight'] = weight
        try:
            attrs['fill'] = _ink(ink)
        except LayoutError as e:
            self._fail('text %r: %s' % (str(s)[:40], e))
        if opacity is not None:
            attrs['fill-opacity'] = opacity
        if anchor != 'start':
            attrs['text-anchor'] = anchor
        if letter_spacing:
            attrs['letter-spacing'] = letter_spacing
        return _tag('text', attrs, esc(s))

    def _marker_id(self, colour, start=False):
        key = colour.lstrip('#').lower()
        mid = '%s-%s-%s' % (self.name, 'as' if start else 'ah', key)
        self._markers[mid] = (colour, start)
        return mid

    # ---- header & footer -------------------------------------------------
    def _logo_box(self):
        if not self._logo:
            return None
        w = LOGO_HEIGHT * self._logo.aspect
        return (self.right - w, LOGO_CENTER_Y - LOGO_HEIGHT / 2, w, LOGO_HEIGHT)

    def _header_check(self):
        lb = self._logo_box()
        limit = (lb[0] - LOGO_GAP if lb else self.right) - self.left
        if self.title:
            self._fit('title', self.title, limit, *TYPE['title'])
        if self.subtitle:
            self._fit('subtitle', self.subtitle, limit, *TYPE['subtitle'])

    def _source_lines(self):
        if not self.source:
            return []
        lines = wrap(self.source, self.inner_width, *TYPE['footnote'])
        if len(lines) > 2:
            self._fail('the source line wraps to %d lines; keep it to two' % len(lines))
        return lines

    def _footer_reserve(self):
        n = len(self._source_lines())
        return BOTTOM_PAD if n == 0 else FOOTER_RESERVE + FOOTER_LINE * (n - 1)

    def _resolve_height(self):
        # never shorter than the header, even when nothing is drawn below it
        bottom = max(CONTENT_TOP, self._bottom if self._bottom is not None else CONTENT_TOP)
        need = _ceil_to(bottom + self._footer_reserve(), GRID)
        if self.height is None:
            return need
        if self.height < need:
            self._fail('content reaches y=%s, so the card needs height >= %d (has %d)'
                       % (num(bottom), need, self.height))
        return self.height

    # ---- primitives --------------------------------------------------------
    def text(self, x, y, s, size=13.5, weight=400, ink='primary', family='sans',
             anchor='start', letter_spacing=0.0, v='baseline', max_width=None,
             upper=False, collide=True, layer='label'):
        """One line of text. y is the baseline (or the centre when v='middle').

        Returns its estimated box. With max_width, raises if it does not fit.
        """
        s = str(s).upper() if upper else str(s)
        if '\n' in s or '\r' in s:
            self._fail('text %r holds a line break; text() draws one line - use textblock()'
                       % s[:40])
        base = y + 0.35 * size if v == 'middle' else y
        w = text_width(s, size, weight, family, letter_spacing)
        if max_width is not None:
            self._fit('text', s, max_width, size, weight, family, letter_spacing)
        self._emit(layer, self._text_el(x, base, s, size, weight, ink, family, anchor, letter_spacing))
        rec = _text_rec('text', s, x, base, w, size, anchor)
        self._rec('text', s, rec.x0, rec.y0, rec.x1, rec.y1, collide=collide)
        return Box(rec.x0, rec.y0, rec.x1 - rec.x0, rec.y1 - rec.y0, s)

    def textblock(self, x, y, s, width, size=13.5, weight=400, ink='secondary',
                  family='sans', line_height=None, anchor='start', max_lines=None, collide=True):
        """Wrapped text; y is the FIRST baseline. Returns the block's box."""
        lines = wrap(s, width, size, weight, family)
        if max_lines is not None and len(lines) > max_lines:
            self._fail('text %r wraps to %d lines (max %d) at width %s'
                       % (s[:40], len(lines), max_lines, num(width)))
        lh = line_height or round(size * 1.45, 1)
        top = y - 0.76 * size
        for i, line in enumerate(lines):
            if line:
                self._emit('label', self._text_el(x, y + i * lh, line, size, weight, ink,
                                                  family, anchor))
        bottom = y + (len(lines) - 1) * lh + 0.24 * size
        x0 = x if anchor == 'start' else x - width / 2 if anchor == 'middle' else x - width
        self._rec('text', s[:40], x0, top, x0 + width, bottom, collide=collide)
        return Box(x0, top, width, bottom - top, s[:40])

    def divider(self, x1, y, x2, colour=HAIRLINE):
        """A horizontal hairline from x1 to x2 (inside the margins, below the header)."""
        if not x2 > x1:
            self._fail('divider from x=%s to x=%s runs backwards' % (num(x1), num(x2)))
        c = self._colour(colour, 'divider colour')
        self._emit('group', _tag('path', {'d': 'M%s,%sH%s' % (num(x1), num(y), num(x2)),
                                          'stroke': c, 'stroke-width': 1, 'fill': 'none'}))
        self._rec('rule', 'divider', x1, y - 0.5, x2, y + 0.5, collide=False)

    def node(self, x, y, w, h, title, detail=None, role='neutral', detail_mono=False,
             align='left', wrap_detail=False, collide=True):
        """A component box in its identity colour, with a title and optional detail.

        detail: a string (newlines split lines) or a list of lines; with
        wrap_detail=True a string is wrapped to the box. Raises when any line
        does not fit or the lines do not fit the height.
        """
        self._on_grid('node', title, x, y, w, h)
        self._positive('node', title, w, h)
        colour = role_colour(role)
        rx, acc = NODE['rx'], NODE['accent']
        fill = mix(colour, NODE['panel'], NODE['mix'])
        self._emit('node', _tag('rect', {
            'x': x, 'y': y, 'width': w, 'height': h, 'rx': rx, 'fill': fill,
            'stroke': colour, 'stroke-opacity': NODE['stroke_opacity'],
            'stroke-width': NODE['stroke_width']}))
        self._emit('node', _tag('path', {'d': _accent_d(x, y, h, rx, acc), 'fill': colour}))
        fam = 'mono' if detail_mono else 'sans'
        dsize, dweight = TYPE['node_detail']
        if align == 'center':
            avail = w - acc - 2 * 14
            tx, anchor = x + acc + (w - acc) / 2, 'middle'
        else:
            avail = w - NODE['pad'] - NODE['pad_right']
            tx, anchor = x + NODE['pad'], 'start'
        if detail is None:
            dlines = []
        elif isinstance(detail, (list, tuple)):
            dlines = [str(d) for d in detail]
        elif wrap_detail:
            dlines = wrap(detail, avail, dsize, dweight, fam)
        else:
            dlines = str(detail).split('\n')
        tsize, tweight = TYPE['node_title']
        self._fit('node title', title, avail, tsize, tweight)
        for d in dlines:
            self._fit('node detail', d, avail, dsize, dweight, fam)
        # Stack the lines (title, then details) and centre the block on the node.
        specs = [(title, tsize, tweight, 'sans', 'primary')] + \
                [(d, dsize, dweight, fam, 'secondary') for d in dlines]
        pitches = [0] + [20] + [18] * (len(dlines) - 1) if dlines else [0]
        offs, acc_y = [], 0
        for p in pitches[:len(specs)]:
            acc_y += p
            offs.append(acc_y)
        block_top = -0.72 * specs[0][1]
        block_bot = offs[-1] + 0.22 * specs[-1][1]
        if block_bot - block_top + 16 > h:
            self._fail('node %r needs height >= %d for its %d line(s) (has %s)'
                       % (title, math.ceil(block_bot - block_top + 16), len(specs), num(h)))
        first = y + h / 2 - (block_bot + block_top) / 2
        for (s, size, weight, family, ink), off in zip(specs, offs):
            self._emit('node', self._text_el(tx, round(first + off, 2), s, size, weight, ink,
                                             family, anchor))
        self._rec('node', title, x, y, x + w, y + h, collide=collide)
        return Node(x, y, w, h, title)

    def group(self, x, y, w, h, label, collide=True):
        """A dashed container with an UPPERCASE label at its top-left."""
        self._on_grid('group', label, x, y, w, h)
        self._positive('group', label, w, h)
        self._emit('group', _tag('rect', {
            'x': x, 'y': y, 'width': w, 'height': h, 'rx': GROUP['rx'],
            'fill': GROUP['fill'], 'fill-opacity': GROUP['fill_opacity'],
            'stroke': GROUP['stroke'], 'stroke-width': GROUP['stroke_width'],
            'stroke-dasharray': GROUP['dash']}))
        size, weight = TYPE['group_label']
        s = str(label).upper()
        self._fit('group label', s, w - 32, size, weight, 'sans', 1.2)
        self._emit('group', self._text_el(x + 16, y + 24, s, size, weight, 'group', 'sans',
                                          'start', 1.2))
        g = Group(x, y, w, h, label)
        self._rec('group', label, x, y, x + w, y + h, owner=g, collide=collide)
        tw = text_width(s, size, weight, 'sans', 1.2)
        self._rec('text', s, x + 16, y + 24 - 0.76 * size, x + 16 + tw, y + 24 + 0.24 * size,
                  owner=g, collide=collide)
        return g

    def pill(self, x, y, s, anchor='middle', collide=True, layer='label'):
        """A label on a pill; (x, y) is its centre (anchor='start': its left middle)."""
        size, weight = TYPE['edge_label']
        tw = text_width(s, size, weight)
        w = math.ceil(tw + 2 * PILL['pad'])
        h = PILL['height']
        x0 = x - w / 2 if anchor == 'middle' else x
        y0 = y - h / 2
        self._emit(layer, _tag('rect', {'x': x0, 'y': y0, 'width': w, 'height': h,
                                        'rx': PILL['rx'], 'fill': PILL['fill'],
                                        'stroke': PILL['stroke'], 'stroke-width': 1}))
        self._emit(layer, self._text_el(x0 + w / 2, y + 0.35 * size, s, size, weight,
                                        'secondary', 'sans', 'middle'))
        rec = self._rec('pill', s, x0, y0, x0 + w, y0 + h, collide=collide)
        return Box(x0, y0, w, h, s) if rec else None

    def badge(self, x, y, s, role=None, collide=True):
        """A small capsule tag (x, y = top-left), with a dot in an identity colour.

        Sized to HOLD the label in any font a reader may have (text_width);
        the dot and the label are centred inside it by their real advance, so
        the padding reads the same on both sides.
        """
        size, weight = TYPE['badge']
        s = str(s)
        dot = 14 if role else 0                     # an 8-unit dot and a 6-unit gap
        w = math.ceil(text_width(s, size, weight) + 2 * 11 + dot)
        h = 24
        x0 = x + (w - dot - advance(s, size, weight)) / 2
        self._emit('label', _tag('rect', {'x': x, 'y': y, 'width': w, 'height': h, 'rx': 12,
                                          'fill': CHIP['fill'], 'stroke': PILL['stroke'],
                                          'stroke-width': 1}))
        if role:
            self._emit('label', _tag('circle', {'cx': x0 + 4, 'cy': y + h / 2, 'r': 4,
                                                'fill': series_colour(role)}))
        self._emit('label', self._text_el(x0 + dot, y + h / 2 + 0.35 * size, s, size, weight,
                                          'secondary'))
        self._rec('chip', s, x, y, x + w, y + h, collide=collide)
        return Box(x, y, w, h, s)

    def stat(self, x, y, value, label, w=216, h=88, unit=None, role=None, collide=True):
        """A hero stat chip: a large value (with unit) over a short label.

        role (identity or stack key) adds the node-style accent bar, so a
        number can be tied to the stack or component it belongs to.
        """
        self._on_grid('stat', label, x, y, w, h)
        self._positive('stat', label, w, h)
        pad = 18
        self._emit('node', _tag('rect', {'x': x, 'y': y, 'width': w, 'height': h, 'rx': CHIP['rx'],
                                         'fill': CHIP['fill'], 'stroke': CHIP['stroke'],
                                         'stroke-width': 1}))
        if role:
            self._emit('node', _tag('path', {'d': _accent_d(x, y, h, CHIP['rx'], 4),
                                             'fill': series_colour(role)}))
        vsize, vweight = TYPE['stat_value']
        usize, uweight = TYPE['stat_unit']
        lsize, lweight = TYPE['stat_label']
        vtext = str(value)
        self._clean('stat value', vtext)
        vw = text_width(vtext, vsize, vweight)
        uw = text_width(' ' + unit, usize, uweight) if unit else 0
        if (vw + uw) * (1 + SPARE) > w - 2 * pad:
            self._fail('stat %r value %r%s does not fit a %s-wide chip'
                       % (label, vtext, ' ' + unit if unit else '', num(w)))
        lines = wrap(label, w - 2 * pad, lsize, lweight)
        if len(lines) > 2:
            self._fail('stat label %r wraps to %d lines; keep it to two' % (label, len(lines)))
        vbase = y + 20 + 0.72 * vsize
        lbase = vbase + 24
        needed = lbase + 17 * (len(lines) - 1) + 0.24 * lsize + 16 - y
        if needed > h:
            self._fail('stat %r needs height >= %d (has %s)' % (label, math.ceil(needed), num(h)))
        if unit:
            self._clean('stat unit', unit)
            body = ('%s<tspan font-size="%s" font-weight="%d" fill="%s" dx="4">%s</tspan>'
                    % (esc(vtext), num(usize), uweight, INK['secondary'], esc(unit)))
            self._emit('node', _tag('text', {'x': x + pad, 'y': vbase, 'font-size': vsize,
                                             'font-weight': vweight, 'fill': INK['primary']}, body))
        else:
            self._emit('node', self._text_el(x + pad, vbase, vtext, vsize, vweight, 'primary'))
        for i, line in enumerate(lines):
            self._emit('node', self._text_el(x + pad, lbase + 17 * i, line, lsize, lweight,
                                             'secondary'))
        self._rec('chip', label, x, y, x + w, y + h, collide=collide)
        return Box(x, y, w, h, label)

    def legend(self, items, x=None, y=None, kind='bar', max_width=None, collide=True):
        """A row of keys. items: stack keys, role keys or (key, label) pairs.

        kind mirrors the mark: 'bar' (rounded square), 'line' (stroke with its
        marker), 'dot' (the stack's marker shape) or 'node' (a mini node).
        Wraps to further rows past max_width. (x, y) is the top-left.
        Rows are filled by the generous width estimate, so the legend fits in
        any font; within a row the keys are placed by their real advance, so
        the gaps between them read even.
        """
        x = self.left if x is None else x
        y = self.next_y() if y is None else y
        max_width = (self.right - x) if max_width is None else max_width
        size = TYPE['legend'][0]
        row_h, gap_item = 24, 24
        if kind not in ('bar', 'dot', 'line', 'node'):
            raise ValueError('legend kind must be bar, dot, line or node')
        sw = {'bar': 12, 'dot': 12, 'line': 22, 'node': 16}[kind]
        entries = []
        for it in items:
            key, label = (it if isinstance(it, (tuple, list)) else
                          (it, STACK_LABEL.get(it) or IDENTITY_LABEL[ROLE_ALIASES.get(it, it)]))
            entries.append((key, label, series_colour(key), sw + 8 + text_width(label, size),
                            sw + 8 + advance(label, size)))

        def flow(limit):
            rows_, used = [[]], 0
            for e in entries:
                if rows_[-1] and used + e[3] > limit:
                    rows_.append([])
                    used = 0
                rows_[-1].append(e)
                used += e[3] + gap_item
            return rows_
        rows = flow(max_width)
        if len(rows) > 1:          # balance the rows: no lone item on the last one
            lo_w, hi_w = max(e[3] for e in entries), max_width
            while hi_w - lo_w > 1:
                mid_w = (lo_w + hi_w) / 2
                if len(flow(mid_w)) <= len(rows):
                    hi_w = mid_w
                else:
                    lo_w = mid_w
            rows = flow(hi_w)
        right = x
        cy = y
        for r_i, row in enumerate(rows):
            cy = y + r_i * row_h
            cx = x
            for key, label, colour, item_w, item_adv in row:
                mid = cy + 8
                if kind == 'bar':
                    self._emit('label', _tag('rect', {'x': cx, 'y': mid - 6, 'width': 12,
                                                      'height': 12, 'rx': 3, 'fill': colour}))
                elif kind == 'dot':
                    self._emit('label', _shape(STACK_SHAPE.get(key, 'circle'), cx + 6, mid, 11,
                                               colour))
                elif kind == 'line':
                    self._emit('label', _tag('path', {
                        'd': 'M%s,%sH%s' % (num(cx), num(mid), num(cx + 22)), 'stroke': colour,
                        'stroke-width': 2, 'stroke-linecap': 'round', 'fill': 'none'}))
                    self._emit('label', _shape(STACK_SHAPE.get(key, 'circle'), cx + 11, mid, 9,
                                               colour))
                else:
                    self._emit('label', _tag('rect', {
                        'x': cx + 0.75, 'y': mid - 7.25, 'width': 14.5, 'height': 14.5, 'rx': 4,
                        'fill': mix(colour, NODE['panel'], NODE['mix'] * 2), 'stroke': colour,
                        'stroke-opacity': NODE['stroke_opacity'], 'stroke-width': 1.5}))
                self._emit('label', self._text_el(cx + sw + 8, mid + 0.35 * size, label, size,
                                                  400, 'secondary'))
                right = max(right, cx + item_w)
                cx += item_adv + gap_item
        bottom = cy + 16
        self._rec('legend', 'legend', x, y, right, bottom, collide=collide)
        return Box(x, y, right - x, bottom - y, 'legend')

    # ---- edges -------------------------------------------------------------
    def edge(self, points, label=None, dashed=False, color=None, arrow='end', route='straight',
             radius=None, label_at=None, width=None, collide=True):
        """A connector through `points` ((x, y) tuples or node anchors).

        route: 'straight' (a polyline through the points), 'elbow' (orthogonal:
        a Z or an L chosen from the anchors' sides, rounded corners), 'hv' /
        'vh' (one corner: horizontal or vertical first). arrow: 'end', 'start',
        'both' or None. color: an identity role, a stack key or a hex (never
        brand red); the arrowheads follow it. label sits on a pill at the
        middle of the longest segment when that leaves a visible stem on both
        sides of it (10 more units at an arrowhead); otherwise BESIDE the
        segment - to its right when vertical, above it when horizontal - so a
        pill never hides the arrow. label_at=(x, y) places it yourself.
        """
        if len(points) < 2:
            raise ValueError('an edge needs two points')
        if arrow not in ('end', 'start', 'both', None):
            raise ValueError("arrow must be 'end', 'start', 'both' or None")
        colour = EDGE['color'] if color is None else self._colour(color, 'edge colour')
        width = EDGE['width'] if width is None else width
        radius = EDGE['radius'] if radius is None else radius
        pts = _route(points, route)
        pts = _dedupe(pts)
        name = label or 'edge %d' % (self._n_edges + 1)
        self._n_edges += 1
        hl = EDGE['head_length']
        drawn = list(pts)
        if arrow in ('end', 'both'):
            drawn[-1] = self._shorten(drawn[-2], drawn[-1], hl - 1, name)
        if arrow in ('start', 'both'):
            drawn[0] = self._shorten(drawn[1], drawn[0], hl - 1, name)
        attrs = {'d': _path_d(drawn, radius), 'fill': 'none', 'stroke': colour,
                 'stroke-width': width, 'stroke-linejoin': 'round'}
        if dashed:
            attrs['stroke-dasharray'] = EDGE['dash']
        if arrow in ('end', 'both'):
            attrs['marker-end'] = 'url(#%s)' % self._marker_id(colour)
        if arrow in ('start', 'both'):
            attrs['marker-start'] = 'url(#%s)' % self._marker_id(colour, start=True)
        self._emit('edge', _tag('path', attrs))
        box = None
        if label:
            if label_at is None:
                label_at = self._label_spot(pts, label, arrow)
            box = self.pill(label_at[0], label_at[1], label, collide=collide)
        for p in pts:
            self._bottom = p[1] if self._bottom is None else max(self._bottom, p[1])
        self._edges.append((name, pts, box, collide))
        return Edge(pts, label, box)

    @staticmethod
    def _pill_size(s):
        size, weight = TYPE['edge_label']
        return math.ceil(text_width(s, size, weight) + 2 * PILL['pad']), PILL['height']

    def _label_spot(self, pts, label, arrow):
        """Where an edge label's pill goes: on the longest segment, or beside it.

        On the segment only when the pill leaves a visible stem on both sides
        (8 units, plus the arrowhead's length on a side that ends in one).
        """
        segs = list(zip(pts, pts[1:]))
        lens = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segs]
        i = lens.index(max(lens))                      # the first longest: deterministic
        (ax, ay), (bx, by) = segs[i]
        mx, my = (ax + bx) / 2, (ay + by) / 2
        pw, ph = self._pill_size(label)
        vertical, horizontal = abs(ax - bx) < 0.01, abs(ay - by) < 0.01
        if not (vertical or horizontal):
            return mx, my
        along = ph if vertical else pw
        need_a = 8 + (EDGE['head_length'] if i == 0 and arrow in ('start', 'both') else 0)
        need_b = 8 + (EDGE['head_length'] if i == len(segs) - 1 and arrow in ('end', 'both')
                      else 0)
        if (lens[i] - along) / 2 >= max(need_a, need_b):
            return mx, my
        if vertical:
            return mx + 8 + pw / 2, my                 # beside, to the right of the line
        return mx, my - 8 - ph / 2                     # beside, above the line

    def connect(self, a, b, label=None, sides=None, t=(0.5, 0.5), route='elbow', **kw):
        """An edge between two boxes, leaving and entering on the facing sides."""
        if sides is None:
            if b.y >= a.y2:
                sides = ('bottom', 'top')
            elif b.y2 <= a.y:
                sides = ('top', 'bottom')
            elif b.x >= a.x2:
                sides = ('right', 'left')
            elif b.x2 <= a.x:
                sides = ('left', 'right')
            else:
                self._fail('connect(%r, %r): the boxes overlap' % (a.label, b.label))
        return self.edge([a.port(sides[0], t[0]), b.port(sides[1], t[1])], label=label,
                         route=route, **kw)

    def _shorten(self, frm, to, by, name):
        d = math.hypot(to[0] - frm[0], to[1] - frm[1])
        if d < by + 4:
            self._fail('edge %r: its last segment (%s units) is too short for an arrowhead'
                       % (name, num(d)))
        k = (d - by) / d
        return (frm[0] + (to[0] - frm[0]) * k, frm[1] + (to[1] - frm[1]) * k)

    # ---- charts -----------------------------------------------------------
    def _norm_series(self, series, n, what):
        if not isinstance(series, dict):
            raise TypeError('figure %r: %s: series must be a dict keyed by stack (%s) - colour '
                            'follows the stack, never the position'
                            % (self.name, what, ', '.join(STACK_ORDER)))
        unknown = [k for k in series if k not in STACK_COLOR]
        if unknown:
            raise ValueError('figure %r: %s: unknown stack key(s) %s - use %s'
                             % (self.name, what, unknown, ', '.join(STACK_ORDER)))
        out = []
        for k in STACK_ORDER:
            if k in series:
                vals = list(series[k])
                if len(vals) != n:
                    raise ValueError('figure %r: %s: series %r has %d values for %d categories'
                                     % (self.name, what, k, len(vals), n))
                for v in vals:
                    if v is not None and (isinstance(v, bool) or not isinstance(v, (int, float))
                                          or not math.isfinite(v)):
                        raise ValueError('figure %r: %s: series %r has %r, which is not a finite '
                                         'number' % (self.name, what, k, v))
                out.append((k, vals))
        if not out:
            raise ValueError('figure %r: %s: no series' % (self.name, what))
        return out

    def _formatter(self, spec, values, what):
        """value_formatter() with the figure named in its errors, signed with a true minus."""
        try:
            fmt = value_formatter(spec, values)
            for v in values:                  # a bad format string fails here, by name
                fmt(v)
        except LayoutError as e:
            self._fail('%s: %s' % (what, e))
        except (ValueError, TypeError, IndexError, KeyError, AttributeError) as e:
            self._fail('%s: value_format %r cannot format the values: %s: %s'
                       % (what, spec, type(e).__name__, e))
        return lambda v: _minus(fmt(v))

    def _labels(self, ser, labels):
        labels = labels or {}
        return {k: labels.get(k, STACK_LABEL[k]) for k, _ in ser}

    def _chart_frame(self, ser, lab, x, y, w, legend, kind):
        """(px, pw, top, panel_y): the chart's column and where its panel starts.

        Two series or more get a legend directly above the panel (STYLE.md);
        legend='always' adds one for a single series too (when nothing else on
        the figure names its stack), legend=False never draws one.
        """
        if legend not in (True, False, 'always'):
            raise ValueError("legend must be True, False or 'always'")
        px = self.left if x is None else x
        pw = self.inner_width if w is None else w
        if not pw > 0:
            self._fail('a chart of width %s' % num(pw))
        top = self.next_y(CHART_GAP) if y is None else y
        panel_y = top
        if legend and (len(ser) > 1 or legend == 'always'):
            box = self.legend([(k, lab[k]) for k, _ in ser], x=px, y=top, kind=kind,
                              max_width=pw, collide=False)
            panel_y = box.y2 + 16
        return px, pw, top, panel_y

    def _category_column(self, cats, px, pw, label_width=None):
        """x where the plot starts, right of the category labels."""
        csize = TYPE['category'][0]
        need = max(text_width(c, csize) for _, c in cats) * (1 + SPARE)
        col = max(label_width or 0, need)
        plot_x0 = _ceil_to(px + 20 + col + 16, GRID)
        if plot_x0 - px > pw * 0.45:
            self._fail('the category labels take %d of %d units; shorten them' % (col, pw))
        return plot_x0

    def _row_layout(self, cats, heights, top, gap):
        """y of every row, the group headers and rules, and the plot segments.

        A new group gets a header band (and, after the first, a hairline rule);
        gridlines are drawn per segment so they never cross a header.
        """
        ys, headers, segments = [], [], []
        cur = top
        seg_start = None
        prev = object()
        for i, (g, _) in enumerate(cats):
            if g != prev:
                if i:
                    segments.append((seg_start, cur - gap))
                    cur += 8
                if g is not None:
                    if i:
                        headers.append(('rule', cur))
                        cur += 20
                    headers.append((g, cur + 10))
                    cur += 28
                seg_start = cur
                prev = g
            ys.append(cur)
            cur += heights[i] + gap
        segments.append((seg_start, cur - gap))
        return ys, headers, segments, cur - gap

    def _scale(self, cons, x0, pw, zero=True, domain=None, what='chart', overhang=8):
        """(lo, hi, step): a linear axis whose ends are whole 1-2-2.5-5 steps.

        cons: (value, room needed right of it, room needed left of it) for
        every value, so each value label fits inside the plot (a right-hand
        label may overhang the plot's end by `overhang`, into the panel's
        padding). zero=True keeps 0 on the axis - bars grow from it, and
        negative values put it inside. domain=(lo, hi) fixes the axis, to
        share it across charts: it must hold every value and leave the labels
        their room, or this fails rather than drawing a label off the plot.
        """
        vals = [c[0] for c in cons]
        vmin, vmax = min(vals), max(vals)
        if zero:
            vmin, vmax = min(vmin, 0), max(vmax, 0)

        def fits_(lo, hi):
            span = hi - lo
            for v, rw, lw in cons:
                xv = x0 + (v - lo) / span * pw
                if rw and xv + rw > x0 + pw + overhang + 1e-6:
                    return False
                if lw and xv - lw < x0 - 1e-6:
                    return False
            return True

        if domain is not None:
            if not (isinstance(domain, (tuple, list)) and len(domain) == 2):
                raise ValueError('figure %r: %s: domain is (lo, hi), not %r' % (self.name, what, domain))
            lo, hi = domain
            if not hi > lo:
                self._fail('%s: the domain %s-%s runs backwards' % (what, num(lo), num(hi)))
            if lo > vmin + 1e-9 or hi < vmax - 1e-9:
                self._fail('%s: the domain %s-%s leaves out values: they run %s-%s%s'
                           % (what, num(lo), num(hi), num(min(vals)), num(max(vals)),
                              ' and the axis must include 0' if zero else ''))
            step = domain_step(lo, hi)
            if step is None:
                self._fail('%s: the domain %s-%s is not a whole number of 1-2-2.5-5 steps'
                           % (what, num(lo), num(hi)))
            if not fits_(lo, hi):
                self._fail('%s: the value labels do not fit inside the domain %s-%s; widen the '
                           'domain or the chart' % (what, num(lo), num(hi)))
            return lo, hi, step
        span0 = (vmax - vmin) or abs(vmax) or 1
        step = nice_step(span0 / 4.5)
        grow_l = vmin < 0 or not zero
        grow_r = vmax > 0 or not zero
        for _ in range(40):
            k_lo = math.floor(vmin / step + 1e-9)
            k_hi = math.ceil(vmax / step - 1e-9)
            if k_hi <= k_lo:
                k_hi = k_lo + 1
            for extra in range(9):
                for el in range(extra + 1):
                    er = extra - el
                    if (el and not grow_l) or (er and not grow_r):
                        continue
                    if (k_hi + er) - (k_lo - el) > 8:
                        continue
                    lo, hi = (k_lo - el) * step, (k_hi + er) * step
                    if fits_(lo, hi):
                        return lo, hi, step
            step = _next_step(step)
        self._fail('%s: no scale leaves room for the value labels; widen the chart' % what)

    def _panel(self, px, panel_y, pw, panel_bottom):
        self._emit('chart', _tag('rect', {'x': px, 'y': panel_y, 'width': pw,
                                          'height': panel_bottom - panel_y, 'rx': CHART['rx'],
                                          'fill': CHART['panel']}))

    def _vline(self, x, y0, y1, colour, width=1, dash=None):
        self._emit('chart', _tag('path', {'d': 'M%s,%sV%s' % (num(x), num(y0), num(y1)),
                                          'stroke': colour, 'stroke-width': width,
                                          'stroke-dasharray': dash, 'fill': 'none'}))

    def _hline(self, x0, y, x1, colour, width=1, dash=None):
        self._emit('chart', _tag('path', {'d': 'M%s,%sH%s' % (num(x0), num(y), num(x1)),
                                          'stroke': colour, 'stroke-width': width,
                                          'stroke-dasharray': dash, 'fill': 'none'}))

    def _backed_text(self, x, baseline, s, size, weight, ink, anchor='start', letter_spacing=0.0):
        """Text on a small panel-coloured backing, so no gridline or reference
        line can run through it."""
        w = text_width(s, size, weight, 'sans', letter_spacing)
        x0 = x if anchor == 'start' else x - w if anchor == 'end' else x - w / 2
        self._emit('chart', _tag('rect', {'x': x0 - 3, 'y': baseline - 0.8 * size,
                                          'width': w + 6, 'height': 1.1 * size, 'rx': 3,
                                          'fill': CHART['panel']}))
        self._emit('chart', self._text_el(x, baseline, s, size, weight, ink, 'sans', anchor,
                                          letter_spacing))

    def _tick_texts(self, values, step, lo, hi, what):
        try:
            return tick_labels(values, step, max(abs(lo), abs(hi)))
        except LayoutError as e:
            self._fail('%s: %s' % (what, e))

    def _x_axis(self, px, pw, x0, pwid, lo, hi, step, segments, axis_title, what):
        """Vertical gridlines per segment, tick labels and the axis title.

        The gridline at 0 is the axis colour (the baseline bars grow from).
        Returns the panel bottom.
        """
        vals = ticks(lo, hi, step)
        texts = self._tick_texts(vals, step, lo, hi, what)
        grid_bottom = segments[-1][1] + 8
        tsize = TYPE['tick'][0]
        base = grid_bottom + 18
        for v, s in zip(vals, texts):
            tx = x0 + (v - lo) / (hi - lo) * pwid
            colour = CHART['axis'] if abs(v) < 1e-9 * step else CHART['grid']
            for s0, s1 in segments:
                self._vline(tx, s0 - 8, s1 + 8, colour)
            tw = text_width(s, tsize)
            if tx - tw / 2 < px + 2 or tx + tw / 2 > px + pw - 2:
                self._fail('%s: the tick label %r runs off the chart panel' % (what, s))
            self._emit('chart', self._text_el(tx, base, s, tsize, 400, 'secondary', 'sans',
                                              'middle'))
        if axis_title:
            asize = TYPE['axis_title'][0]
            self._fit('%s axis title' % what, axis_title, x0 + pwid - (px + 20), asize)
            base += 22
            self._emit('chart', self._text_el(x0 + pwid, base, axis_title, asize, 400, 'muted',
                                              'sans', 'end'))
        return base + 20

    def _group_headers(self, headers, px, pw):
        gsize, gweight = TYPE['group_label']
        for g, gy in headers:
            if g == 'rule':
                self._hline(px + 20, gy, px + pw - 20, CHART['grid'])
                continue
            s = g.upper()
            self._fit('group header', s, pw - 40, gsize, gweight, 'sans', 1.2)
            self._backed_text(px + 20, gy + 0.35 * gsize, s, gsize, gweight, 'group', 'start', 1.2)

    @staticmethod
    def _ref_parts(reference):
        rv, rl = ((reference['value'], reference['label']) if isinstance(reference, dict)
                  else reference)
        if isinstance(rv, bool) or not isinstance(rv, (int, float)) or not math.isfinite(rv):
            raise ValueError('a reference value must be a finite number, not %r' % (rv,))
        return rv, str(rl)

    def _reference(self, reference, xv, lo, hi, px, pw, plot_x0, panel_y, rows_top,
                   grid_bottom):
        """A dashed reference line with its label in the band above the plot."""
        rv, rl = self._ref_parts(reference)
        if not lo <= rv <= hi:
            self._fail('reference %s lies outside the axis %s-%s' % (num(rv), num(lo), num(hi)))
        rx_ = xv(rv)
        self._vline(rx_, rows_top - 4, grid_bottom, CHART['reference'], 1.25, '4 3')
        rsize, rweight = TYPE['reference']
        self._fit('reference label', rl, pw - 40, rsize, rweight)
        rw = text_width(rl, rsize, rweight)
        if rx_ + rw / 2 > px + pw - 20:
            anchor, x0_ = 'end', rx_ - rw
        elif rx_ - rw / 2 < plot_x0 - 8:
            anchor, x0_ = 'start', rx_
        else:
            anchor, x0_ = 'middle', rx_ - rw / 2
        if x0_ < px + 8 or x0_ + rw > px + pw - 8:
            self._fail('the reference label %r does not fit the chart panel beside x=%s'
                       % (rl, num(rx_)))
        self._emit('chart', self._text_el(rx_, panel_y + 20 + 9, rl, rsize, rweight,
                                          'secondary', 'sans', anchor))

    def hbar(self, categories, series, x=None, y=None, w=None, unit='', value_format=None,
             labels=None, axis_title=None, reference=None, legend=True, bar=None,
             domain_max=None, missing='skip', label_width=None, domain=None,
             category_title=None, group_title=None):
        """A horizontal bar chart: categories down the side, one bar per stack.

        categories: labels, or (group, label) pairs - each new group gets a
        header band. series: {stack key: [value or None per category]}.
        Negative values (a delta) grow left of a zero line, which then sits
        inside the plot. missing: 'skip' packs a category's present bars
        together, 'gap' keeps every stack's slot. reference: (value, label)
        or {'value', 'label'} draws a dashed line. domain_max=v fixes the axis
        at 0-v and domain=(lo, hi) at lo-hi, to share one axis across charts.
        legend: True (two series or more), 'always' or False.
        category_title / group_title name the table twin's columns.
        Returns a Chart; chart.markdown() is its table twin.
        """
        cats = _norm_categories(categories)
        ser = self._norm_series(series, len(cats), 'hbar')
        allv = [v for _, vals in ser for v in vals if v is not None]
        if not allv:
            self._fail('hbar: every value is missing')
        if missing not in ('skip', 'gap'):
            raise ValueError("missing must be 'skip' or 'gap'")
        if domain is not None and domain_max is not None:
            raise ValueError('hbar: give domain or domain_max, not both')
        if domain_max is not None:
            domain = (0, domain_max)
        fmt = self._formatter(value_format, allv, 'hbar')
        lab = self._labels(ser, labels)
        px, pw, top, panel_y = self._chart_frame(ser, lab, x, y, w, legend, 'bar')
        multi = len(ser) > 1
        t = bar if bar is not None else (18 if multi else 22)
        if not BAR[0] <= t <= BAR[1]:
            self._fail('bar thickness %s is outside %d-%d (STYLE.md "Charts")'
                       % (num(t), BAR[0], BAR[1]))
        csize = TYPE['category'][0]
        plot_x0 = self._category_column(cats, px, pw, label_width)
        plot_x1 = px + pw - 24
        pwid = plot_x1 - plot_x0
        heights, present = [], []
        for i in range(len(cats)):
            here = [(k, vals[i]) for k, vals in ser if vals[i] is not None or missing == 'gap']
            present.append(here)
            n = max(1, len(here))
            heights.append(n * t + (n - 1) * 2)
        rows_top = panel_y + 20 + (22 if reference else 0)
        ys, headers, segments, _ = self._row_layout(cats, heights, rows_top + 8,
                                                    14 if multi else 10)
        vsize, vweight = TYPE['value']
        cons = []
        for v in allv:
            room = 6 + text_width(with_unit(fmt(v), unit), vsize, vweight)
            cons.append((v, room, 0) if v >= 0 else (v, 0, room))
        if reference:
            cons.append((self._ref_parts(reference)[0], 0, 0))
        lo, hi, step = self._scale(cons, plot_x0, pwid, zero=True, domain=domain, what='hbar')

        def xv(v):
            return plot_x0 + (v - lo) / (hi - lo) * pwid
        x_zero = xv(0)
        # the panel is drawn first, so it needs the axis' height: lay out, then emit
        body = self._layers['chart']
        mark = len(body)
        panel_bottom = self._x_axis(px, pw, plot_x0, pwid, lo, hi, step, segments, axis_title,
                                    'hbar')
        axis = body[mark:]
        del body[mark:]
        self._panel(px, panel_y, pw, panel_bottom)
        body.extend(axis)
        labels_after = []
        for i, (_, c) in enumerate(cats):
            ry = ys[i]
            self._emit('chart', self._text_el(plot_x0 - 16, ry + heights[i] / 2 + 0.35 * csize,
                                              c, csize, 400, 'secondary', 'sans', 'end'))
            for j, (k, v) in enumerate(present[i]):
                if v is None:
                    continue
                by = ry + j * (t + 2)
                xe = xv(v)
                if abs(xe - x_zero) >= 0.5:
                    self._emit('chart', _tag('path', {'d': _bar_d(x_zero, by, xe, t),
                                                      'fill': STACK_COLOR[k]}))
                s = with_unit(fmt(v), unit)
                if v >= 0:
                    labels_after.append((xe + 6, by + t / 2 + 0.35 * vsize, s, 'start'))
                else:
                    labels_after.append((xe - 6, by + t / 2 + 0.35 * vsize, s, 'end'))
        if reference:
            self._reference(reference, xv, lo, hi, px, pw, plot_x0, panel_y, rows_top,
                            segments[-1][1] + 8)
        self._group_headers(headers, px, pw)
        for lx, ly, s, anchor in labels_after:
            self._backed_text(lx, ly, s, vsize, vweight, 'primary', anchor)
        box = self._rec('chart', 'hbar', px, top, px + pw, panel_bottom)
        chart = Chart('hbar', cats, ser, lab, unit, fmt, box, category_title=category_title,
                      group_title=group_title)
        self.charts.append(chart)
        self._describe(chart)
        return chart

    def dotplot(self, categories, series, x=None, y=None, w=None, unit='', value_format=None,
                labels=None, axis_title=None, legend=True, domain_max=None, value_labels='ends',
                reference=None, label_width=None, zero=True, domain=None,
                category_title=None, group_title=None):
        """One line per category, one marker per stack: compares a few stacks.

        Markers are >= 8 units, carry a 2-unit ring in the surface colour, and
        wear the stack's own shape as well as its colour (the palette alone is
        not all-pairs safe past three stacks). Markers that would cover each
        other fan out into lanes, top to bottom in stack-slot order in every
        row; the first stack ('all-ours') is drawn on top. A 2-unit connector
        spans each row's lowest to highest value. value_labels: 'ends'
        (lowest on the left, highest on the right), 'max', 'all' or None.
        zero=True starts the axis at 0; zero=False lets it start just below
        the data - a dot encodes position, not length, so a dot plot may zoom
        in. domain=(lo, hi) or domain_max fix the axis, to share it.
        """
        cats = _norm_categories(categories)
        ser = self._norm_series(series, len(cats), 'dotplot')
        allv = [v for _, vals in ser for v in vals if v is not None]
        if not allv:
            self._fail('dotplot: every value is missing')
        if value_labels not in ('ends', 'max', 'all', None):
            raise ValueError("value_labels must be 'ends', 'max', 'all' or None")
        if domain is not None and domain_max is not None:
            raise ValueError('dotplot: give domain or domain_max, not both')
        if domain_max is not None:
            domain = (0, domain_max)
        fmt = self._formatter(value_format, allv, 'dotplot')
        lab = self._labels(ser, labels)
        px, pw, top, panel_y = self._chart_frame(ser, lab, x, y, w, legend, 'dot')
        csize = TYPE['category'][0]
        plot_x0 = self._category_column(cats, px, pw, label_width)
        plot_x1 = px + pw - 24
        pwid = plot_x1 - plot_x0
        size = 11
        vsize, vweight = TYPE['value']

        def room(v):
            return text_width(with_unit(fmt(v), unit), vsize, vweight)
        cons = [(v, 0, 0) for v in allv]
        for i in range(len(cats)):
            row = [vals[i] for _, vals in ser if vals[i] is not None]
            if not row:
                continue
            if value_labels == 'all':
                cons += [(v, 12 + room(v), 0) for v in row]
            elif value_labels in ('max', 'ends'):
                cons.append((max(row), 12 + room(max(row)), 0))
            if value_labels == 'ends' and min(row) < max(row):
                cons.append((min(row), 0, 16 + room(min(row))))
        if reference:
            cons.append((self._ref_parts(reference)[0], 0, 0))
        lo, hi, step = self._scale(cons, plot_x0, pwid, zero=zero, domain=domain, what='dotplot')

        def xv(v):
            return plot_x0 + (v - lo) / (hi - lo) * pwid
        # markers closer than a marker's width would cover each other: fan
        # them out into lanes (centred on the row) and let the row grow
        placed_rows, heights = [], []
        for i in range(len(cats)):
            pts = [(k, vals[i], xv(vals[i])) for k, vals in ser if vals[i] is not None]
            offs = _dodge([p[2] for p in pts], size + 4, DOT_LANE)
            placed_rows.append([p + (o,) for p, o in zip(pts, offs)])
            span = (max(offs) - min(offs)) if offs else 0
            heights.append(max(32, _ceil_to(span + size + 16, GRID)))
        rows_top = panel_y + 20 + (22 if reference else 0)
        ys, headers, segments, _ = self._row_layout(cats, heights, rows_top, 0)
        body = self._layers['chart']
        mark = len(body)
        panel_bottom = self._x_axis(px, pw, plot_x0, pwid, lo, hi, step, segments, axis_title,
                                    'dotplot')
        axis = body[mark:]
        del body[mark:]
        self._panel(px, panel_y, pw, panel_bottom)
        body.extend(axis)
        if reference:
            self._reference(reference, xv, lo, hi, px, pw, plot_x0, panel_y, rows_top,
                            segments[-1][1] + 8)
        self._group_headers(headers, px, pw)
        labels_after = []
        for i, (_, c) in enumerate(cats):
            cy = ys[i] + heights[i] / 2
            self._emit('chart', self._text_el(plot_x0 - 16, cy + 0.35 * csize, c, csize, 400,
                                              'secondary', 'sans', 'end'))
            pts = placed_rows[i]
            if not pts:
                continue
            lo_p = min(pts, key=lambda p: (p[2], -p[3]))
            hi_p = max(pts, key=lambda p: (p[2], p[3]))
            if hi_p[2] - lo_p[2] > 1:
                self._hline(lo_p[2], cy, hi_p[2], CHART['axis'], 2)
            for k, v, mx, off in reversed(pts):      # slot 1 ends up on top
                self._emit('chart', _marker(STACK_SHAPE[k], mx, cy + off, size, STACK_COLOR[k],
                                            CHART['panel']))
            if value_labels == 'all':
                want = [(p, 'right') for p in pts]
            elif value_labels == 'max':
                want = [(hi_p, 'right')]
            elif value_labels == 'ends':
                want = [(hi_p, 'right')] + ([(lo_p, 'left')] if lo_p is not hi_p else [])
            else:
                want = []
            placed = []
            for (k, v, mx, off), side in want:
                s = with_unit(fmt(v), unit)
                lw = text_width(s, vsize, vweight)
                lx = mx + 12 if side == 'right' else mx - 12
                x0_ = lx if side == 'right' else lx - lw
                ly = cy + off
                r = _Rec('label', s, x0_, ly - 8, x0_ + lw, ly + 8)
                others = [p for p in pts if p[0] != k]
                blocked = (x0_ < plot_x0 + 4 or r.x1 > plot_x1 + 8 or
                           any(r.x0 - 8 < p[2] < r.x1 + 8 and abs(p[3] - off) < 16
                               for p in others) or
                           any(_overlap(r, q) for q in placed))
                if blocked:
                    if value_labels == 'all':
                        self._fail('dotplot %r: the value label %r collides; use '
                                   'value_labels="ends"' % (c, s))
                    continue
                placed.append(r)
                labels_after.append((lx, ly + 0.35 * vsize, s,
                                     'start' if side == 'right' else 'end'))
        for lx, ly, s, anchor in labels_after:
            self._backed_text(lx, ly, s, vsize, vweight, 'primary', anchor)
        box = self._rec('chart', 'dotplot', px, top, px + pw, panel_bottom)
        chart = Chart('dotplot', cats, ser, lab, unit, fmt, box, category_title=category_title,
                      group_title=group_title)
        self.charts.append(chart)
        self._describe(chart)
        return chart

    def lines(self, x_labels, series, x=None, y=None, w=None, h=200, unit='', value_format=None,
              labels=None, y_title=None, x_title=None, legend=True, step=False, zero=True,
              domain=None, notes=None, end_labels=True, markers='auto', category_title=None):
        """A small line (or step) chart over ordered positions, e.g. versions.

        series: {stack key: [value or None per x label]}; None breaks the
        line. 2-unit lines, >= 8-unit markers in the stack's shape, and a
        direct label (value, then name) at each line's last point, moved apart
        with a leader when two would touch. Those end labels name the lines,
        so legend=True draws no legend while they are on ('always' forces
        one). markers='auto' marks every point up to 20 x positions and only
        each line's last point past that (a point with no neighbour is always
        marked - it has no line). zero=True keeps 0 on the axis (and runs it
        below 0 for negative values); zero=False fits the axis to the data;
        domain=(lo, hi) fixes it, to share it across charts, and must hold
        every value. notes: [(index, text)] marks events along the top of the
        plot. h is the plot height.
        """
        xl = [str(v) for v in x_labels]
        n = len(xl)
        if n < 2:
            self._fail('lines needs at least two x positions')
        ser = self._norm_series(series, n, 'lines')
        allv = [v for _, vals in ser for v in vals if v is not None]
        if not allv:
            self._fail('lines: every value is missing')
        if markers not in ('auto', True, False):
            raise ValueError("markers must be 'auto', True or False")
        fmt = self._formatter(value_format, allv, 'lines')
        lab = self._labels(ser, labels)
        if legend is True and end_labels:
            legend = False                      # the end labels already name every line
        px, pw, top, panel_y = self._chart_frame(ser, lab, x, y, w, legend, 'line')
        lo_v, hi_v = min(allv), max(allv)
        if domain is not None:
            if not (isinstance(domain, (tuple, list)) and len(domain) == 2):
                raise ValueError('lines: domain is (lo, hi), not %r' % (domain,))
            lo, hi = domain
            if not hi > lo:
                self._fail('lines: the domain %s-%s runs backwards' % (num(lo), num(hi)))
            if lo > lo_v + 1e-9 or hi < hi_v - 1e-9:
                self._fail('lines: the domain %s-%s leaves out values: they run %s-%s'
                           % (num(lo), num(hi), num(lo_v), num(hi_v)))
            stp = domain_step(lo, hi)
            if stp is None:
                self._fail('lines: the domain %s-%s is not a whole number of 1-2-2.5-5 steps'
                           % (num(lo), num(hi)))
        else:
            lo = min(0, lo_v) if zero else lo_v
            hi = max(0, hi_v) if zero else hi_v
            stp = nice_step((hi - lo) / 4 if hi > lo else (abs(hi) or 1))
            lo = math.floor(lo / stp + 1e-9) * stp
            hi = math.ceil(hi / stp - 1e-9) * stp
            if hi <= lo:
                hi = lo + stp
        yticks = ticks(lo, hi, stp)
        ytexts = self._tick_texts(yticks, stp, lo, hi, 'lines')
        axis_v = 0 if lo <= 0 <= hi else lo
        tsize = TYPE['tick'][0]
        ylab_w = max(text_width(s, tsize) for s in ytexts)
        vsize, vweight = TYPE['value']
        ends = []
        for kk, vals in ser:
            idx = max((i for i, v in enumerate(vals) if v is not None), default=None)
            if idx is not None:
                vt = with_unit(fmt(vals[idx]), unit)
                ew = text_width(vt, vsize, vweight) + 6 + text_width(lab[kk], 12.5)
                ends.append((kk, idx, vals[idx], vt, ew))
        end_w = max(e[4] for e in ends) if (end_labels and ends) else 0
        notes = notes or []
        cur = panel_y + 20
        y_title_base = None
        if y_title:
            y_title_base = cur + 9
            cur += 22
        notes_base = None
        if notes:
            notes_base = cur + 9
            cur += 24
        plot_top = cur + 8
        plot_bottom = plot_top + h
        plot_x0 = _ceil_to(px + 20 + ylab_w + 12, GRID)
        plot_x1 = px + pw - 24 - (end_w + 20 if end_w else 0)
        pwid = plot_x1 - plot_x0
        if pwid < 160:
            self._fail('lines: the end labels leave only %d units for the plot' % pwid)

        def xp(i):
            return plot_x0 + pwid * i / (n - 1)

        def yp(v):
            return plot_bottom - (v - lo) / (hi - lo) * h
        asize = TYPE['axis_title'][0]
        base = plot_bottom + 22
        if x_title:
            self._fit('x-axis title', x_title, plot_x1 - (px + 20), asize)
            base += 22
        panel_bottom = base + 20
        self._panel(px, panel_y, pw, panel_bottom)
        for v, s in zip(yticks, ytexts):
            ty = yp(v)
            self._hline(plot_x0, ty, plot_x1,
                        CHART['axis'] if abs(v - axis_v) < 1e-9 * stp else CHART['grid'])
            self._emit('chart', self._text_el(plot_x0 - 12, ty + 0.35 * tsize, s, tsize, 400,
                                              'secondary', 'sans', 'end'))
        if y_title:
            self._fit('y-axis title', y_title, pw - 40, asize)
            self._emit('chart', self._text_el(px + 20, y_title_base, y_title, asize, 400, 'muted'))
        # x labels, thinned so they never touch; the last one always shows
        lw = max(text_width(s, tsize) for s in xl)
        pitch = pwid / (n - 1)
        every = 1
        while pitch * every < lw + 12:
            every += 1
        shown = list(range(0, n, every))
        if shown[-1] != n - 1:
            if pitch * ((n - 1) - shown[-1]) < lw + 12:
                shown[-1] = n - 1
            else:
                shown.append(n - 1)
        for i in shown:
            self._vline(xp(i), plot_bottom, plot_bottom + 5, CHART['axis'])
            self._emit('chart', self._text_el(xp(i), plot_bottom + 22, xl[i], tsize, 400,
                                              'secondary', 'sans', 'middle'))
        if x_title:
            self._emit('chart', self._text_el(plot_x1, plot_bottom + 44, x_title, asize, 400,
                                              'muted', 'sans', 'end'))
        # notes along the top band, each with a dotted leader down to its point
        nsize = TYPE['note'][0]
        placed = []
        for idx, text in notes:
            if not 0 <= idx < n:
                self._fail('lines: note %r points at x index %s of %d' % (text, idx, n))
            self._fit('note', text, pw - 40, nsize)
            nx = xp(idx)
            nw = text_width(text, nsize)
            if nx - nw / 2 < px + 20:
                anchor, x0_ = 'start', nx - 4
            elif nx + nw / 2 > px + pw - 20:
                anchor, x0_ = 'end', nx - nw + 4
            else:
                anchor, x0_ = 'middle', nx - nw / 2
            r = _Rec('note', text, x0_, notes_base - 10, x0_ + nw, notes_base + 4)
            for q in placed:
                if _overlap(r, q, tol=-6):
                    self._fail('lines: notes %r and %r collide; drop one' % (q.label, text))
            placed.append(r)
            tx = nx - 4 if anchor == 'start' else nx + 4 if anchor == 'end' else nx
            self._emit('chart', self._text_el(tx, notes_base, text, nsize, 400, 'muted', 'sans',
                                              anchor))
            top_v = max((vals[idx] for _, vals in ser if vals[idx] is not None), default=None)
            y_end = yp(top_v) - 9 if top_v is not None else plot_bottom
            if y_end > notes_base + 8:
                self._vline(nx, notes_base + 6, y_end, CHART['axis'], 1, '2 3')
        # the lines, then their markers
        mark_all = markers is True or (markers == 'auto' and n <= LINE_MARKERS_MAX)
        for kk, vals in reversed(ser):
            colour = STACK_COLOR[kk]
            runs, run = [], []
            for i, v in enumerate(vals):
                if v is None:
                    if run:
                        runs.append(run)
                    run = []
                else:
                    run.append(i)
            if run:
                runs.append(run)
            for r_ in runs:
                if len(r_) < 2:
                    continue
                pts_ = [(xp(i), yp(vals[i])) for i in r_]
                if step:
                    dpath = 'M%s,%s' % (num(pts_[0][0]), num(pts_[0][1]))
                    for (_, _), (x2_, y2_) in zip(pts_, pts_[1:]):
                        dpath += 'H%sV%s' % (num(x2_), num(y2_))
                else:
                    dpath = 'M' + 'L'.join('%s,%s' % (num(a), num(b)) for a, b in pts_)
                self._emit('chart', _tag('path', {'d': dpath, 'fill': 'none', 'stroke': colour,
                                                  'stroke-width': 2, 'stroke-linejoin': 'round',
                                                  'stroke-linecap': 'round'}))
            last = max(i for r_ in runs for i in r_)
            for r_ in runs:
                for i in r_:
                    if mark_all or len(r_) == 1 or (markers == 'auto' and i == last):
                        self._emit('chart', _marker(STACK_SHAPE[kk], xp(i), yp(vals[i]), 9,
                                                    colour, CHART['panel']))
        # direct end labels: value then name, nudged apart, leaders when moved
        if end_labels and ends:
            order = sorted(((yp(e[2]), e) for e in ends), key=lambda t_: t_[0])
            targets = [p for p, _ in order]
            ys_ = list(targets)
            for i in range(1, len(ys_)):
                ys_[i] = max(ys_[i], ys_[i - 1] + 18)
            over = ys_[-1] - plot_bottom
            if over > 0:
                ys_ = [v - over for v in ys_]
            for (py, e), ly in zip(order, ys_):
                kk, idx, v, vt, _ = e
                ex = xp(idx)
                lx = plot_x1 + 14
                if abs(ly - py) > 2 or idx != n - 1:
                    self._emit('chart', _tag('path', {
                        'd': 'M%s,%sL%s,%s' % (num(ex + 8), num(py), num(lx - 4), num(ly)),
                        'stroke': CHART['axis'], 'stroke-width': 1, 'fill': 'none'}))
                self._clean('end label', vt)
                self._clean('series label', lab[kk])
                body = ('%s<tspan font-weight="400" fill="%s" font-size="12.5" dx="6">%s</tspan>'
                        % (esc(vt), INK['secondary'], esc(lab[kk])))
                self._emit('chart', _tag('text', {'x': lx, 'y': ly + 0.35 * vsize,
                                                  'font-size': vsize, 'font-weight': vweight,
                                                  'fill': INK['primary']}, body))
        box = self._rec('chart', 'lines', px, top, px + pw, panel_bottom)
        chart = Chart('lines', [(None, s) for s in xl], ser, lab, unit, fmt, box,
                      x_title=x_title, category_title=category_title)
        self.charts.append(chart)
        self._describe(chart)
        return chart

    def _describe(self, chart):
        parts = []
        for i, (g, c) in enumerate(chart.categories):
            vals = ['%s %s' % (chart.labels[k], with_unit(chart.fmt(v[i]), chart.unit))
                    for k, v in chart.series if v[i] is not None]
            if vals:
                parts.append('%s%s: %s' % (g + ' ' if g else '', c, ', '.join(vals)))
        self.note('Data - ' + '; '.join(parts) + '.')

    # ---- checks and output -------------------------------------------------
    def check(self, height=None):
        """Raise LayoutError for margins, collisions, straddles and edge crossings.

        EVERY box is held to the margins, the content top and the footer -
        collide=False only exempts a box from the overlap checks.
        """
        H = height or self._resolve_height()
        limit_y = H - self._footer_reserve() + 0.5
        for r in self._recs:
            if not (r.x1 > r.x0 - 1e-9 and r.y1 > r.y0 - 1e-9):
                self._fail('%s %r has a negative size (x %s-%s, y %s-%s)'
                           % (r.kind, r.label, num(r.x0), num(r.x1), num(r.y0), num(r.y1)))
            if r.x0 < MARGIN - 0.5 or r.x1 > self.width - MARGIN + 0.5:
                self._fail('%s %r leaves the %d-unit side margins (x %s-%s)'
                           % (r.kind, r.label, MARGIN, num(r.x0), num(r.x1)))
            if r.y0 < CONTENT_TOP - 0.5:
                self._fail('%s %r starts above the content top y=%d' % (r.kind, r.label, CONTENT_TOP))
            if r.y1 > limit_y:
                self._fail('%s %r runs into the footer (bottom %s, limit %s)'
                           % (r.kind, r.label, num(r.y1), num(limit_y)))
        solid = [r for r in self._recs if r.kind in _SOLID_KINDS and r.collide]
        for i, a in enumerate(solid):
            for b in solid[i + 1:]:
                if _overlap(a, b):
                    self._fail('%s %r overlaps %s %r' % (a.kind, a.label, b.kind, b.label))
        groups = [r for r in self._recs if r.kind == 'group' and r.collide]
        for g in groups:
            for r in solid:
                if r.owner is g.owner and r.owner is not None:
                    continue
                if _overlap(r, g, tol=0.5) and not _inside(r, g):
                    self._fail('%s %r straddles the border of group %r' % (r.kind, r.label, g.label))
        for i, a in enumerate(groups):
            for b in groups[i + 1:]:
                if _overlap(a, b) and not (_inside(a, b) or _inside(b, a)):
                    self._fail('groups %r and %r partly overlap' % (a.label, b.label))
        for name, pts, box, collide in self._edges:
            for p in pts:
                if not (MARGIN - 0.5 <= p[0] <= self.width - MARGIN + 0.5):
                    self._fail('edge %r leaves the side margins at x=%s' % (name, num(p[0])))
                if not (CONTENT_TOP - 0.5 <= p[1] <= limit_y):
                    self._fail('edge %r leaves the content area at y=%s (content runs %d-%s)'
                               % (name, num(p[1]), CONTENT_TOP, num(limit_y)))
            if not collide:
                continue
            for r in solid:
                if box is not None and r.kind == 'pill' and r.label == box.label and \
                        abs(r.x0 - box.x) < 0.01 and abs(r.y0 - box.y) < 0.01:
                    continue
                for p, q in zip(pts, pts[1:]):
                    if _seg_hits_rect(p, q, r):
                        self._fail('edge %r runs through %s %r' % (name, r.kind, r.label))

    def svg(self):
        """The finished SVG document (a str ending in a newline)."""
        H = self._resolve_height()
        self.check(H)
        p = self.name
        W = self.width
        desc = self.desc or (self.subtitle or self.title)
        if self._notes:
            desc = (desc + ' ' if desc else '') + ' '.join(self._notes)
        out = [
            '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
            'role="img" aria-labelledby="%s-title" aria-describedby="%s-desc">'
            % (W, H, W, H, p, p),
            '<title id="%s-title">%s</title>' % (p, esc(self.title or p)),
            '<desc id="%s-desc">%s</desc>' % (p, esc(desc)),
            '<defs>',
            '<linearGradient id="%s-bg" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>'
            % (p, CARD['top'], CARD['bottom']),
        ]
        hl, hw = EDGE['head_length'], EDGE['head_width']
        for mid in sorted(self._markers):
            colour, start = self._markers[mid]
            if start:
                d = 'M%d,0L0,%sL%d,%dZ' % (hl, num(hw / 2), hl, hw)
                ref = hl - 1
            else:
                d = 'M0,0L%d,%sL0,%dZ' % (hl, num(hw / 2), hw)
                ref = 1
            out.append('<marker id="%s" markerWidth="%d" markerHeight="%d" refX="%d" refY="%s" '
                       'orient="auto" markerUnits="userSpaceOnUse"><path d="%s" fill="%s"/></marker>'
                       % (mid, hl, hw, ref, num(hw / 2), d, colour))
        out.append('</defs>')
        out.append(_tag('rect', {'x': 0.5, 'y': 0.5, 'width': W - 1, 'height': H - 1,
                                 'rx': CARD['rx'], 'fill': 'url(#%s-bg)' % p,
                                 'stroke': CARD['stroke'], 'stroke-width': 1}))
        out.append('<g font-family="%s">' % esc(SANS))
        # header
        if self.title:
            out.append(self._text_el(self.left, TITLE_BASELINE, self.title, *TYPE['title'], 'primary'))
        if self.subtitle:
            out.append(self._text_el(self.left, SUBTITLE_BASELINE, self.subtitle, *TYPE['subtitle'],
                                     'secondary'))
        out.append(_tag('rect', {'x': RULE[0], 'y': RULE[1], 'width': RULE[2], 'height': RULE[3],
                                 'fill': BRAND_RED}))
        if self._logo:
            markup, _ = self._logo.markup(p, self.right, LOGO_CENTER_Y, LOGO_HEIGHT)
            out.append(markup)
        for layer in _LAYERS:
            out.extend(self._layers[layer])
        lines = self._source_lines()
        for i, line in enumerate(lines):
            out.append(self._text_el(self.left, H - FOOTER_INSET - FOOTER_LINE * (len(lines) - 1 - i),
                                     line, *TYPE['footnote'], 'muted'))
        out.append('</g>')
        out.append('</svg>')
        return '\n'.join(s.rstrip() for s in out) + '\n'


# --------------------------------------------------------------------------
# Path builders
# --------------------------------------------------------------------------

def _accent_d(x, y, h, rx, acc):
    """The accent bar inside a rounded box's left edge, following its corners."""
    dy = rx - math.sqrt(max(0.0, rx * rx - (rx - acc) ** 2))
    return ('M%s,%sA%s,%s 0 0 0 %s,%sV%sA%s,%s 0 0 0 %s,%sZ'
            % (num(x + acc), num(y + dy), num(rx), num(rx), num(x), num(y + rx),
               num(y + h - rx), num(rx), num(rx), num(x + acc), num(y + h - dy)))


def _bar_d(x0, y, x1, t, r=4):
    """A bar from the baseline x0 to x1: square at the baseline, rounded at the data end.

    x1 < x0 draws a bar growing LEFT of the baseline (a negative value),
    rounded at its left end.
    """
    if x1 < x0:
        r = min(r, t / 2, x0 - x1)
        return ('M%s,%sH%sA%s,%s 0 0 0 %s,%sV%sA%s,%s 0 0 0 %s,%sH%sZ'
                % (num(x0), num(y), num(x1 + r), num(r), num(r), num(x1), num(y + r),
                   num(y + t - r), num(r), num(r), num(x1 + r), num(y + t), num(x0)))
    r = min(r, t / 2, x1 - x0)
    return ('M%s,%sH%sA%s,%s 0 0 1 %s,%sV%sA%s,%s 0 0 1 %s,%sH%sZ'
            % (num(x0), num(y), num(x1 - r), num(r), num(r), num(x1), num(y + r),
               num(y + t - r), num(r), num(r), num(x1 - r), num(y + t), num(x0)))


def _dedupe(pts):
    out = [pts[0]]
    for p in pts[1:]:
        if math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > 0.01:
            out.append(p)
    return out


def _route(points, route):
    pts = [(float(p[0]), float(p[1])) for p in points]
    if route == 'straight':
        return pts
    if route not in ('elbow', 'hv', 'vh'):
        raise ValueError("route must be 'straight', 'elbow', 'hv' or 'vh'")
    sides = [getattr(p, 'side', None) for p in points]
    if route == 'elbow' and len(pts) == 2:
        (x1, y1), (x2, y2) = pts
        if abs(x1 - x2) < 0.01 or abs(y1 - y2) < 0.01:
            return pts
        s, e = sides
        v_start = s in ('top', 'bottom') if s else abs(y2 - y1) >= abs(x2 - x1)
        v_end = e in ('top', 'bottom') if e else v_start
        if v_start and v_end:
            ym = round((y1 + y2) / 2 * 2) / 2
            return [(x1, y1), (x1, ym), (x2, ym), (x2, y2)]
        if not v_start and not v_end:
            xm = round((x1 + x2) / 2 * 2) / 2
            return [(x1, y1), (xm, y1), (xm, y2), (x2, y2)]
        if v_start:
            return [(x1, y1), (x1, y2), (x2, y2)]
        return [(x1, y1), (x2, y1), (x2, y2)]
    out = [pts[0]]
    vertical = (route == 'vh') or (route == 'elbow' and sides[0] in ('top', 'bottom'))
    for (x2, y2) in pts[1:]:
        x1, y1 = out[-1]
        if abs(x1 - x2) < 0.01 or abs(y1 - y2) < 0.01:
            out.append((x2, y2))
            vertical = abs(x1 - x2) < 0.01
            continue
        if vertical:
            out.append((x1, y2))
        else:
            out.append((x2, y1))
        out.append((x2, y2))
    return out


def _path_d(pts, radius):
    """A polyline with its interior corners rounded by `radius`."""
    d = ['M%s,%s' % (num(pts[0][0]), num(pts[0][1]))]
    for i in range(1, len(pts) - 1):
        (ax, ay), (bx, by), (cx, cy) = pts[i - 1], pts[i], pts[i + 1]
        l1 = math.hypot(bx - ax, by - ay)
        l2 = math.hypot(cx - bx, cy - by)
        cross = (bx - ax) * (cy - by) - (by - ay) * (cx - bx)
        r = min(radius, l1 / 2, l2 / 2)
        if r < 0.5 or abs(cross) < 1e-9:
            d.append('L%s,%s' % (num(bx), num(by)))
            continue
        p1 = (bx - (bx - ax) / l1 * r, by - (by - ay) / l1 * r)
        p2 = (bx + (cx - bx) / l2 * r, by + (cy - by) / l2 * r)
        d.append('L%s,%sQ%s,%s %s,%s' % (num(p1[0]), num(p1[1]), num(bx), num(by),
                                         num(p2[0]), num(p2[1])))
    d.append('L%s,%s' % (num(pts[-1][0]), num(pts[-1][1])))
    return ''.join(d)
