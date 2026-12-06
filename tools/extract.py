import json, re, html
from html.parser import HTMLParser

src = open('index.html', encoding='utf-8').read()

# split by article blocks
arts = re.findall(r'<article class="card".*?</article>', src, re.S)
print(len(arts))

def txt(s):
    s = re.sub(r'<[^>]+>', '', s)
    return html.unescape(s).strip()

models = []
for a in arts:
    m = {}
    m['cat'] = int(re.search(r'data-cat="(\d)"', a).group(1))
    m['search'] = html.unescape(re.search(r'data-search="([^"]*)"', a).group(1))
    img = re.search(r'<img src="([^"]+)" alt="([^"]*)"', a)
    m['img'] = img.group(1)
    m['tris'] = txt(re.search(r'<span>([\d,]+) tris</span>', a).group(1)).replace(',', '')
    parts = re.search(r'<span>파츠 (\d+)</span>', a)
    m['parts'] = int(parts.group(1)) if parts else None
    dim = re.search(r'<span>([\d.]+×[\d.]+×[\d.]+)</span>', a)
    m['dim'] = dim.group(1) if dim else ''
    m['name'] = txt(re.search(r'<h3>(.*?)</h3>', a, re.S).group(1))
    m['en'] = txt(re.search(r'<span class="en">(.*?)</span>', a, re.S).group(1))
    m['file'] = txt(re.search(r'<p class="file"[^>]*>(.*?)</p>', a, re.S).group(1))
    m['reason'] = txt(re.search(r'<p class="reason">(.*?)</p>', a, re.S).group(1))
    tip = re.search(r'<div class="tip"><span class="tip-label">(.*?)</span><p>(.*?)</p></div>', a, re.S)
    m['tip'] = txt(tip.group(2))
    det = re.search(r'<div class="detail" hidden>(.*?)</div></div>', a, re.S)
    d = det.group(1)
    bones = re.search(r'<p class="bones">(.*?)</p>', d, re.S)
    m['bones'] = txt(bones.group(1)) if bones else None
    code = re.search(r'<code>(.*?)</code>', d, re.S)
    m['code'] = html.unescape(code.group(1)) if code else None
    models.append(m)

json.dump(models, open('tools/models.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for m in models:
    print(m['cat'], m['name'], '|', m['bones'] or ('CODE ' + str(len(m['code']))), '|', m['parts'], m['dim'])
