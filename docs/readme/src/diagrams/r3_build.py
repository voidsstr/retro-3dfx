"""r3-build: how 3dfx's H5 driver source becomes an XP driver package, on Linux.

For the retro-3dfx README's build section. One Linux host does everything:
setup-toolchain.sh assembles the year-2000 Windows tools (VC6 SP5, MASM 6.15,
the W2K DDK, the XP SP1 DDK's DirectX 8 headers) inside a Wine prefix; every
edit to the committed source is copied into the build tree C:\\3dfx; three
build scripts and, for the ICD, a bare nmake make the five binaries;
package_driver.sh packages them in dist\\, adding copies of the kernel pair
under names XP's Windows File Protection leaves alone; the package goes to a
Windows XP box. The Voodoo 3 names (3dfxv3d.dll, 3dfxv3m.sys) come from the
separate dist\\3dfx-voodoo3-wfp-*\\ packages, never from package_driver.sh.

Containment carries the "runs on" story: the Wine prefix sits inside the
Linux host, and C:\\3dfxtools and C:\\3dfx sit inside the prefix. The five
binaries keep one column each from the build to the package, so a built file
sits straight above the name it ships under: the built row says what each
file is and which script makes it, the package row what it ships as and why.

Every fact drawn is a row of data/r3-build.json (file, line, verbatim quote).
Each quote is checked with verify_quote when the figure is built, every
number printed comes from a row's 'value', and a row no node draws fails the
build - so the figure cannot drift from the files it cites.

    python3 docs/readme/src/build.py --only r3_build
    python3 docs/readme/src/render.py r3-build
"""

import math

from build import DataError, rows_of, verify_quote
from svgkit import PILL, TYPE, Figure, text_width

NAME = 'r3-build'
DATA = 'r3-build'

# Geometry. The Linux host group spans the card; the Wine prefix group sits
# inside it, and the five binary columns share one grid (inside the prefix
# for the built files, below it for the package) so each built file sits
# straight above the file it ships as.
HOST_X, HOST_W = 32, 936
WINE_X, WINE_W = 48, 904
COL_X, COL_W = 64, 872            # the five-column grid, also the bar's width
LEFT_W = 432                      # setup-toolchain.sh and C:\3dfxtools
RIGHT_X, RIGHT_W = 528, 408       # the repo tree and C:\3dfx
GROUP_TOP = 40                    # group top to its first node (label row)
GROUP_PAD = 16
INTO_WINE = 48                    # setup / repo row to the Wine group (room for a label)
BUS = 56                          # C:\3dfxtools and C:\3dfx to the built row
STEP = 32                         # built row -> package_driver.sh -> package row


def up4(v):
    """v rounded UP to the kit's 4-unit grid."""
    return int(math.ceil(v / 4 - 1e-9)) * 4


def pill_width(label):
    """The width of an edge-label pill, as the kit sizes it."""
    return math.ceil(text_width(label, *TYPE['edge_label']) + 2 * PILL['pad'])


class Facts:
    """The data rows by id: checked against their files, and every one drawn."""

    def __init__(self, name):
        rows = rows_of(name)
        bad = [r for r in rows if not verify_quote(r)]
        if bad:
            raise DataError('%s: %d quote(s) no longer at their line: %s' % (
                name, len(bad), '; '.join('%s (%s:%s)' % (r['id'], r['file'], r['line'])
                                          for r in bad)))
        self.rows = {r['id']: r for r in rows}
        if len(self.rows) != len(rows):
            raise DataError('%s: duplicate row ids' % name)
        self.used = set()

    def cite(self, *ids):
        """Mark rows as drawn (a fact on the figure rests on them)."""
        for i in ids:
            if i not in self.rows:
                raise DataError('%s: no row %r' % (DATA, i))
            self.used.add(i)

    def v(self, i):
        """The number a row carries, as the figure prints it."""
        self.cite(i)
        value = self.rows[i].get('value')
        if value is None:
            raise DataError('%s: row %r carries no value' % (DATA, i))
        return str(value)

    def check_all_drawn(self):
        unused = sorted(set(self.rows) - self.used)
        if unused:
            raise DataError('%s: rows no node draws (draw them or delete them): %s'
                            % (DATA, ', '.join(unused)))


def r3_build():
    F = Facts(DATA)
    F.cite('linux_wine', 'no_sudo', 'ddk_build')
    subtitle = ('Wine runs VC6 SP5, MASM %s and the W2K DDK on one Linux host, with no sudo'
                % F.v('masm'))
    f = Figure(NAME, title="Building 3dfx's driver source on Linux", subtitle=subtitle,
               desc='How the vintage driver is built. %s.' % subtitle,
               source='Sources: toolchain-3dfx/ (README.md, build/*.sh, package_driver.sh and '
                      'the dist/ package), CLAUDE.md and tests/; every fact with its file and '
                      'line in docs/readme/src/data/r3-build.json.')

    f.legend([('neutral', 'Linux, Wine and the build tools'),
              ('vendor', "3dfx's H5 source and the binaries built from it"),
              ('hardware', 'The Windows XP box')], y=108, kind='node')

    # ---- the Linux host: everything below happens on it ------------------
    host_y = f.next_y()
    l1_y = host_y + GROUP_TOP
    F.cite('setup_rebuilds', 'setup_archived')
    setup = f.node(COL_X, l1_y, LEFT_W, 72, 'setup-toolchain.sh',
                   ['Wine, VC6, MASM and the DDKs,', 'rebuilt from archived downloads'],
                   role='neutral')
    F.cite('repo_truth', 'repo_path')
    repo = f.node(RIGHT_X, l1_y, RIGHT_W, 72, 'Repo tree · 3dfx Driver Code/',
                  ["3dfx's H5 source, committed:", 'the source of truth'], role='vendor')

    # ---- the Wine prefix: drive C: holds the tools and the build tree ----
    wine_y = setup.y2 + INTO_WINE
    w1_y = wine_y + GROUP_TOP
    F.cite('devtools', 'xpddk_sp1', 'xpddk_headers', 'xpddk_dx8')
    tools = f.node(COL_X, w1_y, LEFT_W, 72, 'C:\\3dfxtools',
                   ['VC6 SP5 (cl %s) · MASM %s' % (F.v('vc6_cl'), F.v('masm')),
                    'W2K DDK build.exe · XP SP1 DDK DX8 headers'], role='neutral')
    F.cite('prefix_copy', 'build_tree', 'sync_check', 'sync_gate')
    tree = f.node(RIGHT_X, w1_y, RIGHT_W, 72, 'C:\\3dfx · the build tree',
                  ['a space-free copy that Wine compiles;', 'fixed files must match the repo tree'],
                  role='vendor')

    # The five built files: what each one is, and what builds it (build-w2k.sh
    # makes both kernel binaries; the SGL ICD has no script, nmake builds it).
    out_y = tools.y2 + BUS
    cols = f.columns(5, gap=12, x=COL_X, w=COL_W)
    F.cite('pair_what', 'display_out', 'miniport_out', 'glide3_what', 'glide2_what', 'icd_out',
           'icd_sgl')
    built_spec = [
        ('3dfxvs.dll', ['display driver', 'build-w2k.sh']),
        ('3dfxvsm.sys', ['video miniport', 'build-w2k.sh']),
        ('glide3x.dll', ['Glide 3 runtime', 'build-glide3x.sh']),
        ('glide2x.dll', ['Glide 2 runtime', 'build-glide2x.sh']),
        ('opengl.dll', ['SGL OpenGL ICD', 'nmake, no script']),
    ]
    built = [f.node(x, out_y, w, 72, t, d, role='vendor')
             for (x, w), (t, d) in zip(cols, built_spec)]
    wine = f.group(WINE_X, wine_y, WINE_W, built[0].y2 + GROUP_PAD - wine_y,
                   'Wine %s (wow64) prefix' % F.v('wine'))

    # ---- package_driver.sh: copy, rename, package ------------------------
    F.cite('pkg_assemble', 'pkg_no_rebuild', 'pkg_output', 'pkg_infs', 'pkg_updrv',
           'pkg_install', 'pkg_validate')
    bar = f.node(COL_X, wine.y2 + STEP, COL_W, 72,
                 'package_driver.sh → dist\\3dfx-napalm-xp-<version>\\ + .zip',
                 ['copies the five, adds WFP-safe copies of the kernel pair, trims the INFs,',
                  'adds updrv.exe and INSTALL.bat, validates the package; rebuilds nothing'],
                 role='neutral')
    F.cite('wfp_copies', 'v5d_what', 'v5m_what', 'icd_rename', 'icd_inf_registers',
           'icd_registered')
    ship_spec = [
        ('3dfxv5d.dll', ['WFP-safe copy,', 'byte-identical']),
        ('3dfxv5m.sys', ['WFP-safe copy,', 'byte-identical']),
        ('glide3x.dll', ['same name', '%s exports' % F.v('glide3_out')]),
        ('glide2x.dll', ['same name', '%s exports' % F.v('glide2_out')]),
        ('3dfxogl.dll', ['registered', 'as the ICD']),
    ]
    ship = [f.node(x, bar.y2 + STEP, w, 72, t, d, role='vendor')
            for (x, w), (t, d) in zip(cols, ship_spec)]

    # Which files load at boot: a bracket under each half of the package row.
    # The Voodoo 3 names sit under the kernel pair they rename; package_driver.sh
    # never writes them - the separate dist\3dfx-voodoo3-wfp-*\ packages carry them.
    F.cite('kernel_risk', 'user_safe', 'no_reboot', 'v3_names')
    brk_y = ship[0].y2 + 12
    for first, last, captions in (
            (0, 1, ['Kernel mode: loads at boot, a BSOD risk',
                    'Voodoo 3 packages: 3dfxv3d.dll, 3dfxv3m.sys']),
            (2, 4, ['User mode: a bad DLL just fails to load'])):
        x0, x1 = ship[first].x + 8, ship[last].x2 - 8
        f.edge([(x0, brk_y), (x0, brk_y + 8), (x1, brk_y + 8), (x1, brk_y)], arrow=None,
               color='neutral', width=1.25)
        for i, caption in enumerate(captions):
            f.text((x0 + x1) / 2, brk_y + 30 + 18 * i, caption, size=12.5, ink='secondary',
                   anchor='middle')

    F.cite('wfp_reverts', 'wfp_inbox')
    note = f.textblock(COL_X, brk_y + 82,
                       "XP's Windows File Protection reverts a raw copy of its own 3dfxvs.dll or "
                       '3dfxvsm.sys, so the kernel pair also ships under names no WFP catalog '
                       'lists.', width=COL_W)
    host = f.group(HOST_X, host_y, HOST_W, up4(note.y2 + 20) - host_y,
                   'Linux host · everything runs here')

    # ---- the Windows XP box ------------------------------------------------
    F.cite('targets', 'xp_target')
    box = f.node(HOST_X, host.y2 + 40, HOST_W, 48, 'Windows XP box with a Voodoo 3, 4 or 5',
                 role='hardware', align='center')

    # ---- edges -----------------------------------------------------------------
    f.edge([setup.port('bottom', 0.75), tools.port('top', 0.75)])
    F.cite('cp_edit', 'purge_obj')
    cp_label = 'cp each edit, delete its .obj'
    f.edge([repo.bottom, tree.top], label=cp_label,
           label_at=(repo.cx + 8 + pill_width(cp_label) / 2, (repo.y2 + wine_y) / 2))
    for b in built:                              # one bus: the build tree fans out
        f.edge([tree.bottom, b.top], route='elbow')
    f.edge([tools.bottom, (tools.cx, (tools.y2 + out_y) / 2)], arrow=None)   # the tools
    # T-join the bus; its arrowheads at the binaries carry the direction
    for b in built:
        f.edge([b.bottom, (b.cx, bar.y)])
    for s in ship:
        f.edge([(s.cx, bar.y2), s.top])
    f.edge([(box.cx, host.y2), box.top], label='deploy')

    f.note('A Linux host runs everything: setup-toolchain.sh rebuilds the toolchain from '
           'archived downloads with no sudo, and Wine %s runs it. Inside the Wine prefix, '
           'C:\\3dfxtools holds VC6 SP5 (cl %s), MASM %s, the W2K DDK build.exe and the XP '
           'SP1 DDK DirectX 8 headers, and C:\\3dfx is the build tree.'
           % (F.v('wine'), F.v('vc6_cl'), F.v('masm')))
    f.note('The repo tree, 3dfx Driver Code/, is the committed source of truth: each edit is '
           'copied into C:\\3dfx and its .obj deleted, and the source-invariant tests fail the '
           'predeploy gate when a fixed file differs between the trees.')
    f.note('Five binaries come out: build-w2k.sh builds both the display driver 3dfxvs.dll and '
           'the video miniport 3dfxvsm.sys, build-glide3x.sh the Glide 3 runtime glide3x.dll, '
           'build-glide2x.sh the Glide 2 runtime glide2x.dll; the SGL OpenGL ICD opengl.dll '
           'has no script, nmake builds it.')
    f.note('package_driver.sh rebuilds nothing: it copies the five into '
           'dist\\3dfx-napalm-xp-<version>\\ with trimmed INFs, updrv.exe and INSTALL.bat, '
           'validates the package and zips it. It adds byte-identical copies of the display '
           'driver and the miniport as 3dfxv5d.dll and 3dfxv5m.sys, names XP\'s Windows File '
           'Protection does not guard; the separate Voodoo 3 packages, '
           'dist\\3dfx-voodoo3-wfp-*\\, carry the pair as 3dfxv3d.dll and 3dfxv3m.sys. '
           'glide3x.dll (%s exports) and glide2x.dll (%s exports) keep their names, and '
           'opengl.dll ships as 3dfxogl.dll, the name the INFs register as the OpenGL ICD.'
           % (F.v('glide3_out'), F.v('glide2_out')))
    f.note('The display driver and miniport run in kernel mode and load at boot, a BSOD risk; '
           'Glide and the ICD run in user mode, where a bad DLL just fails to load. The package '
           'goes to a Windows XP box with a Voodoo 3, 4 or 5.')
    F.check_all_drawn()
    return f


FIGURES = [r3_build]
