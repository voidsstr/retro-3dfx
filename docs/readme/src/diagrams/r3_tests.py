"""r3-tests: how a vintage-driver build is tested - on the dev host, then on the card.

One figure for the retro-3dfx README:

* r3-tests - before deploy, on the dev host: `tests/predeploy.sh` (the source
  invariants, then the built artifact, which ends in the machine-code guard)
  and, beside it, `tests/run_native.sh` - drawn OUTSIDE the gate, because
  predeploy.sh runs only the two scripts it names (lines 17 and 19) whatever the
  prose docs say. Its exit 0 leads to the deploy and the reboot; then, on the
  box through the retro agent, `tests/run_target_tests.py` (four phases, the
  third fed by the windowed d3dlab lab and its pixel goldens) and, beside it,
  the OpenGL golden gate (Counter-Strike 1.6 and Quake III). Below it all, the
  rule that grows the suite: a fix verified on hardware gets its regression test
  in the same commit.

Every label cites the facts it rests on: data/r3-tests.json, each fact a file,
a line and a verbatim quote in this repository. Building the figure checks every
quote against its file (build.verify_quote), refuses a label showing a number
that is not a number of one of its cited quotes - or the count of a group of
rows it cites ('#golden_mode': one row per golden, each checked at its own
line) - and refuses a fact that no label cites. Step ordinals ("1 ·") are the
figure's reading order (for the four phases, the numbered list in
run_target_tests.py's docstring) and are not cited.

Node details are explicit lines, balanced by hand; the kit still measures every
line and refuses one that does not fit.

    python3 docs/readme/src/build.py --only r3_tests
    python3 docs/readme/src/render.py r3-tests
"""

import math
import re

from build import DataError, rows_of, verify_quote
from svgkit import Figure, columns, TYPE

DATA = 'r3-tests'

# The band geometry of the sibling repository's test figures: full-width dashed
# groups, their nodes 16 inside, three 280-wide columns 32 apart.
BAND_X, BAND_W = 32, 936
IN_X, IN_W = 48, 904
COLS = columns(3, 32, IN_X, IN_W)          # [(48, 280), (360, 280), (672, 280)]
PAIR_W = COLS[1][0] + COLS[1][1] - IN_X    # columns 1 and 2 together: 592
BAND_TOP, BAND_PAD, BAND_GAP = 40, 16, 24
ROW_GAP = 32                               # a straight arrow between two rows
TURN_GAP = 40                              # a row gap an edge turns in
DEPLOY_GAP = 48                            # between the bands, for the deploy edge


# ---------------------------------------------------------------------------
# Facts: every label passes through c()
# ---------------------------------------------------------------------------

_NUM = re.compile(r'\d+')


class Facts:
    """The figure's rows of data/r3-tests.json: checked, cited, all drawn."""

    def __init__(self, figure):
        self.figure = figure
        rows = rows_of(DATA, figure=figure)
        if not rows:
            raise DataError('%s: no rows for figure %r' % (DATA, figure))
        self.rows, self.groups = {}, {}
        for row in rows:
            fid = row.get('id')
            if not fid or fid in self.rows:
                raise DataError('%s: fact id %r is missing or repeated' % (DATA, fid))
            if not verify_quote(row):
                raise DataError('%s fact %r: the quote %r is not at %s:%s (within 3 lines)'
                                % (DATA, fid, row['quote'], row['file'], row['line']))
            self.rows[fid] = row
            if row.get('group'):
                self.groups.setdefault(row['group'], []).append(fid)
        self.cited = set()

    def __call__(self, text, *ids):
        """`text` (a str or a list of lines), once every fact it cites exists and every
        number in it is a number of one of their quotes, or the count of a cited group."""
        shown = ' '.join(text) if isinstance(text, (list, tuple)) else text
        allowed, cite = set(), set()
        for i in ids:
            if i.startswith('#'):
                members = self.groups.get(i[1:])
                if not members:
                    raise DataError('label %r cites the empty or unknown group %s (figure %s)'
                                    % (shown, i, self.figure))
                allowed.add(str(len(members)))
                cite.update(members)
            elif i in self.rows:
                allowed.update(_NUM.findall(str(self.rows[i]['quote'])))
                cite.add(i)
            else:
                raise DataError('label %r cites unknown fact %s (figure %s)'
                                % (shown, i, self.figure))
        for number in _NUM.findall(shown):
            if number not in allowed:
                raise DataError('label %r shows %s, which is not a number of its cited quotes '
                                'or counts (%s)' % (shown, number, ', '.join(ids) or 'none'))
        self.cited.update(cite)
        return list(text) if isinstance(text, (list, tuple)) else text

    def check_all_cited(self):
        unused = sorted(set(self.rows) - self.cited)
        if unused:
            raise DataError('%s holds %s facts no label cites: %s - cite them or delete them'
                            % (DATA, self.figure, ', '.join(unused)))


# ---------------------------------------------------------------------------
# Layout helpers
# ---------------------------------------------------------------------------

def _ceil4(v):
    return int(math.ceil(v / 4.0 - 1e-9)) * 4


def need_h(lines):
    """The node height that holds a title and `lines` of detail (Figure.node's
    arithmetic: the title's cap top to the last line's descent, plus 16, on the
    grid - and 4 more so no box is tight)."""
    tsize, dsize = TYPE['node_title'][0], TYPE['node_detail'][0]
    block = 0.72 * tsize + 20 + 18 * (len(lines) - 1) + 0.22 * dsize
    return _ceil4(block + 16 + 4)


def card(f, x, y, w, h, role, title, lines, align='left'):
    return f.node(x, y, w, h, title, list(lines), role=role, align=align)


def band(f, top, h, label):
    return f.group(BAND_X, top, BAND_W, h, label)


def down(f, x, y0, y1, **kw):
    """A vertical arrow at x from y0 down to y1."""
    return f.edge([(x, y0), (x, y1)], **kw)


# ---------------------------------------------------------------------------
# The figure
# ---------------------------------------------------------------------------

def r3_tests():
    c = Facts('r3-tests')
    f = Figure('r3-tests',
               title=c('How a vintage-driver build is tested'),
               subtitle=c('Rebuilt binaries pass the host gate before reaching a box; then '
                          'D3D and OpenGL are checked', 'gate_before', 'gate_refuses',
                          'tgt_after', 'gl_shared'),
               source='Source: the scripts, the d3dlab lab and the goldens in tests/, '
                      'tests/README.md, optimized/README.md and DEPLOY-143-20260814.md; every '
                      'label cites a file, a line and a verbatim quote in '
                      'docs/readme/src/data/r3-tests.json.')

    leg = f.legend(['vendor', 'agent', 'neutral'], y=108, kind='node')

    # ---- band A: before deploy, on the dev host ---------------------------------
    run_a = (c('bash tests/predeploy.sh', 'gate_before'),
             c(['the pre-deploy gate: the two checks below, in order;',
                'any FAIL means do NOT deploy',
                '112 PASS / 0 FAIL before the 2026-08-14 deploy to .143'],
               'gate_src', 'gate_art', 'gate_fail', 'gate_112', 'deploy143_title'))
    run_n = (c('bash tests/run_native.sh', 'nat_host'),
             c(['not called by predeploy.sh; no',
                'compiler is a FAIL, not a skip;',
                'the retro-agent suite runs it too'],
               'gate_src', 'gate_art', 'gate_end', 'nat_nocc', 'nat_sibling'))
    src = (c('Source invariants', 'src_verified'),
           c(['89 checks: each fix verified on',
              'hardware is still in the source,',
              'and every fixed file is identical',
              'in the repo and Wine build trees'],
             'src_89', 'src_verified', 'src_sync', 'src_sync_why', 'src_wine_tree') + [''])
    # (the empty line levels this card's title with its two five-line neighbours)
    art = (c('Built artifact', 'art_dll'),
           c(['3dfxvs.dll holds each fix marker',
              'and no old @50M/@100M one;',
              'no stale .obj for a fixed source;',
              'objdump finds both 0x1000008E',
              'fixes in the linked machine code'],
             'art_dll', 'art_markers', 'art_no50', 'art_no100', 'art_objs', 'art_newer',
             'art_stale', 'art_codegen', 'cg_what', 'cg_code', 'cg_objdump'))
    nat = (c('Native logic tests', 'nat_host'),
           c(['15 munit tests check three fixes\'',
              "arithmetic on the host - glide2's",
              'shutdown spins, D3D mip offsets,',
              'ICD texture-heap alignment - and',
              'two pin the old buggy value too'],
             '#native_test', 'nat_host', 'nat_glide2', 'nat_mip', 'nat_texheap', 'nat_both'))

    rh_a = max(need_h(run_a[1]), need_h(run_n[1]))
    sh_a = max(need_h(src[1]), need_h(art[1]), need_h(nat[1]))
    top_a = _ceil4(leg.y2 + BAND_GAP)
    y_a1 = top_a + BAND_TOP
    y_a2 = y_a1 + rh_a + ROW_GAP
    ga = band(f, top_a, BAND_TOP + rh_a + ROW_GAP + sh_a + BAND_PAD,
              c('Before deploy · on the dev host, no hardware', 'gate_before', 'nat_host'))
    ra = card(f, IN_X, y_a1, PAIR_W, rh_a, 'neutral', run_a[0], run_a[1], align='center')
    rn = card(f, COLS[2][0], y_a1, COLS[2][1], rh_a, 'neutral', run_n[0], run_n[1],
              align='center')
    n1 = card(f, COLS[0][0], y_a2, COLS[0][1], sh_a, 'vendor', '1 · ' + src[0], src[1])
    n2 = card(f, COLS[1][0], y_a2, COLS[1][1], sh_a, 'vendor', '2 · ' + art[0], art[1])
    nn = card(f, COLS[2][0], y_a2, COLS[2][1], sh_a, 'vendor', nat[0], nat[1])
    down(f, n1.cx, ra.y2, n1.y)
    f.edge([n1.right, n2.left])
    down(f, nn.cx, rn.y2, nn.y)

    # ---- band B: after deploy + reboot, on the box --------------------------------
    run_b = (c('python3 tests/run_target_tests.py', 'tgt_usage'),
             c(['by default on .143, where the goldens were measured on a Voodoo 5 5500;',
                'through the retro agent, about 2 min, on a fresh boot;',
                'exit 1 on any FAIL'],
               'tgt_host', 'gold_measured', 'tgt_agent', 'tgt_2min', 'lab_fresh', 'tgt_exit'))
    run_g = (c('OpenGL golden gate', 'gl_session'),
             c(['D3D and GL share the mode-set',
                'and 2D core; frames come from',
                'the game or ICD, never GDI'],
               'gl_shared', 'gl_own_shot', 'gl_gloop'))
    ph = [
        (c('Driver loaded', 'ph1'),
         c(['the desktop at full resolution,',
            'not the VGA fallback, and',
            '3dfxv5d.dll present'],
           'ph1', 'ph1_vga')),
        (c('Ring alive', 'ph2'),
         c(['a positive control: the',
            "display driver's registry",
            'ring answers (RLogSeq)'],
           'ph2')),
        (c('D3D matrix', 'ph3'),
         c(["each d3dlab mode's mean",
            'RGB must sit within ±12',
            'per channel of its golden'],
           'ph3', 'gold_tol', 'gold_tol_pm', 'gold_cmp')),
        (c('Ring clean', 'ph4'),
         c(['no DP2-ERR or WEDGE-BREAK',
            'line in the registry ring once',
            'the lab has run'],
           'ph4', 'ph4_strings')),
    ]
    lab = (c('d3dlab.exe', 'lab_what'),
           c(['one D3D8 texture/stage setup',
              'per run, 5 s, in a window, so a',
              'GDI screenshot of it is truthful;',
              'by default 7 of its 15 modes'],
             'lab_what', 'lab_one', 'lab_5s', 'lab_truthful', 'lab_shot', 'lab_curated',
             'lab_all', '#curated_mode', '#golden_mode'))
    gold = (c('d3dlab_golden.json', 'gold_measured', 'ph3'),
            c(['a mean RGB per mode for the',
               'crop (60,60)-(460,400), measured',
               'on .143, 2026-07-21; the pattern',
               'of misses names the regression'],
              'gold_crop', 'gold_measured', 'gold_sig_mip', 'gold_sig_combine',
              'gold_sig_fvf', 'gold_sig_dxt1'))
    gl = [
        (c('Counter-Strike 1.6', 'gl_cs16'),
         c(["de_dust via the ICD's fbdump:",
            'no green pixels; gloop.py cs',
            'automates this one'],
           'gl_cs', 'gl_gloop', 'gl_td')),
        (c('Quake III', 'gl_q3'),
         c(['menu text red; q3dm1 at 640,',
            '800 and 1024 at the right',
            'resolution in the ICD log'],
           'gl_cs', 'gl_q3')),
        (c('Timedemos + UT', 'gl_td'),
         c(['Q3 and Q2 fps against the',
            'baseline; UT starts with 0',
            'criticals. The gate caught the',
            '0.3.4d and 0.3.6 ICD regressions'],
           'gl_q3', 'gl_td', 'gl_caught', 'icd_ledger')),
    ]

    rh_b = max(need_h(run_b[1]), need_h(run_g[1]))
    h_r2 = max(need_h(ph[0][1]), need_h(ph[1][1]), need_h(gl[0][1]))
    h_r3 = max(need_h(ph[2][1]), need_h(ph[3][1]), need_h(gl[1][1]))
    h_r4 = max(need_h(lab[1]), need_h(gold[1]), need_h(gl[2][1]))
    top_b = ga.y2 + DEPLOY_GAP
    y_b1 = top_b + BAND_TOP
    y_b2 = y_b1 + rh_b + ROW_GAP
    y_b3 = y_b2 + h_r2 + TURN_GAP
    y_b4 = y_b3 + h_r3 + TURN_GAP
    gb = band(f, top_b, y_b4 + h_r4 + BAND_PAD - top_b,
              c('After deploy + reboot · on the box', 'tgt_after', 'deploy_reboot'))
    rb = card(f, IN_X, y_b1, PAIR_W, rh_b, 'neutral', run_b[0], run_b[1], align='center')
    rg = card(f, COLS[2][0], y_b1, COLS[2][1], rh_b, 'neutral', run_g[0], run_g[1],
              align='center')
    p1 = card(f, COLS[0][0], y_b2, COLS[0][1], h_r2, 'agent', '1 · ' + ph[0][0], ph[0][1])
    p2 = card(f, COLS[1][0], y_b2, COLS[1][1], h_r2, 'agent', '2 · ' + ph[1][0], ph[1][1])
    p3 = card(f, COLS[0][0], y_b3, COLS[0][1], h_r3, 'agent', '3 · ' + ph[2][0], ph[2][1])
    p4 = card(f, COLS[1][0], y_b3, COLS[1][1], h_r3, 'agent', '4 · ' + ph[3][0], ph[3][1])
    nl = card(f, COLS[0][0], y_b4, COLS[0][1], h_r4, 'neutral', lab[0], lab[1])
    ng = card(f, COLS[1][0], y_b4, COLS[1][1], h_r4, 'neutral', gold[0], gold[1])
    g1 = card(f, COLS[2][0], y_b2, COLS[2][1], h_r2, 'neutral', gl[0][0], gl[0][1])
    g2 = card(f, COLS[2][0], y_b3, COLS[2][1], h_r3, 'neutral', gl[1][0], gl[1][1])
    g3 = card(f, COLS[2][0], y_b4, COLS[2][1], h_r4, 'neutral', gl[2][0], gl[2][1])

    # the deploy: predeploy's exit 0, then the box reboots into the new driver
    f.edge([n2.bottom, (n2.cx, rb.y)],
           label=c('exit 0: deploy, then reboot', 'gate_112', 'gate_pass', 'deploy_box',
                   'deploy_reboot'),
           label_at=(n2.cx, ga.y2 + DEPLOY_GAP / 2))       # in the gap, clear of both bands
    down(f, p1.cx, rb.y2, p1.y)
    f.edge([p1.right, p2.left])
    turn = p2.y2 + TURN_GAP / 2                      # the wrap from 2 to 3, in the row gap
    f.edge([p2.bottom, (p2.cx, turn), (p3.cx, turn), p3.top])
    f.edge([p3.right, p4.left])
    lx = p3.port('bottom', 0.3).x                    # the lab feeds 3, straight up
    f.edge([(lx, nl.y), (lx, p3.y2)])
    feed = p3.y2 + TURN_GAP / 2                      # the goldens feed 3 too
    gx = p3.port('bottom', 0.78).x
    f.edge([ng.port('top', 0.22), (ng.port('top', 0.22).x, feed), (gx, feed), (gx, p3.y2)])
    down(f, g1.cx, rg.y2, g1.y)
    down(f, g2.cx, g1.y2, g2.y)
    down(f, g3.cx, g2.y2, g3.y)

    # ---- the rule that grows the suite -------------------------------------------
    rule = (c('A fix verified on hardware gets its regression test in the same commit',
              'rule'),
            c(['a source assertion, a binary marker, a native logic test or a d3dlab mode '
               '+ golden -', 'whichever layers apply; a fix without one is not done'],
              'rule_layers', 'rule_done'))
    y_rule = gb.y2 + BAND_GAP
    card(f, BAND_X, y_rule, BAND_W, need_h(rule[1]), 'neutral', rule[0], rule[1],
         align='center')

    f.note(c('Before deploy, on the dev host with no hardware: bash tests/predeploy.sh, the '
             'pre-deploy gate, runs two checks in order, and any failure means do not deploy. '
             'First the source invariants: 89 checks that each fix verified on hardware is '
             'still in the source, and that every fixed file is identical in the repository '
             'tree and the Wine build tree. Then the built artifact: 3dfxvs.dll must hold every '
             'fix marker and none of the old @50M/@100M ones, no fixed source may be newer '
             'than its object file, and objdump must find both 0x1000008E fixes in the linked '
             'machine code. The gate passed 112 checks with 0 failures before the 2026-08-14 deploy to '
             '.143. Beside it, bash tests/run_native.sh, which predeploy.sh does not call: 15 '
             "munit tests check three fixes' arithmetic on the host - the glide2 shutdown "
             'spins, the D3D mip-download offsets and the ICD texture-heap alignment - and two '
             'of them also pin the old buggy value; a missing compiler is a failure, not a skip, '
             'and the retro-agent suite runs them too.',
             'gate_before', 'gate_src', 'gate_art', 'gate_fail', 'src_89', 'src_verified',
             'src_sync', 'src_wine_tree', 'art_dll', 'art_markers', 'art_no50', 'art_no100',
             'art_objs', 'cg_what', 'cg_code', 'cg_objdump', 'gate_112', 'deploy143_title',
             'gate_end', '#native_test', 'nat_host', 'nat_glide2', 'nat_mip', 'nat_texheap',
             'nat_both', 'nat_nocc', 'nat_sibling'))
    f.note(c('Exit 0: deploy, then reboot. After the reboot, on the box through the retro '
             'agent, python3 tests/run_target_tests.py runs four phases on the box it is given '
             '(.143 by default, where the goldens were measured on its Voodoo 5 5500), in '
             'about 2 minutes on a fresh boot, and exits 1 on any failure: 1, the '
             'driver is loaded - the desktop at full resolution, not the VGA fallback, and '
             "3dfxv5d.dll present; 2, the display driver's registry ring answers; 3, the D3D "
             "matrix - each d3dlab mode's mean RGB must sit within 12 per channel of its golden; "
             '4, no DP2-ERR or WEDGE-BREAK line in the ring once the lab has run. d3dlab.exe '
             'draws one D3D8 texture/stage setup per run for 5 seconds in a window, so a GDI '
             'screenshot of it is truthful; by default the suite runs 7 of its 15 modes. '
             'd3dlab_golden.json holds a mean RGB per mode for the crop (60,60)-(460,400), '
             'measured on .143 on 2026-07-21, and the pattern of misses names the regression.',
             'gate_112', 'gate_pass', 'deploy_box', 'deploy_reboot', 'tgt_after', 'tgt_agent',
             'tgt_usage', 'tgt_host', 'gold_measured', 'tgt_2min', 'lab_fresh', 'tgt_exit',
             'ph1', 'ph1_vga', 'ph2', 'ph3', 'gold_tol', 'gold_tol_pm', 'gold_cmp', 'ph4',
             'ph4_strings', 'lab_what', 'lab_one', 'lab_5s', 'lab_truthful', 'lab_shot',
             'lab_curated', 'lab_all', '#curated_mode', '#golden_mode', 'gold_crop',
             'gold_sig_mip', 'gold_sig_combine', 'gold_sig_fvf', 'gold_sig_dxt1'))
    f.note(c('Beside it, the OpenGL golden gate, because D3D and GL share the mode-set and 2D '
             'core; its frames come from the game or the ICD, never from a GDI capture. '
             "Counter-Strike 1.6's de_dust through the ICD's fbdump must show no green pixels "
             "(gloop.py cs automates this one); Quake III's menu text must be red and q3dm1 "
             'must render at 640, 800 and 1024 with the right resolution in the ICD log; the '
             'Q3 and Q2 timedemos are held against the baseline, and UT must start with 0 '
             'criticals. The gate caught the 0.3.4d and 0.3.6 ICD regressions. A fix verified on '
             'hardware gets its regression test in the same commit - a source assertion, a '
             'binary marker, a native logic test or a d3dlab mode and golden, whichever layers '
             'apply - and a fix without one is not done.',
             'gl_session', 'gl_shared', 'gl_own_shot', 'gl_cs16', 'gl_cs', 'gl_gloop', 'gl_q3',
             'gl_td', 'gl_caught', 'icd_ledger', 'rule', 'rule_layers', 'rule_done'))
    c.check_all_cited()
    return f


FIGURES = [r3_tests]
