"""r3-hero - the retro-3dfx README's hero: the whole repository on one card.

Two bands, read top to bottom:

  1. the Linux dev host: 3dfx's own H5/Napalm driver source, the Wine build
     (VC6 SP5, MASM 6.15, the W2K DDK) and the two test gates, then the
     deploy into the box under WFP-safe names (3dfxvs.dll -> 3dfxv5d.dll);
  2. the Windows XP SP3 box: what reaches the driver (Direct3D, the desktop
     and DirectDraw, Glide, OpenGL), the user-mode layer (Microsoft's
     runtime, our Glide 2 and 3, the SGL OpenGL ICD), the kernel driver pair
     (the 3dfxv5d.dll display driver and the 3dfxv5m.sys miniport) and the
     two Voodoo 5 boards this stack has run on.

The stack is drawn the conventional way (runtime -> display driver ->
miniport -> board). 3dfx Driver Code/documentation/01-ARCHITECTURE.md has the
finer truth the hero leaves out: Glide and the Direct3D HAL write the chip's
command FIFO themselves, through mappings the kernel side sets up.

EVERY STRING IS DATA. The labels live in data/r3-hero.json, each row with the
file, line and verbatim quote it comes from (and an `also` list where a label
rests on more than one source), all of them files of THIS repository.
Building the figure checks every quote: one within three lines of its `line`
passes; one that has moved further is reported with where it went and still
passes; one that is gone fails the build - the label has lost its source.
The number of vintage bugs drawn ("10 bugs in 3dfx's own code") is also
counted at build time from the headings of section 1 of VINTAGE-FIXES.md, and
the build stops when the two disagree.

    python3 docs/readme/src/build.py --only r3_hero
    python3 docs/readme/src/render.py r3-hero
"""

from __future__ import annotations

import os
import re
import sys

import build
from svgkit import GROUP, Figure

DATA = 'r3-hero'

# ---------------------------------------------------------------------------
# Geometry: two full-width bands, the host above the box.
# ---------------------------------------------------------------------------
LEFT, RIGHT = 32, 968                 # the content area (STYLE.md margins)
PAD = 16                              # group padding
IN_L = LEFT + PAD                     # 48: nodes start here
IN_W = RIGHT - LEFT - 2 * PAD         # 904: and span this much
TOP = 108                             # STYLE.md content top
LABEL_TOP = 40                        # a group's first row starts this far below its top
NODE_H = 72                           # a title and two detail lines
HOST_W, HOST_GAP = 280, 32            # three host nodes: 3 * 280 + 2 * 32 = 904
COL_W, COL_GAP = 208, 24              # four stack columns: 4 * 208 + 3 * 24 = 904
ROW_GAP = 36                          # between two rows of the stack (an unlabelled arrow)
MODE_GAP = 64                         # user mode to kernel mode: the divider and its labels
BAND_GAP = 64                         # host band to box: the deploy edge and its pill

SOURCE = ('Sources: CLAUDE.md, VINTAGE-FIXES.md, V56K-PLAN.md, V56K-SLI-FINDINGS.md, toolchain-3dfx/ and the '
          'driver source itself; the file, line and quote behind every label are in '
          'docs/readme/src/data/r3-hero.json.')


# ---------------------------------------------------------------------------
# Data: load and check every row
# ---------------------------------------------------------------------------

def _normalised(text):
    return ' '.join(str(text).split())


def _check_source(rid, src):
    """Raise DataError unless the quote is still in its file (see the module doc)."""
    if not (src.get('file') and isinstance(src.get('line'), int) and src.get('quote')):
        raise build.DataError('%s row %r: a source needs file, line and quote: %r'
                              % (DATA, rid, src))
    if build.verify_quote(src):
        return
    path = os.path.join(build.REPO, src['file'])
    if not os.path.exists(path):
        raise build.DataError('%s row %r: no file %s' % (DATA, rid, src['file']))
    with open(path, encoding='utf-8', errors='replace') as fh:
        lines = fh.read().split('\n')
    want = _normalised(src['quote'])
    for i in range(len(lines)):
        if want in _normalised(' '.join(lines[i:i + 4])):
            j = i
            while j + 1 < len(lines) and want in _normalised(' '.join(lines[j + 1:j + 5])):
                j += 1                                   # the line the quote starts on
            print('warning: %s row %r: its quote moved from %s:%d to about line %d - '
                  'update docs/readme/src/data/%s.json'
                  % (DATA, rid, src['file'], src['line'], j + 1, DATA), file=sys.stderr)
            return
    raise build.DataError('%s row %r: the quote %r is no longer in %s - re-source the label'
                          % (DATA, rid, src['quote'][:60], src['file']))


def _ledger_bugs():
    """The headings of section 1 ("found in 3dfx's original code, fixed here") of the ledger."""
    path = os.path.join(build.REPO, 'VINTAGE-FIXES.md')
    with open(path, encoding='utf-8', errors='replace') as fh:
        text = fh.read()
    m = re.search(r'^## 1\. .*?$(.*?)^## 2\. ', text, re.S | re.M)
    if not m:
        raise build.DataError('%s: VINTAGE-FIXES.md has no section 1 followed by a section 2'
                              % DATA)
    return re.findall(r'^### 1\.\d+ ', m.group(1), re.M)


def _check_counts(row):
    """A row's `checks`: numbers it draws that must equal a count taken from the repository."""
    checks = row.get('checks') or {}
    for key, want in checks.items():
        if key != 'vintage_bugs':
            raise build.DataError('%s row %r: unknown check %r' % (DATA, row['id'], key))
        have = len(_ledger_bugs())
        if have != want:
            raise build.DataError('%s row %r: section 1 of VINTAGE-FIXES.md has %d bug '
                                  'headings, the figure says %d - update the row'
                                  % (DATA, row['id'], have, want))
        if not re.search(r'(?<!\d)%d(?!\d)' % want, row['text']):
            raise build.DataError('%s row %r: checks %s=%d, but the text does not draw %d'
                                  % (DATA, row['id'], key, want, want))


_CACHE = {}


def rows():
    """{id: row} from data/r3-hero.json, every source of every row checked."""
    if 'rows' not in _CACHE:
        out = {}
        for row in build.rows_of(DATA):
            rid = row.get('id')
            if not rid or rid in out:
                raise build.DataError('%s: every row needs a unique id (%r)' % (DATA, rid))
            if not row.get('text'):
                raise build.DataError('%s row %r has no text' % (DATA, rid))
            for src in [row] + list(row.get('also', [])):
                _check_source(rid, src)
            _check_counts(row)
            out[rid] = row
        _CACHE['rows'] = out
    return _CACHE['rows']


# ---------------------------------------------------------------------------
# Screen-reader text, from the same rows
# ---------------------------------------------------------------------------

def _describe(t):
    """The figure as prose, from the rows it draws (a middle dot reads as a comma)."""
    def s(rid):
        return t(rid).replace(' · ', ', ')

    return (
        '%s. %s. Two bands, top to bottom. '
        'First, the %s: %s (%s; %s), then the %s (%s; %s), then the %s (%s; %s). '
        'An arrow labelled "%s" leads down into the second band, the %s. '
        'In %s, four kinds of program reach the driver: %s (%s; %s), %s (%s; %s), '
        '%s (%s, %s) and %s (%s; %s). Direct3D and the desktop go through the %s '
        '(%s; %s); Glide games call %s (%s); OpenGL games load the %s (%s, renderer '
        'string %s), which %s. '
        'Below a line that marks %s, the runtime - and Glide, by the %s - call the '
        'display driver %s: %s; %s. It calls the miniport %s by %s: %s; %s. '
        'The miniport drives two boards: the %s (%s; %s) and the %s (%s; %s).'
        % (s('title'), s('subtitle'),
           s('group-host'), s('src-title'), s('src-tree'), s('src-archived'),
           s('build-title'), s('build-tools'), s('build-ddk'),
           s('gate-title').lower(), s('gate-before'), s('gate-after'),
           s('deploy'), s('group-box'),
           s('mode-user'),
           s('app-d3d'), s('app-d3d-1'), s('app-d3d-2'),
           s('app-2d'), s('app-2d-1'), s('app-2d-2'),
           s('app-glide'), s('app-glide-1'), s('app-glide-2'),
           s('app-gl'), s('app-gl-1'), s('app-gl-2'),
           s('rt'), s('rt-1'), s('rt-2'),
           s('glide'), s('glide-1'),
           s('icd'), s('icd-1'), s('icd-2'), s('icd-glide'),
           s('mode-kernel'), s('edge-escape'),
           s('disp'), s('disp-role'), s('disp-fixed'),
           s('mini'), s('edge-ioctl'), s('mini-role'), s('mini-clock'),
           s('v55'), s('v55-chips'), s('v55-box'),
           s('v6k'), s('v6k-chips'), s('v6k-box')))


# ---------------------------------------------------------------------------
# The figure
# ---------------------------------------------------------------------------

def r3_hero():
    R = rows()

    def t(rid):
        return R[rid]['text']

    f = Figure('r3-hero', title=t('title'), subtitle=t('subtitle'), source=SOURCE,
               desc=_describe(t))

    def node(x, y, w, rid, details, role):
        return f.node(x, y, w, NODE_H, t(rid), [t(d) for d in details], role=role)

    def down(a, b, x=None, **kw):
        """A vertical arrow from a's bottom into b's top at x (default: a's centre)."""
        x = a.cx if x is None else x
        return f.edge([a.port('bottom', (x - a.x) / a.w), b.port('top', (x - b.x) / b.w)], **kw)

    # ---- band 1: the Linux dev host ----------------------------------------
    host_h = LABEL_TOP + NODE_H + PAD
    f.group(LEFT, TOP, RIGHT - LEFT, host_h, t('group-host'))
    hy = TOP + LABEL_TOP
    hx = [IN_L + i * (HOST_W + HOST_GAP) for i in range(3)]
    src = node(hx[0], hy, HOST_W, 'src-title', ['src-tree', 'src-archived'], 'vintage')
    bld = node(hx[1], hy, HOST_W, 'build-title', ['build-tools', 'build-ddk'], 'neutral')
    gate = node(hx[2], hy, HOST_W, 'gate-title', ['gate-before', 'gate-after'], 'neutral')
    f.connect(src, bld)
    f.connect(bld, gate)

    # ---- band 2: the Windows XP box -----------------------------------------
    box_top = TOP + host_h + BAND_GAP
    y_apps = box_top + LABEL_TOP
    y_user = y_apps + NODE_H + ROW_GAP
    y_disp = y_user + NODE_H + MODE_GAP
    y_mini = y_disp + NODE_H + ROW_GAP
    y_card = y_mini + NODE_H + ROW_GAP
    box_h = y_card + NODE_H + PAD - box_top
    f.group(LEFT, box_top, RIGHT - LEFT, box_h, t('group-box'))

    # the deploy: from the test gates down into the box
    f.edge([gate.bottom, (gate.cx, box_top)], label=t('deploy'))

    cx = [IN_L + i * (COL_W + COL_GAP) for i in range(4)]
    wide = 2 * COL_W + COL_GAP                       # two columns: 440
    d3d = node(cx[0], y_apps, COL_W, 'app-d3d', ['app-d3d-1', 'app-d3d-2'], 'neutral')
    dsk = node(cx[1], y_apps, COL_W, 'app-2d', ['app-2d-1', 'app-2d-2'], 'neutral')
    glg = node(cx[2], y_apps, COL_W, 'app-glide', ['app-glide-1', 'app-glide-2'], 'neutral')
    ogl = node(cx[3], y_apps, COL_W, 'app-gl', ['app-gl-1', 'app-gl-2'], 'neutral')

    rt = node(cx[0], y_user, wide, 'rt', ['rt-1', 'rt-2'], 'neutral')
    glide = node(cx[2], y_user, COL_W, 'glide', ['glide-1', 'glide-2'], 'vintage')
    icd = node(cx[3], y_user, COL_W, 'icd', ['icd-1', 'icd-2'], 'vintage')

    down(d3d, rt)
    down(dsk, rt)
    down(glg, glide)
    down(ogl, icd)
    f.edge([icd.left, glide.right])                 # the ICD draws through Glide 3

    # user mode above, kernel mode below
    y_div = y_user + NODE_H + MODE_GAP // 2
    f.divider(IN_L, y_div, IN_L + IN_W, colour=GROUP['stroke'])   # the group border's grey
    for text, base in ((t('mode-user'), y_div - 8), (t('mode-kernel'), y_div + 18)):
        f.text(IN_L, base, text, size=12, weight=700, ink='group', letter_spacing=1.2,
               upper=True, max_width=200)

    disp = node(IN_L, y_disp, IN_W, 'disp', ['disp-role', 'disp-fixed'], 'vintage')
    mini = node(IN_L, y_mini, IN_W, 'mini', ['mini-role', 'mini-clock'], 'vintage')
    down(rt, disp)
    down(glide, disp, label=t('edge-escape'))
    down(disp, mini, label=t('edge-ioctl'))

    v55 = node(cx[0], y_card, wide, 'v55', ['v55-chips', 'v55-box'], 'hardware')
    v6k = node(cx[2], y_card, wide, 'v6k', ['v6k-chips', 'v6k-box'], 'hardware')
    down(mini, v55, x=v55.cx)
    down(mini, v6k, x=v6k.cx)
    return f


FIGURES = [r3_hero]
