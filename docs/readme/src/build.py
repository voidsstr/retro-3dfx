#!/usr/bin/env python3
"""Build the README figures (docs/readme/*.svg) and the generated README blocks.

    python3 docs/readme/src/build.py                # write every figure and block
    python3 docs/readme/src/build.py --check        # write nothing; exit 1 when stale
    python3 docs/readme/src/build.py --only NAME..  # a subset (module or figure names)

Every module in diagrams/*.py whose name does not start with "_" is built.
A module exports

    FIGURES   = [zero-argument callables returning svgkit.Figure]
    MARKDOWN  = {block name: zero-argument callable returning markdown}   (optional)

Each figure is written to docs/readme/<figure.name>.svg. Each markdown block
replaces the README.md text between

    <!-- readme:gen NAME -->  ...  <!-- /readme:gen NAME -->

TABLE TWINS ARE AUTOMATIC. Every chart a figure draws registers the block
"<figure>-table-<n>" (n counts that figure's charts from 1) holding the
chart's table, so the README's table view can never drift from the chart
(STYLE.md). A MARKDOWN entry of the same name replaces the automatic one.
A block whose markers are missing from README.md fails the full build and
--check (exit 1); --only only warns, and writes the block to
src/_render/<block>.md so you can read it.

SCRATCH FIGURES: a figure or block whose name starts with "_" (the kit demo,
an experiment) is written to src/_render/ - never to docs/readme/, never into
the README.

--only NAME selects the module diagrams/NAME.py (underscore modules too, so
`--only _demo` builds the kit demo) or, failing that, a figure or block called
NAME. For a figure it calls the FIGURES callable named like it first
(stack_ok for "stack-ok", and for a twin "stack-ok-table-1"), so the figure
you are drawing never waits on, or fails with, a neighbour someone else is
still drawing; only when that finds nothing does it build the rest.

Exit codes: 0 ok, 1 stale or missing README markers, 2 a build failure (the
message names the module, the figure and the file:line that raised).

Data helpers for the modules (data/*.json; every row carries the file, line
and verbatim quote it came from - see STYLE.md):

    from build import load_data, rows_of, require_provenance, verify_quote
"""

from __future__ import annotations

import argparse
import bisect
import importlib.util
import json
import os
import re
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.dirname(HERE)                       # docs/readme
RENDER_DIR = os.path.join(HERE, '_render')            # scratch output, not committed
REPO = os.path.dirname(os.path.dirname(OUT_DIR))
README = os.path.join(REPO, 'README.md')
DIAGRAMS = os.path.join(HERE, 'diagrams')
DATA_DIR = os.path.join(HERE, 'data')
SIZE_BUDGET = 60 * 1024                               # STYLE.md: target size < 60 KB

if HERE not in sys.path:
    sys.path.insert(0, HERE)
# Diagram modules may `from build import load_data`: make that name this running
# copy rather than a second import (or an unrelated module called `build`).
_SELF = sys.modules.get(__name__)
if _SELF is not None and not hasattr(sys.modules.get('build'), 'load_data'):
    sys.modules['build'] = _SELF

import svgkit  # noqa: E402  (needs the path above)


class BuildError(Exception):
    """A module that cannot be built: import error, bad exports, layout error."""


class DataError(Exception):
    """A data file or row that breaks the data contract."""


def is_scratch(name):
    """A figure or block whose name starts with '_' never reaches docs/readme or the README."""
    return name.startswith('_')


# --------------------------------------------------------------------------
# Data helpers
# --------------------------------------------------------------------------

def load_data(name):
    """Parse data/<name>.json (the .json suffix is optional)."""
    fname = name if name.endswith('.json') else name + '.json'
    path = os.path.join(DATA_DIR, fname)
    if not os.path.exists(path):
        raise DataError('no data file %s' % os.path.relpath(path, REPO))
    with open(path, encoding='utf-8') as fh:
        try:
            return json.load(fh)
        except json.JSONDecodeError as e:
            raise DataError('%s: %s' % (os.path.relpath(path, REPO), e)) from None


def provenance(row):
    """(file, line, quote) of a data row: top-level keys or a 'source' object."""
    src = row.get('source') if isinstance(row.get('source'), dict) else row
    return src.get('file'), src.get('line'), src.get('quote')


def require_provenance(rows, name='data'):
    """Raise DataError for the first row without a file, a line and a quote."""
    for i, row in enumerate(rows):
        f, line, quote = provenance(row)
        if not (f and isinstance(line, int) and quote):
            raise DataError('%s row %d has no complete provenance (file, line, quote): %r'
                            % (name, i, {k: row.get(k) for k in list(row)[:4]}))
    return rows


def rows_of(name, key='rows', **where):
    """The rows of data/<name>.json (under `key`), filtered by equality on fields.

    Every returned row is checked for provenance.
    """
    data = load_data(name)
    rows = data[key] if isinstance(data, dict) else data
    out = [r for r in rows if all(r.get(k) == v for k, v in where.items())]
    return require_provenance(out, name)


DRIFT = []   # (file, cited line, line the quote is at now) - filled by verify_quote


def _norm(text):
    return ' '.join(str(text).split())


def _locate(lines, quote):
    """1-based line where `quote` (whitespace-normalised, may span lines) starts, or None."""
    q = _norm(quote)
    starts, parts, pos = [], [], 0
    for line in lines:
        n = _norm(line)
        starts.append(pos)
        parts.append(n)
        pos += len(n) + 1
    at = ' '.join(parts).find(q)
    if at < 0:
        return None
    return bisect.bisect_right(starts, at)


def verify_quote(row, roots=None, slack=3):
    """True when the row's quote occurs in its file.

    The fast path checks `slack` lines around the cited `line`. Docs this
    README cites are edited all the time (newest-first logs, resume points),
    so a quote that has MOVED is still accepted: it is found anywhere in the
    file, recorded in DRIFT and reported by the build (`--fix-lines`
    rewrites the cited lines). A quote that is no longer in the file at all
    fails - that is the signal that the fact behind it changed.

    `file` is resolved against each of `roots` (default: the repository and
    its parent directory, where the sibling repositories live).
    """
    f, line, quote = provenance(row)
    roots = roots or [REPO, os.path.dirname(REPO)]
    for root in roots:
        path = os.path.join(root, f)
        if os.path.exists(path):
            with open(path, encoding='utf-8', errors='replace') as fh:
                lines = fh.read().split('\n')
            lo, hi = max(0, line - 1 - slack), min(len(lines), line + slack)
            if _norm(quote) in _norm(' '.join(lines[lo:hi])):
                return True
            now = _locate(lines, quote)
            if now is None:
                return False
            DRIFT.append((f, line, now))
            return True
    return False


def _provenance_dicts(obj):
    """Every dict in a data document that carries {file, line, quote}."""
    if isinstance(obj, dict):
        if 'file' in obj and 'line' in obj and 'quote' in obj:
            yield obj
        for v in obj.values():
            yield from _provenance_dicts(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _provenance_dicts(v)


def fix_lines(roots=None):
    """Rewrite each data/*.json citation's `line` to where its quote is now; returns the count."""
    roots = roots or [REPO, os.path.dirname(REPO)]
    changed = 0
    for name in sorted(os.listdir(DATA_DIR)) if os.path.isdir(DATA_DIR) else []:
        if not name.endswith('.json'):
            continue
        path = os.path.join(DATA_DIR, name)
        raw = _read(path)
        doc = json.loads(raw)
        n = 0
        for d in _provenance_dicts(doc):
            for root in roots:
                src = os.path.join(root, d['file'])
                if os.path.exists(src):
                    with open(src, encoding='utf-8', errors='replace') as fh:
                        now = _locate(fh.read().split('\n'), d['quote'])
                    if now is not None and now != d['line']:
                        d['line'] = now
                        n += 1
                    break
        if n:
            indent = 2
            m = re.match(r'[\[{]\r?\n( +)', raw)
            if m:
                indent = len(m.group(1))
            _write(path, json.dumps(doc, indent=indent, ensure_ascii=False) + '\n')
            changed += n
    return changed


# --------------------------------------------------------------------------
# Discovery
# --------------------------------------------------------------------------

def _module_paths():
    if not os.path.isdir(DIAGRAMS):
        return []
    return sorted(os.path.join(DIAGRAMS, f) for f in os.listdir(DIAGRAMS)
                  if f.endswith('.py'))


def _where(exc):
    """'file:line' of the frame that raised, preferring the last one in diagrams/."""
    frames = traceback.extract_tb(exc.__traceback__)
    if not frames:
        return '?'
    ours = [fr for fr in frames
            if os.path.abspath(fr.filename).startswith(os.path.abspath(DIAGRAMS) + os.sep)]
    fr = (ours or frames)[-1]
    try:
        shown = os.path.relpath(fr.filename, REPO)
    except ValueError:
        shown = fr.filename
    if ours and ours[-1] is not frames[-1]:      # raised inside the kit: name both ends
        last = frames[-1]
        return '%s:%d (raised at %s:%d)' % (shown, fr.lineno, os.path.basename(last.filename),
                                            last.lineno)
    return '%s:%d' % (shown, fr.lineno)


def _fail(what, exc):
    """A BuildError for `exc` raised while doing `what`, with its location."""
    if isinstance(exc, BuildError):
        return exc
    if isinstance(exc, svgkit.LayoutError):
        return BuildError('%s: %s [%s]' % (what, exc, _where(exc)))
    return BuildError('%s: %s: %s [%s]' % (what, type(exc).__name__, exc, _where(exc)))


def _import(path):
    stem = os.path.splitext(os.path.basename(path))[0]
    spec = importlib.util.spec_from_file_location('readme_diagrams_%s' % stem.lstrip('_'), path)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    except Exception as e:  # an import error is a build error, with its module named
        raise _fail('%s: import failed' % stem, e) from None
    figures = getattr(mod, 'FIGURES', [])
    markdown = getattr(mod, 'MARKDOWN', {})
    if not isinstance(figures, (list, tuple)) or not all(callable(f) for f in figures):
        raise BuildError('%s: FIGURES must be a list of zero-argument callables' % stem)
    if not isinstance(markdown, dict) or not all(callable(v) for v in markdown.values()):
        raise BuildError('%s: MARKDOWN must map names to zero-argument callables' % stem)
    return stem, figures, markdown


def _build_module(path, pick=None, want_block=None, imported=None):
    """({figure name: svg}, {block: md}, {callables called}) for one module.

    pick(make) chooses the FIGURES callables to call and want_block(name) the
    MARKDOWN blocks (default: all). Raises BuildError on any failure, naming
    the module, the callable and the file:line that raised.
    """
    stem, figs, mds = imported or _import(path)
    figures, blocks, origin, called = {}, {}, {}, set()
    for make in figs:
        if pick is not None and not pick(make):
            continue
        called.add(make)
        what = '%s.%s' % (stem, getattr(make, '__name__', '?'))
        try:
            fig = make()
        except Exception as e:
            raise _fail(what, e) from None
        if not isinstance(fig, svgkit.Figure):
            raise BuildError('%s returned %r, not a Figure' % (what, type(fig).__name__))
        if fig.name in figures:
            raise BuildError('figure %r is produced twice by %s' % (fig.name, stem))
        try:
            figures[fig.name] = fig.svg()
            twins = fig.tables()
        except Exception as e:
            raise _fail('%s (figure %r)' % (what, fig.name), e) from None
        for name, md in twins.items():
            blocks[name] = md
            origin[name] = 'auto'
    for name, make in mds.items():
        if want_block is not None and not want_block(name):
            continue
        if name in blocks and origin.get(name) != 'auto':
            raise BuildError('markdown block %r is produced twice by %s' % (name, stem))
        try:
            text = make()
        except Exception as e:
            raise _fail('%s block %s' % (stem, name), e) from None
        if not isinstance(text, str):
            raise BuildError('%s block %s returned %r, not a str' % (stem, name, type(text).__name__))
        blocks[name] = text                         # replaces an automatic twin of that name
        origin[name] = 'markdown'
    return figures, blocks, called


def _key(name):
    """A figure name, a table-twin name and a FIGURES callable's __name__ compare by this."""
    name = re.sub(r'-table-\d+$', '', name)
    return name.strip('_').replace('-', '_').lower()


def collect(only=None):
    """Build everything selected. Returns ({fig name: svg}, {block: md}, full).

    --only NAME: an explicitly named module is built whole and must build.
    Any other NAME is a figure or a block: the FIGURES callable whose
    __name__ matches it (stack_ok for figure "stack-ok") is tried first, so
    one figure does not wait on - or fail with - every other; only a NAME not
    found that way builds the rest, and a module that fails then is reported
    only if NAME is never found.
    """
    paths = _module_paths()
    stems = {os.path.splitext(os.path.basename(p))[0]: p for p in paths}
    figures, blocks, origin = {}, {}, {}

    def merge(stem, figs, mds, keep_fig=None, keep_block=None):
        for name, svg in figs.items():
            if keep_fig is not None and not keep_fig(name):
                continue
            if name in origin:
                raise BuildError('figure %r is produced by both %s and %s'
                                 % (name, origin[name], stem))
            origin[name] = stem
            figures[name] = svg
        for name, md in mds.items():
            if keep_block is not None and not keep_block(name):
                continue
            if name in blocks:
                raise BuildError('markdown block %r is produced twice' % name)
            blocks[name] = md

    if not only:
        for s_, p in stems.items():
            if not s_.startswith('_'):
                figs, mds, _ = _build_module(p)
                merge(s_, figs, mds)
        return figures, blocks, True
    for n in only:
        if n in stems:
            figs, mds, _ = _build_module(stems[n])
            merge(n, figs, mds)
    wanted = [n for n in only if n not in stems]
    if not wanted:
        return figures, blocks, False
    keys = {_key(n) for n in wanted}

    def keep_fig(name):
        return name in wanted

    def keep_block(name):
        return name in wanted or any(name.startswith(f + '-table-') for f in wanted)

    regular = [(s_, p) for s_, p in stems.items() if not s_.startswith('_') and s_ not in only]
    deferred, imported, called = [], {}, {}
    for s_, p in regular:                               # pass 1: the callables named like it
        try:
            imported[s_] = _import(p)
        except BuildError as e:
            deferred.append(str(e))
            continue
        figs, mds, done = _build_module(p, pick=lambda m: _key(getattr(m, '__name__', '')) in keys,
                                        want_block=keep_block, imported=imported[s_])
        called[s_] = done
        merge(s_, figs, mds, keep_fig, keep_block)
    missing = [n for n in wanted if n not in figures and n not in blocks]
    if missing:                                         # pass 2: everything else
        for s_, p in regular:
            if s_ not in imported:
                continue
            try:
                figs, mds, _ = _build_module(p, pick=lambda m: m not in called[s_],
                                             want_block=lambda n: False,
                                             imported=imported[s_])
            except BuildError as e:
                deferred.append(str(e))
                continue
            merge(s_, figs, mds, keep_fig, keep_block)
        missing = [n for n in wanted if n not in figures and n not in blocks]
    if missing:
        msg = '--only: nothing is called %s' % ', '.join(missing)
        if deferred:
            msg += '; these modules failed, so it may be in one of them:\n  ' + \
                   '\n  '.join(deferred)
        raise BuildError(msg)
    return figures, blocks, False


# --------------------------------------------------------------------------
# README blocks
# --------------------------------------------------------------------------

_BLOCK_RE = re.compile(r'<!-- readme:gen ([\w.-]+) -->(.*?)<!-- /readme:gen \1 -->', re.S)


def _lf(text):
    return text.replace('\r\n', '\n')


def readme_blocks(text):
    """{name: current content} for every generated block in the README text."""
    return {m.group(1): m.group(2) for m in _BLOCK_RE.finditer(text)}


def apply_blocks(text, blocks):
    """README text with each named block's content replaced.

    The file's own line endings are kept: a README checked out with CRLF
    gets CRLF inside the blocks too, so a build never rewrites every line.
    """
    eol = '\r\n' if '\r\n' in text else '\n'

    def sub(m):
        name = m.group(1)
        if name not in blocks:
            return m.group(0)
        body = _lf(blocks[name]).strip('\n')
        out = '<!-- readme:gen %s -->\n%s\n<!-- /readme:gen %s -->' % (name, body, name)
        return out.replace('\n', eol)
    return _BLOCK_RE.sub(sub, text)


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------

def _read(path):
    """A file's text with its line endings untouched (None when absent)."""
    if not os.path.exists(path):
        return None
    with open(path, encoding='utf-8', newline='') as fh:
        return fh.read()


def _write(path, text):
    with open(path, 'w', encoding='utf-8', newline='') as fh:
        fh.write(text)


def run(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--check', action='store_true',
                    help='write nothing; exit 1 listing every stale figure or block')
    ap.add_argument('--only', nargs='+', metavar='NAME',
                    help='build only these modules / figures / blocks')
    ap.add_argument('--fix-lines', action='store_true',
                    help='rewrite data/*.json citations whose quote moved to its current line, then build')
    args = ap.parse_args(argv)
    if args.fix_lines:
        print('fix-lines: %d citation line(s) updated' % fix_lines())
    try:
        figures, blocks, full = collect(args.only)
    except BuildError as e:
        print('BUILD FAILED: %s' % e, file=sys.stderr)
        return 2
    stale, notes, errors = [], [], []
    rel = lambda p: os.path.relpath(p, REPO)  # noqa: E731
    for name in sorted(figures):
        svg = figures[name]
        scratch = is_scratch(name)
        path = os.path.join(RENDER_DIR if scratch else OUT_DIR, name + '.svg')
        old = _read(path)
        size = len(svg.encode())
        if size > SIZE_BUDGET:
            notes.append('warning: %s is %.1f KB (budget %d KB)'
                         % (rel(path), size / 1024, SIZE_BUDGET // 1024))
        if old == svg:
            notes.append('unchanged %s' % rel(path))
            continue
        if not scratch:
            stale.append('%s %s' % ('missing' if old is None else 'stale', rel(path)))
        if not args.check:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            _write(path, svg)
            notes.append('wrote %s (%.1f KB)' % (rel(path), size / 1024))
    if full:
        for f in sorted(os.listdir(OUT_DIR)):
            if f.endswith('.svg') and f[:-4] not in figures:
                hint = (' - scratch figures build into %s now; delete it'
                        % rel(RENDER_DIR) if is_scratch(f) else '')
                stale.append('orphan %s (no module produces it)%s'
                             % (rel(os.path.join(OUT_DIR, f)), hint))
    readme = _read(README) or ''
    present = readme_blocks(readme)
    for name in sorted(blocks):
        if not is_scratch(name) and name in present:
            continue
        path = os.path.join(RENDER_DIR, name + '.md')
        if not args.check:
            os.makedirs(RENDER_DIR, exist_ok=True)
            _write(path, _lf(blocks[name]).strip('\n') + '\n')
        if is_scratch(name):
            notes.append('wrote %s (a scratch block, never in README.md)' % rel(path))
            continue
        msg = ('block %r has no <!-- readme:gen %s --> ... <!-- /readme:gen %s --> markers in '
               'README.md - put them where its table belongs (STYLE.md: every chart has a '
               'table twin)' % (name, name, name))
        if full or args.check:
            errors.append(msg)
        else:
            notes.append('warning: %s; its text is in %s' % (msg, rel(path)))
    if full:
        for name in sorted(set(present) - set(blocks)):
            stale.append('orphan README block %r (no module produces it)' % name)
    real = {n: b for n, b in blocks.items() if not is_scratch(n)}
    new_readme = apply_blocks(readme, real)
    if new_readme != readme:
        changed = [n for n in sorted(real) if n in present and
                   _lf(present[n]).strip('\n') != _lf(real[n]).strip('\n')]
        stale.extend('stale README block %r' % n for n in changed)
        if not args.check and changed:
            _write(README, new_readme)
            notes.append('updated README.md blocks: %s' % ', '.join(changed))
    if DRIFT:
        moved = sorted(set(DRIFT))
        notes.append('note: %d cited line(s) moved (the quotes are still in their files; '
                     'python3 docs/readme/src/build.py --fix-lines updates them): %s'
                     % (len(moved), ', '.join('%s:%d->%d' % m for m in moved[:12])
                        + (' ...' if len(moved) > 12 else '')))
    for n in notes:
        print(n)
    for e in errors:
        print('ERROR: ' + e, file=sys.stderr)
    if args.check:
        if stale or errors:
            if stale:
                print('STALE - run python3 docs/readme/src/build.py:')
                for s in stale:
                    print('  ' + s)
            return 1
        print('ok: %d figure(s), %d block(s) current' % (len(figures), len(real)))
        return 0
    orphans = [s for s in stale if s.startswith('orphan')]
    for s in orphans:
        print('warning: ' + s)
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(run())
