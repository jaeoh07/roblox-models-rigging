# -*- coding: utf-8 -*-
"""models_src.json + measure.json + recipes.py → index.html / models.json 빌드."""
import json
import re

from recipes import RIG, JOIN_STEP

SRC = json.load(open('tools/models_src.json', encoding='utf-8'))
M = json.load(open('tools/measure.json', encoding='utf-8'))

CODE_FAMS = {'starfish', 'urchin', 'blob'}
STAGE_NAMES = {i: 'Stage %d' % i for i in range(1, 11)}


def slugify(s):
    import unicodedata
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_')


def dim_str(size):
    return '×'.join('%.2f' % v for v in size)


out = []
sum_tris = 0
for src in SRC:
    file = 'stage%d-%s.glb' % (src['s'], src['name'])
    m = M.get(file)
    if m is None:
        raise SystemExit('measure 없음: ' + file)
    fam = src['fam']
    if fam not in RIG:
        raise SystemExit('recipe 없음: %s (%s)' % (fam, src['name']))
    total = src['total']
    if fam in CODE_FAMS:
        cat = 3
    elif total >= 7:
        cat = 1
    else:
        cat = 2
    rig = RIG[fam]
    out.append({
        'n': src['name'],
        'e': src['en'],
        'c': cat,
        'g': src['s'],
        'i': 'images/%s.webp' % slugify(src['en'].replace('·', '')),
        't': str(m['tris']),
        'p': m['parts'],
        'd': dim_str(m['size']),
        'r': src['reason'],
        'b': src['bones'],
        'code': rig.get('code'),
        'rc': fam,
        'm': rig['m'].replace('{total}', str(total) if total else ''),
        'f': file,
        'k': ' '.join([src['name'], src['en'], file.lower(), src['bones'],
                       'stage %d' % src['s'], STAGE_NAMES[src['s']]]).lower(),
        'total': total,
        's': slugify(src['en'].replace('·', '')),
        'v': 1 if fam == 'rigged' else 0,
    })
    sum_tris += m['tris']

counts = {1: 0, 2: 0, 3: 0}
stages = {i: 0 for i in range(1, 11)}
for x in out:
    counts[x['c']] += 1
    stages[x['g']] += 1

assert len(out) == len(SRC) == 63, (len(out), len(SRC))

rig_json = {}
for k, v in RIG.items():
    steps = [s.replace('{join}', JOIN_STEP) for s in v['steps']]
    rig_json[k] = {'note': v['note'], 'how': v['how'], 'steps': steps}

json.dump(out, open('tools/models.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

tpl = open('tools/template.html', encoding='utf-8').read()
tpl = tpl.replace('/*__DATA__*/[]', json.dumps(out, ensure_ascii=False, separators=(',', ':')))
tpl = tpl.replace('/*__RIG__*/{}', json.dumps(rig_json, ensure_ascii=False, separators=(',', ':')))
tpl = tpl.replace('/*__STAGES__*/[]', json.dumps([{'n': i, 'c': stages[i]} for i in range(1, 11)],
                                                 ensure_ascii=False, separators=(',', ':')))

tokens = {
    'TOTAL': len(out), 'N1': counts[1], 'N2': counts[2], 'N3': counts[3],
    'SRC': len(out), 'DUP': 0, 'TRIS': format(sum_tris, ','), 'STAGES': 10,
    'SMIN': min(stages.values()), 'SMAX': max(stages.values()),
}
for k, v in tokens.items():
    tpl = tpl.replace('{{%s}}' % k, str(v))

open('index.html', 'w', encoding='utf-8').write(tpl)
print('models', len(out), 'tris', format(sum_tris, ','), 'counts', counts)
print('stages', stages)
print('written index.html', len(tpl), 'bytes')
