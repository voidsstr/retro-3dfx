"""The figure kit's demo: every primitive once and one chart of each kind.

Not part of the README: the leading underscore keeps build.py from building
it by default and sends what it builds to src/_render/ (not committed) - the
figure, and the table twin of each chart (_demo-table-1.md ...). Build and
look at it with

    python3 docs/readme/src/build.py --only _demo
    python3 docs/readme/src/render.py _demo

EVERY NUMBER HERE IS MADE UP. It exists to prove the kit, not to report a
measurement; the figure says so in its subtitle, axis titles and source line.
"""

from svgkit import Figure


def demo():
    f = Figure('_demo', title='Figure kit demo',
               subtitle='Every primitive once, on made-up data. Not a measurement.',
               source='Source: made-up demo data in docs/readme/src/diagrams/_demo.py; '
                      'no number here was measured.')

    # Hero stat chips, four across on the grid.
    cols = f.columns(4)
    f.stat(cols[0][0], 108, '173.4', 'Made-up frame rate', unit='fps', w=cols[0][1],
           role='all-ours')
    f.stat(cols[1][0], 108, '123', 'Made-up mode count', unit='modes', w=cols[1][1],
           role='kernel')
    f.stat(cols[2][0], 108, '1,124.6', 'Made-up fill rate', unit='Mpix/s', w=cols[2][1],
           role='hardware')
    f.stat(cols[3][0], 108, '0', 'Made-up open defects', w=cols[3][1])

    # Identity legend and badges.
    leg = f.legend(['agent', 'neutral', 'icd', 'glide', 'kernel', 'ai', 'vendor', 'hardware'],
                   y=220, kind='node')
    x = 32
    for text, role in (('Windows XP SP3', 'agent'), ('4 x VSA-100', 'hardware'),
                       ('demo only', None)):
        x = f.badge(x, leg.y2 + 16, text, role=role).x2 + 12

    # Two hosts and a corridor between them.
    top = 312
    f.group(32, top, 384, 560, 'Retro PC (demo)')
    f.group(584, top, 384, 560, 'Dev host (demo)')
    lx, rx, nw, nh, pitch = 56, 608, 336, 64, 104
    agent = f.node(lx, top + 40, nw, nh, 'Retro agent', 'retro_agent.exe', role='agent',
                   detail_mono=True)
    game = f.node(lx, top + 40 + pitch, nw, nh, 'Game', 'quake2.exe', role='neutral',
                  detail_mono=True)
    icd = f.node(lx, top + 40 + 2 * pitch, nw, nh, 'OpenGL ICD', 'opengl32.dll - MesaFX',
                 role='icd', detail_mono=True)
    glide = f.node(lx, top + 40 + 3 * pitch, nw, nh, 'Glide 3', 'glide3x.dll', role='glide',
                   detail_mono=True)
    kernel = f.node(lx, top + 40 + 4 * pitch, nw, nh, 'Kernel driver',
                    'vcrmp.sys + vcrdd.dll', role='kernel', detail_mono=True)
    daemon = f.node(rx, top + 40, nw, nh, 'Chat daemon', 'claims every agent on the LAN',
                    role='agent')
    brain = f.node(rx, top + 40 + pitch, nw, nh, 'Chat brain', 'answers prompts with tools',
                   role='ai')
    vendor = f.node(rx, top + 40 + 3 * pitch, nw, nh, 'AmigaMerlin Glide',
                    'the vendor-derived reference', role='vendor')
    notes = f.node(rx, top + 40 + 4 * pitch, nw, nh, 'A centred node',
                   'detail wraps to the box when asked to', role='neutral', align='center',
                   wrap_detail=True)
    board = f.node(32, top + 560 + 40, 936, 56, 'Voodoo 5 6000 - four VSA-100 chips (demo)',
                   role='hardware', align='center')

    f.edge([agent.port('right', 0.3), daemon.port('left', 0.3)], label='TCP 9898',
           color='agent', arrow='both')
    f.edge([brain.left, agent.port('right', 0.7)], route='elbow', label='commands',
           label_at=(500, (brain.cy + agent.y + 0.7 * agent.h) / 2))
    f.connect(daemon, brain)
    f.connect(agent, game, label='LAUNCH')
    f.connect(game, icd)
    f.connect(icd, glide, label='grDrawTriangle')
    f.connect(glide, kernel)
    f.edge([vendor.left, glide.right], dashed=True, label='alternative')
    f.edge([kernel.bottom, (kernel.cx, board.y)])
    f.edge([notes.bottom, (notes.cx, board.y)], dashed=True, arrow=None)
    f.divider(32, board.y2 + 24, 968)
    f.textblock(32, board.y2 + 52,
                'Text helpers wrap to a width and refuse a label that cannot fit. The charts '
                'below take their series by stack key, so a colour always means the same '
                'driver stack, and each chart carries its own table twin for the README.',
                width=640, ink='secondary')

    f.hbar([('Quake II (demo)', '640 x 480'), ('Quake II (demo)', '1024 x 768'),
            ('Quake II (demo)', '1600 x 1200'), ('Quake III (demo)', '640 x 480'),
            ('Quake III (demo)', '1024 x 768')],
           {'all-ours': [201.3, 173.4, 98.2, 140.0, 101.5],
            'amigamerlin': [199.0, 168.0, 97.1, 138.2, None],
            'hybrid': [205.7, 160.2, None, 141.9, 99.0]},
           unit='fps', axis_title='frames per second - made-up demo data',
           reference=(150, 'made-up 150 Hz cap'),
           category_title='Resolution', group_title='Game')

    # A delta: bars grow either way from a zero line inside the plot.
    f.hbar(['Quake II (demo)', 'Quake III (demo)', 'Unreal Tournament (demo)',
            'Half-Life (demo)'],
           {'all-ours': [0.8, -2.5, 3.1, -0.7]},
           unit='%', axis_title='change against the made-up baseline, per cent',
           legend='always', category_title='Game')

    f.dotplot(['Quake II', 'Quake III', 'Unreal Tournament', 'Counter-Strike 1.6', 'Half-Life'],
              {'all-ours': [146.8, 101.2, 88.0, 99.9, 97.0],
               'amigamerlin': [147.9, 98.4, 90.5, None, 96.1],
               'hybrid': [140.2, 99.0, 70.4, 99.9, None],
               'vintage': [120.5, None, 66.0, 81.0, 80.2],
               'published': [None, 92.0, None, None, 75.5]},
              unit='fps', axis_title='frames per second - made-up demo data (axis zoomed)',
              zero=False, category_title='Game')

    f.lines(['0.1.%d' % i for i in range(0, 13)],
            {'all-ours': [62, 64, 64, 91, 92, 95, 95, 96, 118, 121, 121, 122, 146.8],
             'hybrid': [58, 60, 61, 84, 86, None, 90, 92, 110, 114, 116, 117, 140.2]},
            unit='fps', y_title='frames per second (made up)', x_title='ICD version (demo)',
            notes=[(3, 'batched triangles'), (8, 'LOD bias'), (12, 'swap interval')])
    return f


FIGURES = [demo]
# No MARKDOWN: every chart's table twin is registered by build.py as
# _demo-table-1, -2, ... (a MARKDOWN entry of the same name would replace it).
