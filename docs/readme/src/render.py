#!/usr/bin/env python3
"""Render the README figures the way GitHub shows them, to look at before committing.

    python3 docs/readme/src/render.py            # every docs/readme/*.svg
    python3 docs/readme/src/render.py stack q2   # just these (names or paths)
    python3 docs/readme/src/render.py _demo      # a scratch figure (src/_render/)

A name is looked up in docs/readme/ first, then in src/_render/, where
build.py writes the scratch figures (names starting with "_").

Each SVG is placed in an <img style="width:900px"> - exactly how a README
image reaches the reader - on GitHub's light (#ffffff) and dark (#0d1117)
page colours and photographed with headless Chrome, into
docs/readme/src/_render/<name>-light.png and -dark.png, plus a contact sheet
(_render/contact-sheet.png). _render/ is not committed.

Exits non-zero when Chrome is missing, fails, or writes no image.
"""

from __future__ import annotations

import argparse
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.dirname(HERE)
RENDER_DIR = os.path.join(HERE, '_render')
PAGES = (('light', '#ffffff'), ('dark', '#0d1117'))
SHOW_WIDTH = 900
PAD = 24

PAGE = """<!doctype html>
<html><head><meta charset="utf-8"><style>
html, body {{ margin: 0; background: {bg}; }}
body {{ padding: {pad}px; }}
img {{ display: block; width: {w}px; }}
</style></head><body><img src="{src}" alt=""></body></html>
"""


def _chrome(explicit=None):
    for c in [explicit, os.environ.get('CHROME'), 'google-chrome', 'google-chrome-stable',
              'chromium', 'chromium-browser']:
        if c and shutil.which(c):
            return shutil.which(c)
    return None


def _svg_size(path):
    head = open(path, encoding='utf-8').read(600)
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', head)
    if not m:
        raise SystemExit('%s: no viewBox on the root <svg>' % path)
    return float(m.group(1)), float(m.group(2))


def _shoot(chrome, svg, mode, bg, dpr, tmp):
    name = os.path.splitext(os.path.basename(svg))[0]
    w, h = _svg_size(svg)
    show_h = math.ceil(SHOW_WIDTH * h / w)
    html = os.path.join(tmp, '%s-%s.html' % (name, mode))
    with open(html, 'w', encoding='utf-8') as fh:
        fh.write(PAGE.format(bg=bg, pad=PAD, w=SHOW_WIDTH, src='file://' + os.path.abspath(svg)))
    png = os.path.join(RENDER_DIR, '%s-%s.png' % (name, mode))
    if os.path.exists(png):
        os.remove(png)
    profile = tempfile.mkdtemp(prefix='profile-', dir=tmp)
    cmd = [chrome, '--headless=new', '--disable-gpu', '--no-sandbox', '--hide-scrollbars',
           '--no-first-run', '--no-default-browser-check', '--disable-extensions',
           '--user-data-dir=' + profile, '--force-device-scale-factor=%s' % dpr,
           '--screenshot=' + png,
           '--window-size=%d,%d' % (SHOW_WIDTH + 2 * PAD, show_h + 2 * PAD),
           'file://' + html]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
    except subprocess.TimeoutExpired:
        return png, 'Chrome timed out'
    if r.returncode != 0:
        return png, 'Chrome exited %d: %s' % (r.returncode, (r.stderr or r.stdout).strip()[-400:])
    if not os.path.exists(png) or os.path.getsize(png) == 0:
        return png, 'Chrome wrote no image'
    return png, None


def contact_sheet(pngs, path):
    """All renders on one sheet: light and dark side by side, a row per figure."""
    from PIL import Image, ImageDraw
    rows = []
    for name in sorted({os.path.basename(p).rsplit('-', 1)[0] for p in pngs}):
        pair = [os.path.join(RENDER_DIR, '%s-%s.png' % (name, m)) for m, _ in PAGES]
        if all(os.path.exists(p) for p in pair):
            rows.append((name, [Image.open(p).convert('RGB') for p in pair]))
    if not rows:
        return None
    scale = 0.5
    cell_w = max(int(im.width * scale) for _, ims in rows for im in ims)
    gap, label_h = 16, 22
    sheet_w = 2 * cell_w + 3 * gap
    heights = [label_h + max(int(im.height * scale) for im in ims) + gap for _, ims in rows]
    sheet = Image.new('RGB', (sheet_w, sum(heights) + gap), '#5b6470')
    draw = ImageDraw.Draw(sheet)
    y = gap
    for (name, ims), h in zip(rows, heights):
        draw.text((gap, y + 4), name, fill='#ffffff')
        for i, im in enumerate(ims):
            small = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
            sheet.paste(small, (gap + i * (cell_w + gap), y + label_h))
        y += h
    sheet.save(path, optimize=True)
    return path


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('names', nargs='*', help='figure names or .svg paths (default: all)')
    ap.add_argument('--dpr', type=float, default=1.0,
                    help='device pixel ratio (1 = a standard screen, 2 = retina)')
    ap.add_argument('--chrome', help='the Chrome binary (default: google-chrome on PATH)')
    ap.add_argument('--jobs', type=int, default=4)
    args = ap.parse_args(argv)
    chrome = _chrome(args.chrome)
    if not chrome:
        print('render: no Chrome found (set --chrome or $CHROME)', file=sys.stderr)
        return 2
    if args.names:
        svgs = []
        for n in args.names:
            if n.endswith('.svg'):
                cands = [n]
            else:
                cands = [os.path.join(d, n + '.svg') for d in (OUT_DIR, RENDER_DIR)]
            p = next((c for c in cands if os.path.exists(c)), None)
            if p is None:
                print('render: no such figure %s (looked in %s)'
                      % (n, ', '.join(os.path.relpath(os.path.dirname(c), HERE) or '.'
                                      for c in cands)), file=sys.stderr)
                return 2
            svgs.append(p)
    else:
        svgs = sorted(os.path.join(OUT_DIR, f) for f in os.listdir(OUT_DIR) if f.endswith('.svg'))
    if not svgs:
        print('render: no figures in %s - run build.py first' % OUT_DIR, file=sys.stderr)
        return 2
    os.makedirs(RENDER_DIR, exist_ok=True)
    failures, pngs = [], []
    with tempfile.TemporaryDirectory(prefix='readme-render-') as tmp:
        jobs = [(svg, mode, bg) for svg in svgs for mode, bg in PAGES]
        with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
            results = list(pool.map(lambda j: _shoot(chrome, j[0], j[1], j[2], args.dpr, tmp), jobs))
    for png, err in results:
        if err:
            failures.append('%s: %s' % (os.path.relpath(png, HERE), err))
        else:
            pngs.append(png)
            print('rendered %s' % os.path.relpath(png, HERE))
    sheet = contact_sheet(pngs, os.path.join(RENDER_DIR, 'contact-sheet.png'))
    if sheet:
        print('contact sheet %s' % os.path.relpath(sheet, HERE))
    if failures:
        for f in failures:
            print('RENDER FAILED %s' % f, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
