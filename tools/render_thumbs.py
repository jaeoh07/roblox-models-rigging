# -*- coding: utf-8 -*-
"""models_src.json → images/{slug}.webp (1024px Three.js 렌더 → 512px WebP).

사용: python3 tools/render_thumbs.py [--base <glb 폴더>] [--viewer <viewer.html 경로>]
필요: playwright(chromium), Pillow. 뷰어(three.js)는 work/roblox-tools/viewer.html을 씁니다.
"""
import argparse
import functools
import http.server
import json
import os
import re
import subprocess
import sys
import threading
import time
import unicodedata
from urllib.parse import quote

ROOT = '/workspace'
PORT = 8789

# 평평한 모델은 위에서 더 내려다봐야 날개/몸판이 다 들어옵니다 (slug → az, el, pad)
ANGLES = {
    'jade_ray': (30, 30, 0.92),
    'pyrite_manta': (30, 30, 0.92),
}


def korean_name(fname):
    return unicodedata.normalize('NFC', fname.encode('utf-8').decode('utf-8').encode('cp437').decode('utf-8'))


def slugify(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_')


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)

    class Q(http.server.ThreadingHTTPServer):
        allow_reuse_address = True

        def log_message(self, *a):
            pass

    httpd = Q(('127.0.0.1', PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', default='downloads/roblox/talkfile_korean/models_korean')
    ap.add_argument('--viewer', default='work/roblox-tools/viewer.html')
    ap.add_argument('--png', default='work/talkfile/png')
    ap.add_argument('--out', default='roblox-models-site/images')
    ap.add_argument('--size', type=int, default=512)
    ap.add_argument('--only', default=None, help='이름 일부로 골라 렌더')
    args = ap.parse_args()

    base = os.path.join(ROOT, args.base) if not os.path.isabs(args.base) else args.base
    png_dir = args.png if os.path.isabs(args.png) else os.path.join(ROOT, args.png)
    out_dir = args.out if os.path.isabs(args.out) else os.path.join(ROOT, args.out)
    src = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models_src.json'),
                         encoding='utf-8'))
    paths = {}
    for st in os.listdir(base):
        for f in os.listdir(os.path.join(base, st)):
            if f.endswith('.glb'):
                paths[korean_name(f)] = os.path.join(base, st, f)

    os.makedirs(png_dir, exist_ok=True)
    os.makedirs(out_dir, exist_ok=True)
    jobs = []
    for s in src:
        file = 'stage%d-%s.glb' % (s['s'], s['name'])
        if args.only and args.only not in s['name']:
            continue
        jobs.append((file, s))

    viewer_raw = args.viewer if os.path.isabs(args.viewer) else os.path.join(ROOT, args.viewer)
    viewer_rel = os.path.relpath(viewer_raw, ROOT)
    if not os.path.exists(viewer_raw):
        raise SystemExit('뷰어 없음: ' + viewer_raw)
    httpd = serve()
    from playwright.sync_api import sync_playwright
    ok = fail = 0
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=[
            '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader',
            '--disable-gpu-sandbox', '--no-sandbox'])
        page = browser.new_page(viewport={'width': 1024, 'height': 1024}, device_scale_factor=1)
        for file, s in jobs:
            rel = os.path.relpath(paths[file], ROOT)
            slug0 = slugify(s['en'].replace('·', ''))
            az, el, pad = ANGLES.get(slug0, (35, 12, 0.88))
            url = (f'http://127.0.0.1:{PORT}/{quote(viewer_rel)}?model=/{quote(rel)}'
                   f'&az={az}&el={el}&fov=30&pad={pad}&w=1024&h=1024')
            t0 = time.time()
            page.goto(url, wait_until='load')
            try:
                page.wait_for_function('window.__ready === true || window.__error', timeout=45000)
            except Exception as e:
                print('  TIMEOUT', file, flush=True)
                fail += 1
                continue
                print('  ERROR', file, page.evaluate('window.__error'), flush=True)
                fail += 1
                continue
            page.wait_for_timeout(200)
            png = os.path.join(png_dir, os.path.splitext(file)[0] + '.png')
            page.screenshot(path=png, clip={'x': 0, 'y': 0, 'width': 1024, 'height': 1024})
            slug = slugify(s['en'].replace('·', ''))
            webp = os.path.join(out_dir, slug + '.webp')
            from PIL import Image
            im = Image.open(png).convert('RGB').resize((args.size, args.size), Image.LANCZOS)
            im.save(webp, 'WEBP', quality=88, method=6)
            print('  OK %-28s %-22s %.1fs %s' % (file, slug, time.time() - t0, os.path.getsize(webp)), flush=True)
            ok += 1
        browser.close()
    httpd.shutdown()
    print('done ok=%d fail=%d' % (ok, fail))
    if fail:
        sys.exit(1)


if __name__ == '__main__':
    main()
