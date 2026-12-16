"""r3-bench: the vintage stack against AmigaMerlin on the Voodoo 5 6000 in .191.

One figure for the retro-3dfx README's "Voodoo 5 6000 in .191" section: the
paired run of V56K-BENCHMARKS.md section 3 - Quake III 1.32c `demo four` at
640x480x16 with vsync off, AmigaMerlin 3.1-R11 (the control) and this
repository's stack measured back to back on one box, on one chip and in 4-way
SLI. Three tiles give the gaps and the SLI scaling; a bar chart gives the four
frame rates, coloured by stack (AmigaMerlin, vintage) as in every chart of both
READMEs.

Every label cites the facts it rests on: data/r3-bench.json, each fact a file,
a line and a verbatim quote in this repository. The build checks every quote
(build.verify_quote), refuses a label or a drawn value showing a number that is
not a number of its cited quotes, and refuses a fact that nothing cites.

The README's table under the chart (r3-bench-table-1) is generated from the
same rows and adds the gap column and the SLI-scaling row.

    python3 docs/readme/src/build.py --only r3_bench
    python3 docs/readme/src/render.py r3-bench
"""

import re

from build import DataError, rows_of, verify_quote
from svgkit import Figure, md_table

DATA = 'r3-bench'
_NUM = re.compile(r'\d+')


class Facts:
    """The rows of data/r3-bench.json: checked, cited, all used."""

    def __init__(self):
        self.rows = {}
        for row in rows_of(DATA, figure=DATA):
            fid = row.get('id')
            if not fid or fid in self.rows:
                raise DataError('%s: fact id %r is missing or repeated' % (DATA, fid))
            if not verify_quote(row):
                raise DataError('%s fact %r: the quote %r is not at %s:%s (within 3 lines)'
                                % (DATA, fid, row['quote'], row['file'], row['line']))
            for k, v in (row.get('values') or {}).items():
                for n in _NUM.findall(str(v)):
                    if n not in _NUM.findall(row['quote']):
                        raise DataError('%s fact %r: value %s=%r is not in its quote'
                                        % (DATA, fid, k, v))
            self.rows[fid] = row
        self.cited = set()

    def __call__(self, text, *ids):
        """`text`, once every fact it cites exists and every number in it is a number
        of one of their quotes."""
        allowed = set()
        for i in ids:
            if i not in self.rows:
                raise DataError('label %r cites unknown fact %s' % (text, i))
            allowed.update(_NUM.findall(str(self.rows[i]['quote'])))
            self.cited.add(i)
        for n in _NUM.findall(text):
            if n not in allowed:
                raise DataError('label %r shows %s, which is not a number of its cited quotes '
                                '(%s)' % (text, n, ', '.join(ids)))
        return text

    def value(self, fid, key):
        self.cited.add(fid)
        return self.rows[fid]['values'][key]

    def check_all_cited(self):
        unused = sorted(set(self.rows) - self.cited)
        if unused:
            raise DataError('%s holds facts nothing cites: %s' % (DATA, ', '.join(unused)))


def _minus(s):
    return s.replace('-', '−')


def _times(s):
    """1.30x -> 1.30× (the kit upper-cases nothing here, but the README writes ×)."""
    return re.sub(r'(?<=\d)x$', '×', s)


LABELS = {'amigamerlin': 'AmigaMerlin 3.1-R11, the control',
          'vintage': 'Vintage: this stack, SGL ICD 0.5.0'}


def r3_bench():
    c = Facts()
    f = Figure(
        'r3-bench',
        title=c('The vintage stack against AmigaMerlin on .191', 'box'),
        subtitle=c('Voodoo 5 6000 · Quake III 1.32c demo four, 640x480x16, vsync off · '
                   'back to back, 2026-09-04', 'card', 'game', 'single', 'vsync', 'paired',
                   'date'),
        source='Source: V56K-BENCHMARKS.md section 3 (the paired run) and section 0 (the '
               'conditions), DEPLOY-191-20260904.md; every value with its line and quote in '
               'docs/readme/src/data/r3-bench.json.')

    cols = f.columns(3)
    one, four = c.value('single', 'gap'), c.value('sli4', 'gap')
    f.stat(cols[0][0], 108, _minus(one),
           c('on one chip: %s against %s fps' % (c.value('single', 'vintage'),
                                                 c.value('single', 'amigamerlin')),
             'single'), w=cols[0][1], role='vintage')
    f.stat(cols[1][0], 108, _minus(four),
           c('in 4-way SLI: %.1f against %s fps' % (c.value('sli4', 'vintage'),
                                                    c.value('sli4', 'amigamerlin')),
             'sli4'), w=cols[1][1], role='vintage')
    f.stat(cols[2][0], 108, _times(c.value('scaling', 'vintage')),
           c("SLI scaling; AmigaMerlin's is %s" % _times(c.value('scaling', 'amigamerlin')),
             'scaling'), w=cols[2][1], role='vintage')

    cats = [c('Single chip', 'single'), c('4-way SLI', 'sli4')]
    f.hbar(cats,
           {'amigamerlin': [c.value('single', 'amigamerlin'), c.value('sli4', 'amigamerlin')],
            'vintage': [c.value('single', 'vintage'), c.value('sli4', 'vintage')]},
           labels={k: c(v, 'columns', 'stack') for k, v in LABELS.items()},
           unit='fps', axis_title='frames per second, higher is better',
           category_title='Configuration')

    notes = [
        c('The paired run: AmigaMerlin’s 4-way point read 152.6 in a separate sweep, '
          '0.7% away; the chart keeps the pair.', 'sweep', 'sli4', 'paired'),
        c('The binaries were the .133 set, built before the watchdog fix, and every '
          'multi-chip frame scanned out skewed. No 1024x768 figure exists for this stack '
          'on this box.', 'binaries', 'prefix', 'skew', 'no1024'),
    ]
    f.textblock(f.left, f.next_y(12) + 12, '\n'.join(notes), f.inner_width, ink='muted',
                size=12, max_lines=4)
    f.note(c('The box: an Athlon at 1152 MHz on an nForce2 board, with the Voodoo 5 6000 '
             'recreation, four VSA-100 chips at 166 MHz.', 'cpu', 'card'))
    for n in notes:
        f.note(n)
    c.check_all_cited()
    return f


def r3_bench_table():
    """The chart's table twin, with the gap and the SLI scaling."""
    c = Facts()
    body = []
    for fid, name in (('single', 'Single chip'), ('sli4', '4-way SLI')):
        body.append([name, '%s fps' % c.value(fid, 'amigamerlin'),
                     '%.1f fps' % c.value(fid, 'vintage'),
                     '**%s**' % _minus(c.value(fid, 'gap'))])
    body.append(['SLI scaling', _times(c.value('scaling', 'amigamerlin')),
                 _times(c.value('scaling', 'vintage')), ''])
    return md_table(['Configuration', 'AmigaMerlin 3.1-R11 (control)',
                     'Vintage: this stack, SGL ICD 0.5.0', 'Gap'],
                    body, ['l', 'r', 'r', 'r'])


FIGURES = [r3_bench]
MARKDOWN = {'r3-bench-table-1': r3_bench_table}
