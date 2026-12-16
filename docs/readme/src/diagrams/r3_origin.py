"""r3-origin: where this repository's code came from, and what changed since.

Two figures for the README's "Where this code came from" section:

* r3-origin - the archive as imported beside our work on it, one row per part
  of the driver: on the left what 3dfx's October-November 2000 devel tree held
  (display driver + Direct3D HAL, miniport, Glide 2 and 3, the SGL OpenGL ICD,
  the Windows 2000 INFs, the build kit, the conformance suites, the chip
  simulator), on the right what this project did with each part since the
  import commit 67a6aff: the ten 3dfx bugs fixed, every accelerator wait
  bounded, the registry flight recorder, Voodoo 5 6000 support, the SGL ICD
  0.1.0-0.5.0, the XP packages, the Wine build, the regression gate, the
  per-chip tools.
* r3-origin-files - how much of the archive changed: three counts and a bar
  chart of the vendor files that differ from the import, by area. Its table
  twin (MARKDOWN 'r3-origin-files-table-1') also names every file.

Every string drawn comes from data/r3-origin.json, where each row carries the
file in THIS repository, the line and the verbatim quote that state it. The
quotes are checked on every build: one that has moved a few lines is reported
with where it went, one that is gone fails the build. The counts are not typed
in anywhere: 46 is the number of rows in data 'files' (one per changed vendor
file, each with a line this project added to it), 10 the number of rows in
'bugs', which must match section 1 of VINTAGE-FIXES.md heading for heading.
When the repository history is present the module also asks git: the import
commit's date, that exactly the 'files' rows differ from the import under
3dfx Driver Code/, and that no row's quote was already in its file at the
import. Any disagreement stops the build - update the data file.

    python3 docs/readme/src/build.py --only r3_origin
    python3 docs/readme/src/render.py r3-origin r3-origin-files
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys

if __name__ == '__main__':                    # run directly: find build.py and svgkit.py
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import build  # noqa: E402
from svgkit import Figure, md_table  # noqa: E402

DATA = 'r3-origin'
IMPORT = '67a6aff'
TREE = '3dfx Driver Code'

# ---------------------------------------------------------------------------
# Geometry of r3-origin: the archive (left) and our work (right), row by row.
# ---------------------------------------------------------------------------
TOP = 108
LEFT_X, LEFT_W = 32, 336                  # 32..368
RIGHT_X, RIGHT_W = 456, 512               # 456..968; the 88-unit gutter carries the arrows
PAD = 16
L_NODE_X, L_NODE_W = LEFT_X + PAD, LEFT_W - 2 * PAD          # 48, 304
R_NODE_X, R_NODE_W = RIGHT_X + PAD, RIGHT_W - 2 * PAD        # 472, 480
DESC_BASE = TOP + 48                      # the one-line description under each group label
ROWS_TOP = TOP + 68
H1, H2 = 52, 72                           # a node with one detail line, with two
STACK_GAP = 8                             # between the right nodes of one row
ROW_GAP = 12                              # between rows

# ---------------------------------------------------------------------------
# Data: load once, check every source.
# ---------------------------------------------------------------------------
_CACHE = {}


def _verify(row, what):
    """Check a row's sources; warn when a quote moved, fail when it is gone."""
    for src in [row] + list(row.get('also', [])):
        build.require_provenance([src], '%s %s' % (DATA, what))
        if build.verify_quote(src):
            continue
        path = os.path.join(build.REPO, src['file'])
        if not os.path.exists(path):
            raise build.DataError('%s %s: no file %s' % (DATA, what, src['file']))
        with open(path, encoding='utf-8', errors='replace') as fh:
            lines = fh.read().split('\n')
        want = ' '.join(str(src['quote']).split())

        def holds(i):
            return want in ' '.join(' '.join(lines[i:i + 4]).split())
        found = None
        for i in range(len(lines)):
            if holds(i):
                while i + 1 < len(lines) and holds(i + 1):   # the line the quote starts on
                    i += 1
                found = i + 1
                break
        if found is None:
            raise build.DataError('%s %s: the quote is no longer in %s - %r'
                                  % (DATA, what, src['file'], src['quote']))
        print('warning: %s %s: its quote moved from %s:%d to about line %d - update '
              'docs/readme/src/data/%s.json' % (DATA, what, src['file'], src['line'], found,
                                                DATA), file=sys.stderr)


def _git(*args):
    """(returncode, stdout bytes) of a git command in this repository."""
    try:
        r = subprocess.run(['git', '-C', build.REPO] + list(args), capture_output=True,
                           timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return 1, b''
    return r.returncode, r.stdout


def _norm(s):
    return ' '.join(str(s).split())


# Which part of the driver a vendor file belongs to (data 'areas'), by path.
_AREA_RULES = [
    ('hal', TREE + '/H5/W2K/Src/Video/Displays/H5/', r'(?i)(D3|D6|D7|D8|DD)'),
    ('core', TREE + '/H5/W2K/Src/Video/Displays/H5/', ''),
    ('miniport', TREE + '/H5/W2K/Src/Video/Miniport/H5/', ''),
    ('glide2', TREE + '/H5/GLIDE/SRC/', ''),
    ('glide3', TREE + '/H5/GLIDE3/SRC/', ''),
    ('inf', TREE + '/H5/W2K/Src/Video/Inf/', ''),
]


def _area_of(path):
    """The area id a changed vendor file counts under, or None (a new area is needed)."""
    for area, prefix, name in _AREA_RULES:
        if path.startswith(prefix) and re.match(name, path[len(prefix):]):
            return area
    return None


def _suggest_row(path):
    """A 'files' row for a changed vendor file: the first line this project added to it
    that is absent from the file at the import and occurs once in it now."""
    rc, old = _git('show', '%s:%s' % (IMPORT, path))
    old_n = _norm(old.decode('utf-8', 'replace')) if rc == 0 else ''
    _, diff = _git('diff', '--no-renames', '--ignore-cr-at-eol', '-w', '-U0', IMPORT, '--',
                   path)
    with open(os.path.join(build.REPO, path), encoding='utf-8', errors='replace') as fh:
        now = fh.read().split('\n')
    for line in diff.decode('utf-8', 'replace').splitlines():
        q = _norm(line[1:]) if line.startswith('+') and not line.startswith('+++') else ''
        if len(q) < 12 or not q.isascii() or q in old_n:
            continue
        hits = [i for i, text in enumerate(now) if q in _norm(text)]
        if len(hits) == 1:
            return {'area': _area_of(path), 'path': path, 'new': rc != 0, 'file': path,
                    'line': hits[0] + 1, 'quote': q[:110], 'added_since': IMPORT}
    return {'area': _area_of(path), 'path': path, 'new': rc != 0, 'file': path,
            'line': None, 'quote': None, 'added_since': IMPORT}


def _changed_vendor_files():
    """The files under TREE that differ from the import (line-ending churn ignored)."""
    rc, out = _git('diff', '--no-renames', '--ignore-cr-at-eol', '-w', '--numstat', IMPORT,
                   '--', TREE)
    if rc != 0:
        raise build.DataError('%s: git diff against %s failed' % (DATA, IMPORT))
    changed = set()
    for line in out.decode('utf-8', 'replace').splitlines():
        added, removed, path = line.split('\t', 2)
        if (added, removed) != ('0', '0'):
            changed.add(path)
    return changed


def _git_checks(F, files):
    """Hold the import facts and the 'files' rows to the repository history.

    Skipped, with a note, when the import commit is not in this clone (a
    shallow checkout): every quote is still verified against the files.
    """
    rc, _ = _git('cat-file', '-e', '%s^{commit}' % IMPORT)
    if rc != 0:
        print('note: %s: commit %s is not in this clone - the import date and the changed-file '
              'list were not re-checked against git' % (DATA, IMPORT), file=sys.stderr)
        return
    imp = F['import']
    if imp['git_commit'] not in imp['text'] or imp['git_date'] not in imp['text']:
        raise build.DataError('%s row import: its text %r does not carry %s and %s'
                              % (DATA, imp['text'], imp['git_commit'], imp['git_date']))
    rc, out = _git('log', '-1', '--format=%ad', '--date=short', imp['git_commit'])
    if rc != 0 or out.decode().strip() != imp['git_date']:
        raise build.DataError('%s: git says %s is dated %r, the data says %r'
                              % (DATA, imp['git_commit'], out.decode().strip(), imp['git_date']))
    changed = _changed_vendor_files()
    rows = {r['path'] for r in files}
    if changed != rows:
        raise build.DataError(
            '%s: the vendor files that differ from %s are not the data\'s \'files\' rows - '
            'changed but no row: %s; a row but unchanged: %s. Run python3 '
            'docs/readme/src/diagrams/r3_origin.py for the rows to add or drop.'
            % (DATA, IMPORT, sorted(changed - rows) or 'none', sorted(rows - changed) or 'none'))
    for r in files:
        rc, out = _git('show', '%s:%s' % (IMPORT, r['path']))
        was_there = rc == 0
        if was_there == bool(r.get('new')):
            raise build.DataError('%s: file row %s says new=%r, but git %s it at %s'
                                  % (DATA, r['path'], r.get('new'),
                                     'has' if was_there else 'lacks', IMPORT))
        if was_there and _norm(r['quote']) in _norm(out.decode('utf-8', 'replace')):
            raise build.DataError('%s: the quote for %s was already in the file at %s, so it '
                                  'does not show a change: %r'
                                  % (DATA, r['path'], IMPORT, r['quote']))


def _ledger_headings():
    """['1.1', '1.2', ...]: the headings of VINTAGE-FIXES.md section 1."""
    path = os.path.join(build.REPO, 'VINTAGE-FIXES.md')
    with open(path, encoding='utf-8') as fh:
        text = fh.read()
    m = re.search(r'^## 1\. .*?$(.*?)^## 2\. ', text, re.S | re.M)
    if not m:
        raise build.DataError('%s: VINTAGE-FIXES.md has no section 1 followed by a section 2'
                              % DATA)
    return re.findall(r'^### (1\.\d+) ', m.group(1), re.M)


def data():
    """{'facts': {id: row}, 'bugs': [...], 'files': [...], 'areas': [...]}, all checked."""
    if 'data' in _CACHE:
        return _CACHE['data']
    raw = build.load_data(DATA)
    facts = {}
    for r in build.rows_of(DATA):
        if r['id'] in facts:
            raise build.DataError('%s: row id %r appears twice' % (DATA, r['id']))
        _verify(r, 'row %r' % r['id'])
        cj = r.get('count_json')
        if cj:
            with open(os.path.join(build.REPO, cj['file']), encoding='utf-8') as fh:
                n = len(json.load(fh)[cj['key']])
            if n != cj['value'] or str(n) not in r['text']:
                raise build.DataError('%s row %r: %s holds %d %s, the row says %r'
                                      % (DATA, r['id'], cj['file'], n, cj['key'], r['text']))
        facts[r['id']] = r
    bugs = build.rows_of(DATA, key='bugs')
    for b in bugs:
        _verify(b, 'bug %s' % b['id'])
    ledger = _ledger_headings()
    if [b['id'] for b in bugs] != ledger:
        raise build.DataError('%s: the \'bugs\' rows %s are not the headings of '
                              'VINTAGE-FIXES.md section 1 %s'
                              % (DATA, [b['id'] for b in bugs], ledger))
    files = build.rows_of(DATA, key='files')
    areas = raw['areas']
    known = {a['id'] for a in areas}
    for f in files:
        if f['file'] != f['path']:
            raise build.DataError('%s: file row %s cites %s - a file row must quote the file '
                                  'it counts' % (DATA, f['path'], f['file']))
        if f['area'] not in known or f['area'] != _area_of(f['path']):
            raise build.DataError('%s: file row %s has area %r; its path says %r'
                                  % (DATA, f['path'], f['area'], _area_of(f['path'])))
        _verify(f, 'file %s' % f['path'])
    if len({f['path'] for f in files}) != len(files):
        raise build.DataError('%s: a file appears twice in \'files\'' % DATA)
    for r in facts.values():                       # 'untouched' claims hold for the rows
        for prefix in r.get('untouched', []):
            if not os.path.isdir(os.path.join(build.REPO, prefix)):
                raise build.DataError('%s row %r: %s is not a directory here'
                                      % (DATA, r['id'], prefix))
            hit = [f['path'] for f in files if f['path'].startswith(prefix)]
            if hit:
                raise build.DataError('%s row %r calls %s untouched, but %s changed'
                                      % (DATA, r['id'], prefix, hit))
    _git_checks(facts, files)
    _CACHE['data'] = {'facts': facts, 'bugs': bugs, 'files': files, 'areas': areas}
    return _CACHE['data']


def _lower_first(s):
    return s[:1].lower() + s[1:]


def _number_word(n):
    words = {10: 'Ten'}
    return words.get(n, str(n))


# ---------------------------------------------------------------------------
# Figure 1: the archive beside our work on it
# ---------------------------------------------------------------------------

def r3_origin():
    D = data()
    F = D['facts']

    def t(key):
        return F[key]['text']

    n_bugs = len(D['bugs'])
    if not t('ours-bugs').startswith(_number_word(n_bugs) + ' '):
        raise build.DataError('%s: row ours-bugs says %r but the ledger has %d bugs'
                              % (DATA, t('ours-bugs'), n_bugs))

    f = Figure(
        'r3-origin',
        title='Where this code came from',
        subtitle='3dfx’s driver tree from %s: what it held, and what we did with it'
                 % t('archive-when'),
        source='Sources: 3dfx Driver Code/README.md and documentation/, VINTAGE-FIXES.md, '
               'optimized/CHANGELOG.md, toolchain-3dfx/, tests/README.md and the changed '
               'files; one citation per label in docs/readme/src/data/r3-origin.json.',
        desc='Where the code of this repository came from: 3dfx’s driver tree from %s, '
             'part by part, beside what this project did with each part since the import.'
             % t('archive-when'))

    # The rows, top to bottom: (archive title, archive detail, [our nodes]).
    # Each of our nodes: (title, [detail lines], role, mono). Our work on 3dfx's
    # driver code wears the vintage amber, as the same components do in r3-hero
    # and r3-build; tooling, packaging and tests are neutral grey.
    rows = [
        ('arch-display', None, [
            ('ours-bugs', ['ours-bugs-detail'], 'vintage', False),
            ('ours-waits', ['ours-waits-detail'], 'vintage', False),
            ('ours-recorder', ['ours-recorder-detail'], 'vintage', False)]),
        ('arch-miniport', 'arch-miniport-detail', [
            ('ours-v56k', ['ours-v56k-detail'], 'vintage', False)]),
        ('arch-glide', 'arch-glide-detail', [
            ('ours-glide', ['ours-glide-detail'], 'vintage', False)]),
        ('arch-icd', 'arch-icd-detail', [
            ('ours-icd', ['ours-icd-detail', 'ours-icd-where'], 'vintage', False)]),
        ('arch-inf', 'arch-inf-detail', [
            ('ours-package', ['ours-package-detail'], 'neutral', False)]),
        ('arch-build', 'arch-build-detail', [
            ('ours-build', ['ours-build-detail'], 'neutral', False)]),
        ('arch-tests', 'arch-tests-detail', [
            ('ours-tests', ['ours-tests-detail'], 'neutral', False)]),
        ('arch-tools', 'arch-tools-detail', [
            ('ours-tools', ['ours-tools-detail'], 'neutral', False)]),
    ]

    # ---- lay the rows out ------------------------------------------------
    layout, y = [], ROWS_TOP
    for arch, arch_detail, ours in rows:
        heights = [H2 if len(d) > 1 else H1 for _, d, _, _ in ours]
        tops, yy = [], y
        for h in heights:
            tops.append(yy)
            yy += h + STACK_GAP
        row_h = yy - STACK_GAP - y
        layout.append((arch, arch_detail, ours, y, row_h, tops, heights))
        y += row_h + ROW_GAP
    bottom = y - ROW_GAP + PAD
    group_h = bottom - TOP

    f.group(LEFT_X, TOP, LEFT_W, group_h, '3dfx’s archive, as imported')
    f.group(RIGHT_X, TOP, RIGHT_W, group_h, 'Our work since the import')
    f.textblock(L_NODE_X, DESC_BASE, t('archive-what'), L_NODE_W, max_lines=1)
    f.textblock(R_NODE_X, DESC_BASE, t('import'), R_NODE_W, max_lines=1)

    for arch, arch_detail, ours, ry, row_h, tops, heights in layout:
        if arch_detail is None:                    # the display driver: a tall node
            left = f.node(L_NODE_X, ry, L_NODE_W, row_h, t(arch), t(arch + '-detail'),
                          role='vendor', wrap_detail=True)
        else:
            # a one-line archive node beside a two-line node of ours: pad its detail so
            # both titles sit on one baseline (the kit centres each text block)
            pad = len(ours[0][1]) - 1 if len(ours) == 1 else 0
            left = f.node(L_NODE_X, ry, L_NODE_W, row_h, t(arch), [t(arch_detail)] + [''] * pad,
                          role='vendor')
        for (title, details, role, mono), top, h in zip(ours, tops, heights):
            node = f.node(R_NODE_X, top, R_NODE_W, h, t(title), [t(d) for d in details],
                          role=role, detail_mono=mono)
            frac = (top + h / 2 - ry) / row_h
            f.edge([left.port('right', frac), node.port('left', 0.5)])

    # ---- the screen-reader description ------------------------------------
    parts = []
    for arch, arch_detail, ours, *_ in layout:
        left_detail = t(arch + '-detail') if arch_detail is None else t(arch_detail)
        right = '; '.join('%s (%s)' % (t(o[0]), ', '.join(t(d) for d in o[1])) for o in ours)
        parts.append('%s (%s) - %s' % (t(arch), left_detail, right))
    f.note('Left, 3dfx’s archive as imported (%s). Right, our work since the import (%s). '
           'One row per part, an arrow from what the archive held to what this project did '
           'with it: %s.' % (_lower_first(t('archive-what')), _lower_first(t('import')),
                             '. '.join(parts)))
    return f


# ---------------------------------------------------------------------------
# Figure 2: how much of the archive changed, by area
# ---------------------------------------------------------------------------

def _per_area(D):
    counts = {a['id']: 0 for a in D['areas']}
    for r in D['files']:
        counts[r['area']] += 1
    return counts


def r3_origin_files():
    D = data()
    F = D['facts']
    files = D['files']
    n_new = sum(1 for r in files if r.get('new'))
    counts = _per_area(D)

    f = Figure(
        'r3-origin-files',
        title='How much of 3dfx’s code we changed',
        subtitle='Files under 3dfx Driver Code/ that differ from the import, by part of '
                 'the driver',
        source='Sources: the files that differ from commit %s (git diff --ignore-cr-at-eol '
               '-w), one added line each in docs/readme/src/data/r3-origin.json; the '
               'archive’s README.md; VINTAGE-FIXES.md section 1.' % IMPORT,
        desc='How much of 3dfx’s code this project changed: the files under 3dfx Driver '
             'Code/ that differ from the import commit %s, by part of the driver.' % IMPORT)

    cols = f.columns(3)
    f.stat(cols[0][0], TOP, F['stat-archive']['text'], 'in 3dfx’s archive, as imported',
           unit='files', w=cols[0][1], role='vendor')
    f.stat(cols[1][0], TOP, str(len(files)), '%d edited, %d added since the import'
           % (len(files) - n_new, n_new), unit='files', w=cols[1][1], role='vintage')
    f.stat(cols[2][0], TOP, str(len(D['bugs'])), 'in 3dfx’s own code, fixed here',
           unit='bugs', w=cols[2][1], role='vintage')

    areas = D['areas']
    f.hbar([a['label'] for a in areas], {'vintage': [counts[a['id']] for a in areas]},
           labels={'vintage': 'Files changed'},
           axis_title='vendor source files changed since the import (%s)' % IMPORT,
           category_title='Part of the driver')
    notes = [F[key]['text'] for key in ('note-untouched', 'note-icd')]
    f.textblock(f.left, f.next_y(12) + 12, '\n'.join(notes), f.inner_width, ink='muted',
                size=12, max_lines=len(notes))
    for n in notes:
        f.note(n)
    f.note('%d of the archive’s %s files differ from the import: %d edited and %d added.'
           % (len(files), F['stat-archive']['text'], len(files) - n_new, n_new))
    return f


def r3_origin_files_table():
    """The chart's table twin, with every changed file named."""
    D = data()
    counts = _per_area(D)
    body = []
    for a in D['areas']:
        names = sorted(
            ('`%s`%s' % (r['path'].rsplit('/', 1)[1], ' (new)' if r.get('new') else ''))
            for r in D['files'] if r['area'] == a['id'])
        body.append([a['label'], a['where'], str(counts[a['id']]), ', '.join(names)])
    body.append(['**Total**', '', '**%d**' % len(D['files']), ''])
    return md_table(['Part of the driver', 'Where, under `3dfx Driver Code/`', 'Files changed',
                     'The files'], body, ['l', 'l', 'r', 'l'])


FIGURES = [r3_origin, r3_origin_files]
MARKDOWN = {'r3-origin-files-table-1': r3_origin_files_table}


def _main():
    """Print the 'files' rows to add to (or drop from) data/r3-origin.json."""
    rc, _ = _git('cat-file', '-e', '%s^{commit}' % IMPORT)
    if rc != 0:
        print('commit %s is not in this clone; fetch the full history first' % IMPORT)
        return 2
    rows = {r['path'] for r in build.load_data(DATA)['files']}
    changed = _changed_vendor_files()
    add = [_suggest_row(p) for p in sorted(changed - rows)]
    drop = sorted(rows - changed)
    if not add and not drop:
        print('data/%s.json lists every changed vendor file' % DATA)
        return 0
    if add:
        print('add to "files" (check each quote is a line this project wrote; an area of '
              'null needs a new entry in "areas" and in _AREA_RULES):')
        print(json.dumps(add, indent=1))
    if drop:
        print('drop from "files" (no longer differ from %s): %s' % (IMPORT, ', '.join(drop)))
    return 1


if __name__ == '__main__':
    sys.exit(_main())
