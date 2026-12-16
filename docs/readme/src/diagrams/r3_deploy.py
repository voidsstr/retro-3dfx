"""r3-deploy: deploying a vintage-driver build, and debugging a box that wedged.

One figure for the retro-3dfx README's "Deploying and debugging" section, in two
bands:

* Deploy. Left, the kernel pair (a reboot, supervised): the pre-deploy gate's
  PASS, then one of two installs - a fresh install through retro-agent's
  deploy-3dfx-driver skill, or the in-place swap of deploy-kernel.py with
  --no-reboot - then the binding check (an XPDM display driver is bound by
  ImagePath and InstalledDisplayDrivers, not by its file name), the guarded
  reboot and the on-target tests. Right, Glide and the ICD (no reboot): copy
  the DLLs, sweep every game folder, the OpenGL golden gate.
* Debug, when the box wedges: recover it, read the registry ring and the text
  logs, isolate the chips, record the Glide path with fxscan2 ring, reproduce
  off the box in csim-native, and fix with a bounded wait and a test.

Every label cites the facts it rests on: data/r3-deploy.json, each fact a file,
a line and a verbatim quote in this repository. The build checks every quote
(build.verify_quote), refuses a label showing a number that is not a number of
its cited quotes, and refuses a fact that no label cites.

    python3 docs/readme/src/build.py --only r3_deploy
    python3 docs/readme/src/render.py r3-deploy
"""

import math
import re

from build import DataError, rows_of, verify_quote
from svgkit import TYPE, Figure

DATA = 'r3-deploy'

BAND_X, BAND_W = 32, 936
IN_X, IN_W = 48, 904
BAND_TOP, BAND_PAD, BAND_GAP = 40, 16, 24
LANE_GAP = 16                                    # between the two deploy lanes
NODE_PAD = 16
FORK_GAP = 12
FORK_W = 256                                     # each install route; the pair side by side
NODE_W = (2 * FORK_W + FORK_GAP,                 # 524: the kernel lane, wide for the fork
          IN_W - LANE_GAP - 2 * FORK_W - FORK_GAP - 4 * NODE_PAD)   # 300: the DLL lane
LANE_W = tuple(w + 2 * NODE_PAD for w in NODE_W)  # 556, 332
LANE_X = (IN_X, IN_X + LANE_W[0] + LANE_GAP)     # 48, 620
ROW_GAP = 32                                     # a straight arrow between two rows
FORK_ROW_GAP = 40                                # a row gap an edge turns in
COL_W, COL_GAP = 280, 32                         # three debug columns: 3 * 280 + 2 * 32 = 904

_NUM = re.compile(r'\d+')


class Facts:
    """The rows of data/r3-deploy.json: checked, cited, all drawn."""

    def __init__(self):
        self.rows = {}
        for row in rows_of(DATA, figure=DATA):
            fid = row.get('id')
            if not fid or fid in self.rows:
                raise DataError('%s: fact id %r is missing or repeated' % (DATA, fid))
            if not verify_quote(row):
                raise DataError('%s fact %r: the quote %r is not at %s:%s (within 3 lines)'
                                % (DATA, fid, row['quote'], row['file'], row['line']))
            self.rows[fid] = row
        self.cited = set()

    def __call__(self, text, *ids):
        """`text` (a str or a list of lines), once every fact it cites exists and every
        number in it is a number of one of their quotes."""
        shown = ' '.join(text) if isinstance(text, (list, tuple)) else text
        allowed = set()
        for i in ids:
            if i not in self.rows:
                raise DataError('label %r cites unknown fact %s' % (shown, i))
            allowed.update(_NUM.findall(str(self.rows[i]['quote'])))
            self.cited.add(i)
        for n in _NUM.findall(shown):
            if n not in allowed:
                raise DataError('label %r shows %s, which is not a number of its cited quotes '
                                '(%s)' % (shown, n, ', '.join(ids) or 'none'))
        return list(text) if isinstance(text, (list, tuple)) else text

    def check_all_cited(self):
        unused = sorted(set(self.rows) - self.cited)
        if unused:
            raise DataError('%s holds facts no label cites: %s' % (DATA, ', '.join(unused)))


def _ceil4(v):
    return int(math.ceil(v / 4.0 - 1e-9)) * 4


def need_h(lines):
    """The node height that holds a title and `lines` of detail (Figure.node's
    arithmetic, on the grid, with 4 to spare) - as in r3_tests."""
    tsize, dsize = TYPE['node_title'][0], TYPE['node_detail'][0]
    block = 0.72 * tsize + 20 + 18 * (len(lines) - 1) + 0.22 * dsize
    return _ceil4(block + 16 + 4)


def pad(lines, n):
    """`lines` padded with empty lines to n, so nodes side by side share a title baseline."""
    return list(lines) + [''] * (n - len(lines))


def r3_deploy():
    c = Facts()
    f = Figure(
        'r3-deploy',
        title='Deploying a build, and debugging a wedge',
        subtitle=c('Every route to the box goes through the retro agent; the kernel pair '
                   'needs a reboot, the DLLs none', 'bsod', 'dll_safe'),
        source='Sources: toolchain-3dfx/build/, DEPLOY-143-20260814.md, DEPLOY-191-20260904.md, '
               'tools/v56k/README.md, optimized/, CLAUDE.md, the previous front page; a file, '
               'line and quote per label in docs/readme/src/data/r3-deploy.json.')

    leg = f.legend([('agent', 'Done on the box through the retro agent'),
                    ('vendor', 'The vintage driver and its registry'),
                    ('neutral', 'On the Linux host'),
                    ('hardware', 'A person at the machine')], y=108, kind='node')

    # ---- band A: deploy ---------------------------------------------------------
    gate = (c('tests/predeploy.sh says PASS', 'gate_pass'),
            c(['the kernel pair is a BSOD-at-boot risk:',
               'build freely, deploy only supervised'], 'bsod'))
    fresh = (c('Fresh install', 'fresh'),
             c(['on the in-box driver: the',
                'deploy-3dfx-driver skill,',
                'preflight, backup, verify,',
                'rollback; drvupd.c where',
                'updrv.exe fails'],
               'fresh', 'fresh_skill', 'fresh_backup', 'fresh_steps', 'updrv_fail',
               'drvupd_ok'))
    inplace = (c('Upgrade in place', 'inplace'),
               c(['on this driver already:',
                  'deploy-kernel.py with',
                  '--no-reboot: WFP-safe names,',
                  'md5 checked on the box,',
                  '<name>.v56kprev to roll back'],
                 'inplace', 'dk_usage', 'dk_wfp', 'dk_md5', 'dk_prev'))
    bind = (c('Check the binding', 'binding'),
            c(['XPDM binds the display driver by ImagePath and',
               "each DeviceN's InstalledDisplayDrivers, not by its",
               'file name: deployed is not running'],
              'binding', 'binding_img', 'binding_idd'))
    boot = (c('safe-reboot.py', 'safe_reboot'),
            c(['arms the PXE hold first: a plain REBOOT, like',
               "deploy-kernel.py's own, can re-image the box"],
              'safe_reboot', 'reimage', 'dk_reboot'))
    tgt = (c('run_target_tests.py', 'tgt_usage'),
           c(['after the reboot, on the box: the driver loaded,',
              'its ring alive, the Direct3D goldens met, the ring',
              'clean - the four phases under Testing'],
             'tgt_after', 'tgt_usage'))
    copy = (c('Copy the DLLs', 'icd_copy'),
            c(['a bad DLL just fails to load:',
               'UPLOAD, then copy to system32',
               'and to every game folder that',
               'has its own; tell builds apart',
               'by hash and the retro3dfx',
               'string, never by size'],
              'dll_safe', 'icd_copy', 'icd_hash', 'icd_string'))
    sweep = (c('game_sweep.py', 'sweep'),
             c(['Windows loads a game-local',
                'opengl32, 3dfxgl, glide2x,',
                'glide3x or ddraw before',
                'system32: an install is done',
                'when the sweep is clean'],
               'sweep', 'sweep_dlls', 'sweep_order'))
    glgate = (c('OpenGL golden gate', 'gl_gate'),
              c(["Counter-Strike's de_dust with",
                 "0 green, Quake III's menu and",
                 'q3dm1 at 640, 800 and 1024,',
                 'the timedemos, Unreal',
                 'Tournament starting; it caught',
                 'the 0.3.4d and 0.3.6 ICD',
                 'regressions'],
                'gl_gate', 'gl_more', 'gl_ut', 'gl_caught'))

    nf = max(len(fresh[1]), len(inplace[1]))
    fresh = (fresh[0], pad(fresh[1], nf))
    inplace = (inplace[0], pad(inplace[1], nf))
    h_gate, h_fork = need_h(gate[1]), need_h(fresh[1])
    h_bind, h_boot, h_tgt = need_h(bind[1]), need_h(boot[1]), need_h(tgt[1])
    h_copy, h_sweep, h_gl = need_h(copy[1]), need_h(sweep[1]), need_h(glgate[1])

    top_a = _ceil4(leg.y2 + BAND_GAP)
    lane_top = top_a + BAND_TOP
    y = lane_top + BAND_TOP                                  # first node row in a lane
    ys_k = [y]
    for h, gap in ((h_gate, FORK_ROW_GAP), (h_fork, FORK_ROW_GAP), (h_bind, ROW_GAP),
                   (h_boot, ROW_GAP)):
        ys_k.append(ys_k[-1] + h + gap)
    k_bottom = ys_k[-1] + h_tgt
    ys_u = [y]
    for h in (h_copy, h_sweep):
        ys_u.append(ys_u[-1] + h + ROW_GAP)
    u_bottom = ys_u[-1] + h_gl
    lane_h = max(k_bottom, u_bottom) + NODE_PAD - lane_top
    band_h = BAND_TOP + lane_h + BAND_PAD

    f.group(BAND_X, top_a, BAND_W, band_h, c('Deploy · two lanes', 'bsod', 'dll_safe'))
    f.group(LANE_X[0], lane_top, LANE_W[0], lane_h,
            c('The kernel pair · a reboot, supervised', 'bsod'))
    f.group(LANE_X[1], lane_top, LANE_W[1], lane_h,
            c('Glide and the ICD · no reboot', 'dll_safe', 'icd_copy'))

    kx, ux = LANE_X[0] + NODE_PAD, LANE_X[1] + NODE_PAD
    kw, uw = NODE_W
    n_gate = f.node(kx, ys_k[0], kw, h_gate, gate[0], gate[1], role='neutral')
    n_fresh = f.node(kx, ys_k[1], FORK_W, h_fork, fresh[0], fresh[1], role='agent')
    n_inpl = f.node(kx + FORK_W + FORK_GAP, ys_k[1], FORK_W, h_fork, inplace[0], inplace[1],
                    role='agent')
    n_bind = f.node(kx, ys_k[2], kw, h_bind, bind[0], bind[1], role='vendor')
    n_boot = f.node(kx, ys_k[3], kw, h_boot, boot[0], boot[1], role='agent')
    n_tgt = f.node(kx, ys_k[4], kw, h_tgt, tgt[0], tgt[1], role='agent')
    for n in (n_fresh, n_inpl):                     # the gate forks into the two installs
        f.edge([n_gate.bottom, n.top], route='elbow')
    for n in (n_fresh, n_inpl):                     # and both lead to the binding check
        f.edge([n.bottom, n_bind.top], route='elbow')
    f.edge([n_bind.bottom, n_boot.top])
    f.edge([n_boot.bottom, n_tgt.top])

    n_copy = f.node(ux, ys_u[0], uw, h_copy, copy[0], copy[1], role='agent')
    n_sweep = f.node(ux, ys_u[1], uw, h_sweep, sweep[0], sweep[1], role='agent')
    n_gl = f.node(ux, ys_u[2], uw, h_gl, glgate[0], glgate[1], role='agent')
    f.edge([n_copy.bottom, n_sweep.top])
    f.edge([n_sweep.bottom, n_gl.top])

    # ---- band B: debug ----------------------------------------------------------
    d = [
        (c('Recover the box', 'freeze'),
         c(['a hard freeze kills the NIC:',
            'a person power-cycles it;',
            'the registry ring survives'], 'freeze', 'ring_survives'), 'hardware'),
        (c('Read the ring and logs', 'regread', 'logs'),
         c(["REGREAD Device0's RLog00 to",
            'RLog31, newest (RLogSeq-1)&31,',
            'for STALL and WEDGE-BREAK;',
            'DOWNLOAD C:\\3dfxvs.log and',
            "the ICD's and Glide's logs"],
           'regread', 'ring_where', 'ring_newest', 'ring_signals', 'logs', 'logs_glide',
           'logs_on'), 'agent'),
        (c('Isolate the chips', 'lever_name'),
         c(['the SLI/AA configuration:',
            '0 one chip, 2 two, 5 four;',
            'FX_GLIDE_NUM_CHIPS 1 or 4,',
            'never 2: it froze the board'],
           'lever_name', 'levers', 'numchips2'), 'vendor'),
        (c('fxscan2 ring', 'fxscan_ring'),
         c(['start it before the game: it',
            'records the Glide path that',
            'the registry ring cannot see'],
           'fxscan_ring', 'fxscan_first', 'fxscan_blind'), 'agent'),
        (c('csim-native', 'csim'),
         c(["3dfx's own VSA-100 C model,",
            'built natively on Linux: no',
            'Wine, no hardware'], 'csim', 'csim_linux'), 'neutral'),
        (c('Bound it, test it', 'bound'),
         c(['every wait capped at',
            '2,000,000 spins, inside the',
            '~30 s watchdog; its test in',
            'the same commit'], 'bound', 'watchdog', 'rule'), 'vendor'),
    ]
    n_d = max(len(x[1]) for x in d)
    d = [(t, pad(lines, n_d), role) for t, lines, role in d]
    h_d = need_h(d[0][1])
    top_b = _ceil4(top_a + band_h + BAND_GAP)
    y_b1 = top_b + BAND_TOP
    y_b2 = y_b1 + h_d + FORK_ROW_GAP
    f.group(BAND_X, top_b, BAND_W, y_b2 + h_d + BAND_PAD - top_b,
            c('Debug · when the box wedges', 'freeze'))
    cx = [IN_X + i * (COL_W + COL_GAP) for i in range(3)]
    nodes = []
    for i, (t, lines, role) in enumerate(d):
        x, yy = (cx[i], y_b1) if i < 3 else (cx[i - 3], y_b2)
        nodes.append(f.node(x, yy, COL_W, h_d, t, lines, role=role))
    for a, b in zip(nodes[:2], nodes[1:3]):
        f.edge([a.right, b.left])
    turn = y_b1 + h_d + FORK_ROW_GAP / 2             # the wrap from 3 to 4, in the row gap
    f.edge([nodes[2].bottom, (nodes[2].cx, turn), (nodes[3].cx, turn), nodes[3].top])
    for a, b in zip(nodes[3:5], nodes[4:6]):
        f.edge([a.right, b.left])

    # ---- the screen-reader description --------------------------------------------
    f.note(c('Deploy, in two lanes. The kernel pair needs a reboot and is deployed only '
             'supervised, because a bad one blue-screens at boot: tests/predeploy.sh must say '
             'PASS, then either a fresh install, on the in-box driver, through the '
             'deploy-3dfx-driver skill (preflight, backup, verify, rollback; drvupd.c where '
             'updrv.exe fails), or an upgrade in place with deploy-kernel.py --no-reboot '
             '(WFP-safe names, md5 checked on the box, <name>.v56kprev to roll back). Then '
             "check the binding: XPDM binds the display driver by ImagePath and each DeviceN's "
             'InstalledDisplayDrivers, not by its file name. Then reboot with safe-reboot.py, '
             'which arms the PXE hold first, and run run_target_tests.py on the box.',
             'gate_pass', 'bsod', 'fresh', 'fresh_skill', 'fresh_steps', 'drvupd_ok',
             'dk_usage', 'dk_wfp', 'dk_md5', 'dk_prev', 'binding', 'binding_img',
             'binding_idd', 'safe_reboot', 'tgt_after'))
    f.note(c('Glide and the ICD need no reboot, because a bad DLL just fails to load: copy '
             'the DLLs to system32 and to every game folder that has its own copy, telling '
             'builds apart by hash and the retro3dfx string; run game_sweep.py, because Windows '
             'loads a game-local opengl32, 3dfxgl, glide2x, glide3x or ddraw before system32; '
             'then the OpenGL golden gate. Direct3D and OpenGL share the display driver\u2019s '
             'mode-set and 2D core, so a display-driver change goes through both gates.',
             'dll_safe', 'icd_copy', 'icd_hash', 'icd_string', 'sweep', 'sweep_dlls',
             'sweep_order', 'gl_gate', 'gl_both'))
    f.note(c('Debug, when the box wedges: a person power-cycles it, because a hard freeze '
             'takes the network card with it; read the registry ring RLog00 to RLog31 under '
             'Device0 with REGREAD (newest slot (RLogSeq-1)&31) for STALL and WEDGE-BREAK lines, '
             'and the text logs with DOWNLOAD; isolate the chips with SSTH3_SLI_AA_CONFIGURATION '
             '(0, 2 or 5) and FX_GLIDE_NUM_CHIPS 1 or 4, never 2; start fxscan2 ring before the '
             'game to record the Glide path the registry ring cannot see; reproduce off the box '
             "in csim-native, 3dfx's own VSA-100 C model on Linux; and fix it with a bounded "
             'wait, 2,000,000 spins inside the ~30 s watchdog, and its regression test in the '
             'same commit.',
             'freeze', 'ring_where', 'regread', 'ring_newest', 'ring_signals', 'logs',
             'levers', 'numchips2', 'fxscan_ring', 'fxscan_first', 'fxscan_blind', 'csim',
             'bound', 'watchdog', 'rule'))
    c.check_all_cited()
    return f


FIGURES = [r3_deploy]
