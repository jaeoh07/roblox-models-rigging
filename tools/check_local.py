import json, http.server, threading, functools, os, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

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
    page = ctx.new_page()
    errors, failed = [], []
    page.on('console', lambda m: errors.append(m.type + ': ' + m.text) if m.type == 'error' else None)
    page.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    page.on('requestfailed', lambda r: failed.append(r.url + ' ' + str(r.failure)))
    page.goto('http://127.0.0.1:8899/index.html', wait_until='networkidle')
    page.wait_for_timeout(500)

    out['cards'] = page.eval_on_selector_all('.card', 'e => e.length')
    out['hero_h'] = page.eval_on_selector('.hero', 'e => Math.round(e.getBoundingClientRect().height)')
    out['bar_pos'] = page.eval_on_selector('.bar', 'e => getComputedStyle(e).position')
    out['bar_h'] = page.eval_on_selector('.bar', 'e => Math.round(e.getBoundingClientRect().height)')
    out['grid_cols'] = page.eval_on_selector('.grid', 'e => getComputedStyle(e).gridTemplateColumns')
    out['first_card_top'] = page.eval_on_selector('.card', 'e => Math.round(e.getBoundingClientRect().top)')
    out['doc_h'] = page.evaluate('Math.round(document.documentElement.scrollHeight)')

    page.screenshot(path='/workspace/tool-results/m-top.png')

    # 천천히 내리며 lazy 이미지 전부 트리거
    h = page.evaluate('document.body.scrollHeight')
    y = 0
    while y < h:
        y += 400
        page.evaluate('window.scrollTo(0, %d)' % y)
        page.wait_for_timeout(120)
        h = page.evaluate('document.body.scrollHeight')
    page.wait_for_timeout(2000)
    imgs = page.eval_on_selector_all('.card img', 'els => els.map(e => ({s: (e.currentSrc||"").split("/").pop(), ok: e.complete && e.naturalWidth > 0, w: e.naturalWidth}))')
    out['img_total'] = len(imgs)
    out['img_ok'] = sum(1 for i in imgs if i['ok'])
    out['img_bad'] = [i['s'] for i in imgs if not i['ok']]

    page.evaluate('window.scrollTo(0,0)')
    page.wait_for_timeout(300)
    page.screenshot(path='/workspace/tool-results/m-top.png')

    # sticky check after scroll
    page.evaluate('window.scrollTo(0, 1600)')
    page.wait_for_timeout(400)
    out['bar_top_after_scroll'] = page.eval_on_selector('.bar', 'e => Math.round(e.getBoundingClientRect().top)')
    page.screenshot(path='/workspace/tool-results/m-grid.png')

    # filters
    page.evaluate('window.scrollTo(0,0)')
    page.click('.tab[data-f="2"]')
    page.wait_for_timeout(500)
    out['filter2'] = [page.eval_on_selector('#count', 'e => e.textContent'), page.eval_on_selector_all('.card:not([hidden])', 'e => e.length')]
    page.evaluate('window.scrollTo(0,0)')
    page.wait_for_timeout(200)
    page.screenshot(path='/workspace/tool-results/m-filter2.png')
    page.click('.tab[data-f="all"]')
    page.wait_for_timeout(300)

    # search
    page.click('#stoggle')
    page.fill('#q', '상어')
    page.wait_for_timeout(300)
    out['search_shark'] = page.eval_on_selector_all('.card:not([hidden]) h3', 'e => e.map(x => x.textContent)')
    page.fill('#q', '')
    page.click('#stoggle')
    page.wait_for_timeout(200)

    # modal (code-only model, to check Luau rendering)
    page.click('.tab[data-f="3"]')
    page.wait_for_timeout(300)
    page.click('.card:not([hidden])')
    page.wait_for_timeout(600)
    out['modal_open'] = page.eval_on_selector('#modal', 'e => e.classList.contains("open")')
    out['modal_code_blocks'] = page.eval_on_selector_all('#m-body .code', 'e => e.length')
    out['modal_steps'] = page.eval_on_selector_all('#m-body .steps li', 'e => e.length')
    out['modal_ai'] = page.eval_on_selector('#m-ai', 'e => e.textContent.slice(0, 40)')
    out['dialog_overflow'] = page.evaluate("document.querySelector('.dialog').scrollWidth + '/' + document.querySelector('.dialog').clientWidth")
    page.screenshot(path='/workspace/tool-results/m-modal.png')
    page.click('#m-next'); page.wait_for_timeout(300)
    out['after_next'] = page.eval_on_selector('#m-title', 'e => e.textContent')
    page.keyboard.press('Escape'); page.wait_for_timeout(300)
    out['modal_closed'] = page.eval_on_selector('#modal', 'e => !e.classList.contains("open")')

    # guide
    page.click('.tab[data-f="all"]'); page.wait_for_timeout(200)
    page.click('a[href="#g-a"]'); page.wait_for_timeout(700)
    out['guide_open'] = page.eval_on_selector('#g-a', 'e => e.open')
    page.screenshot(path='/workspace/tool-results/m-guide.png')
    page.evaluate("document.getElementById('g-b').scrollIntoView()")
    page.wait_for_timeout(400)
    page.screenshot(path='/workspace/tool-results/m-guide2.png')
    out['body_overflow'] = page.evaluate("document.documentElement.scrollWidth + '/' + window.innerWidth")
    out['console_errors'] = errors
    out['failed_requests'] = failed

    # desktop
    ctx2 = b.new_context(viewport={'width': 1280, 'height': 900})
    p2 = ctx2.new_page()
    p2.goto('http://127.0.0.1:8899/index.html', wait_until='networkidle')
    out['desk_cols'] = p2.eval_on_selector('.grid', 'e => getComputedStyle(e).gridTemplateColumns')
    p2.screenshot(path='/workspace/tool-results/d-top.png')
    p2.click('.card'); p2.wait_for_timeout(600)
    p2.screenshot(path='/workspace/tool-results/d-modal.png')
    p2.keyboard.press('Escape')

    # 320px
    ctx3 = b.new_context(viewport={'width': 320, 'height': 700}, is_mobile=True, has_touch=True)
    p3 = ctx3.new_page()
    p3.goto('http://127.0.0.1:8899/index.html', wait_until='networkidle')
    out['w320_overflow'] = p3.evaluate("document.documentElement.scrollWidth + '/' + window.innerWidth")
    out['w320_cols'] = p3.eval_on_selector('.grid', 'e => getComputedStyle(e).gridTemplateColumns')
    p3.screenshot(path='/workspace/tool-results/m320.png')
    b.close()
srv.shutdown()
json.dump(out, open('/workspace/tool-results/check.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
