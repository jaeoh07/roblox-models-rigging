import json, http.server, threading, functools, os
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
OUT = '/workspace/tool-results'


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


Handler = functools.partial(Quiet, directory=ROOT)
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8899), Handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()

out = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                        is_mobile=True, has_touch=True,
                        user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1')
    ctx.grant_permissions(['clipboard-read', 'clipboard-write'])
    page = ctx.new_page()
    errors, failed = [], []
    page.on('console', lambda m: errors.append(m.type + ': ' + m.text) if m.type == 'error' else None)
    page.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    page.on('requestfailed', lambda r: failed.append(r.url + ' ' + str(r.failure)))
    page.goto('http://127.0.0.1:8899/index.html', wait_until='networkidle')
    page.wait_for_timeout(600)

    out['cards'] = page.eval_on_selector_all('.card', 'e => e.length')
    out['hero_h'] = page.eval_on_selector('.hero', 'e => Math.round(e.getBoundingClientRect().height)')
    out['grid_cols'] = page.eval_on_selector('.grid', 'e => getComputedStyle(e).gridTemplateColumns')
    out['narrow_flow_visible'] = page.eval_on_selector('.flow .narrow', 'e => getComputedStyle(e).display')
    out['wide_flow_visible'] = page.eval_on_selector('.flow .wide', 'e => getComputedStyle(e).display')
    out['anchors'] = page.evaluate("""() => ['p-prep','p-words','p-flow','p-ask','p-check','p-where','p-table','p-spec','p-token','p-model']
        .map(id => [id, !!document.getElementById(id)]).filter(x => !x[1])""")
    out['sections'] = page.eval_on_selector_all('.guide .sec > h3', 'e => e.map(x => x.textContent)')
    out['prompts'] = page.eval_on_selector_all('.guide .tpl', 'e => e.length')
    out['bad_examples'] = page.eval_on_selector_all('.guide .bad', 'e => e.length')
    out['cc_blocks'] = page.eval_on_selector_all('.guide .cc', 'e => e.length')

    page.screenshot(path=OUT + '/m-top.png')

    # lazy 이미지 전부 트리거
    h = page.evaluate('document.body.scrollHeight')
    y = 0
    while y < h:
        y += 400
        page.evaluate('window.scrollTo(0, %d)' % y)
        page.wait_for_timeout(110)
        h = page.evaluate('document.body.scrollHeight')
    page.wait_for_timeout(2200)
    imgs = page.eval_on_selector_all('.card img', 'els => els.map(e => ({s: (e.currentSrc||"").split("/").pop(), ok: e.complete && e.naturalWidth > 0}))')
    out['img_total'] = len(imgs)
    out['img_ok'] = sum(1 for i in imgs if i['ok'])
    out['img_bad'] = [i['s'] for i in imgs if not i['ok']]

    # filters / search
    page.evaluate('window.scrollTo(0,0)')
    page.click('.tab[data-f="2"]')
    page.wait_for_timeout(400)
    out['filter2'] = [page.eval_on_selector('#count', 'e => e.textContent'), page.eval_on_selector_all('.card:not([hidden])', 'e => e.length')]
    page.click('.tab[data-f="all"]')
    page.wait_for_timeout(300)
    page.click('#stoggle')
    page.fill('#q', '상어')
    page.wait_for_timeout(300)
    out['search_shark'] = page.eval_on_selector_all('.card:not([hidden]) h3', 'e => e.map(x => x.textContent)')
    page.fill('#q', '')
    page.click('#stoggle')
    page.wait_for_timeout(200)

    # modal — 요르문간드 (new note/steps copy)
    page.click('#stoggle')
    page.wait_for_timeout(200)
    page.fill('#q', '요르문간드')
    page.wait_for_timeout(300)
    page.click('.card:not([hidden])')
    page.wait_for_timeout(600)
    out['modal_title'] = page.eval_on_selector('#m-title', 'e => e.textContent')
    out['modal_ai'] = page.eval_on_selector('#m-ai', 'e => e.textContent.slice(0, 60)')
    out['modal_fields'] = page.eval_on_selector_all('#m-body h4', 'e => e.map(x => x.textContent)')
    out['modal_steps'] = page.eval_on_selector_all('#m-body .steps li', 'e => e.length')
    out['dialog_overflow'] = page.evaluate("document.querySelector('.dialog').scrollWidth + '/' + document.querySelector('.dialog').clientWidth")
    page.screenshot(path=OUT + '/m-modal.png')
    page.keyboard.press('Escape')
    page.wait_for_timeout(300)
    page.fill('#q', '')
    page.click('#stoggle')
    page.wait_for_timeout(200)

    # guide screenshots
    for sid, name in [('p-prep', 'm-guide-prep'), ('p-flow', 'm-guide-flow'), ('p-ask', 'm-guide-ask'),
                      ('p-check', 'm-guide-check'), ('p-where', 'm-guide-where'), ('p-table', 'm-guide-table'),
                      ('p-spec', 'm-guide-spec'), ('p-token', 'm-guide-token'), ('p-model', 'm-guide-model')]:
        page.evaluate("document.getElementById('%s').scrollIntoView({block:'start'})" % sid)
        page.wait_for_timeout(400)
        page.screenshot(path=OUT + '/' + name + '.png')

    # copy button works
    page.evaluate("document.querySelector('.tpl .copy').scrollIntoView({block:'center'})")
    page.click('.tpl .copy')
    page.wait_for_timeout(300)
    out['copy_label'] = page.eval_on_selector('.tpl .copy', 'e => e.textContent')

    out['body_overflow'] = page.evaluate("document.documentElement.scrollWidth + '/' + window.innerWidth")
    out['console_errors'] = errors
    out['failed_requests'] = failed

    # desktop
    ctx2 = b.new_context(viewport={'width': 1280, 'height': 900})
    p2 = ctx2.new_page()
    e2 = []
    p2.on('console', lambda m: e2.append(m.type + ': ' + m.text) if m.type == 'error' else None)
    p2.goto('http://127.0.0.1:8899/index.html', wait_until='networkidle')
    out['desk_cols'] = p2.eval_on_selector('.grid', 'e => getComputedStyle(e).gridTemplateColumns')
    out['desk_wide_flow'] = p2.eval_on_selector('.flow .wide', 'e => getComputedStyle(e).display')
    out['desk_narrow_flow'] = p2.eval_on_selector('.flow .narrow', 'e => getComputedStyle(e).display')
    p2.screenshot(path=OUT + '/d-top.png')
    p2.evaluate("document.getElementById('p-flow').scrollIntoView({block:'start'})")
    p2.wait_for_timeout(500)
    p2.screenshot(path=OUT + '/d-flow.png')
    p2.evaluate("document.getElementById('p-table').scrollIntoView({block:'start'})")
    p2.wait_for_timeout(500)
    p2.screenshot(path=OUT + '/d-table.png')
    p2.evaluate("document.getElementById('p-ask').scrollIntoView({block:'start'})")
    p2.wait_for_timeout(500)
    p2.screenshot(path=OUT + '/d-ask.png')
    out['desk_overflow'] = p2.evaluate("document.documentElement.scrollWidth + '/' + window.innerWidth")
    out['desk_errors'] = e2

    # 320px
    ctx3 = b.new_context(viewport={'width': 320, 'height': 700}, is_mobile=True, has_touch=True)
    p3 = ctx3.new_page()
    p3.goto('http://127.0.0.1:8899/index.html', wait_until='networkidle')
    out['w320_overflow'] = p3.evaluate("document.documentElement.scrollWidth + '/' + window.innerWidth")
    out['w320_cols'] = p3.eval_on_selector('.grid', 'e => getComputedStyle(e).gridTemplateColumns')
    p3.evaluate("document.getElementById('p-ask').scrollIntoView({block:'start'})")
    p3.wait_for_timeout(400)
    p3.screenshot(path=OUT + '/m320-ask.png')
    b.close()
srv.shutdown()
json.dump(out, open(OUT + '/check.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
