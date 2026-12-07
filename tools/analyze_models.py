# -*- coding: utf-8 -*-
"""TalkFile 데모 GLB 63종 분석 → tools/measure.json.

파일 이름은 맥에서 만들어진 zip 때문에 UTF-8(NFD) 바이트가 CP437로 풀린 상태입니다.
(예: '게' → E1 84 80 E1 85 A6 → CP437 문자) 그래서 UTF-8로 읽은 이름을 CP437로
되돌려 다시 UTF-8로 읽고 NFC로 정규화하면 원래 한국어 이름이 나옵니다.
"""
import glob
import hashlib
import json
import os
import struct
import sys
import unicodedata

BASE = sys.argv[1] if len(sys.argv) > 1 else 'downloads/roblox/talkfile_korean/models_korean'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'tools/measure.json'


def korean_name(fname):
    return unicodedata.normalize('NFC', fname.encode('utf-8').decode('utf-8').encode('cp437').decode('utf-8'))


def read_glb(path):
    data = open(path, 'rb').read()
    off, j = 12, None
    while off < len(data):
        clen, ctype = struct.unpack_from('<II', data, off)
        if ctype == 0x4E4F534A:
            j = json.loads(data[off + 8:off + 8 + clen].decode('utf-8'))
        off += 8 + clen
    return j, data


def measure(path):
    j, data = read_glb(path)
    acc = j.get('accessors', [])
    tris = verts = prims = 0
    for m in j.get('meshes', []):
        for pr in m.get('primitives', []):
            prims += 1
            a = pr.get('attributes', {})
            if 'POSITION' in a:
                verts += acc[a['POSITION']].get('count', 0)
            if 'indices' in pr:
                tris += acc[pr['indices']].get('count', 0) // 3
    mn = [1e9] * 3
    mx = [-1e9] * 3
    for m in j.get('meshes', []):
        for pr in m.get('primitives', []):
            ai = pr.get('attributes', {}).get('POSITION')
            if ai is None:
                continue
            a = acc[ai]
            if 'min' in a:
                for k in range(3):
                    mn[k] = min(mn[k], a['min'][k])
                    mx[k] = max(mx[k], a['max'][k])
    size = [round(mx[k] - mn[k], 3) for k in range(3)] if mn[0] < 1e8 else None
    skins = j.get('skins', [])
    return dict(
        tris=tris, verts=verts, parts=prims, size=size,
        skins=len(skins), joints=[len(s.get('joints', [])) for s in skins],
        anims=[a.get('name') for a in j.get('animations', [])],
        sha=hashlib.sha256(data).hexdigest(), bytes=len(data),
        gen=(j.get('asset') or {}).get('generator'),
    )


def main():
    rows = {}
    for st in sorted(os.listdir(BASE), key=lambda x: int(x[5:])):
        for f in sorted(os.listdir(os.path.join(BASE, st))):
            if not f.endswith('.glb'):
                continue
            name = korean_name(f)
            m = measure(os.path.join(BASE, st, f))
            m['stage'] = int(st[5:])
            m['file'] = name
            rows[name] = m
    dups = {}
    for name, m in rows.items():
        dups.setdefault(m['sha'], []).append(name)
    dup = {k: v for k, v in dups.items() if len(v) > 1}
    json.dump(rows, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('files', len(rows), 'unique', len(dups), 'dupes', dup)
    print('tris', sum(m['tris'] for m in rows.values()))


if __name__ == '__main__':
    main()
