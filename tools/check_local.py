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
    page.wait_for_timeout(500)

    out['cards'] = page.eval_on_selector_all('.card', 'e => e.length')
    out['stage_chips'] = page.eval_on_selector_all('.stg', 'e => e.map(x => x.textContent)')
    out['stage_tags'] = page.eval_on_selector_all('.card .stage-tag', 'e => e.length')
    out['stage_tag_sample'] = page.eval_on_selector_all('.card .stage-tag', 'e => e.slice(0,3).map(x => x.textContent)')
    out['body_m'] = page.evaluate('document.body.scrollHeight')
    out['guide_m'] = page.evaluate("Math.round(document.getElementById('guide').getBoundingClientRect().height)")
    out['guide_top_m'] = page.evaluate("Math.round(document.getElementById('guide').getBoundingClientRect().top+scrollY)")
    out['flow_seen_m'] = page.evaluate("""() => {
        const r = document.getElementById('p-flow').getBoundingClientRect();
        return {h: Math.round(r.height), screens: +(r.height / window.innerHeight).toFixed(2)};
    }""")
    out['steps'] = page.eval_on_selector_all('.fstep h3', 'e => e.map(x => x.textContent)')
    out['asks'] = page.eval_on_selector_all('.ask', 'e => e.length')
    out['ask_copy'] = page.eval_on_selector_all('.ask .copy', 'e => e.length')
    out['more'] = page.eval_on_selector_all('details.more-i', 'e => e.length')
    out['strip'] = page.eval_on_selector_all('.strip a', 'e => e.map(x => x.textContent.trim())')
    out['body_overflow'] = page.evaluate("document.documentElement.scrollWidth + '/' + window.innerWidth")

    # stage filter: Stage 3 → 5종
    page.click('.stg[data-s="3"]')
    page.wait_for_timeout(250)
    out['stage3_visible'] = page.eval_on_selector_all('.card:not([hidden])', 'e => e.length')
    out['stage3_count_text'] = page.eval_on_selector('#count', 'e => e.textContent')
    # stage 3 + 리깅 필수
    page.click('.tab[data-f="1"]')
    page.wait_for_timeout(250)
    out['stage3_rig1_visible'] = page.eval_on_selector_all('.card:not([hidden])', 'e => e.length')
    out['stage3_rig1_names'] = page.eval_on_selector_all('.card:not([hidden]) h3', 'e => e.map(x => x.textContent)')
    page.click('.tab[data-f="all"]')
    page.click('.stg[data-s="all"]')
    page.wait_for_timeout(250)
    out['all_visible'] = page.eval_on_selector_all('.card:not([hidden])', 'e => e.length')

    # lazy images
    h = page.evaluate('document.body.scrollHeight')
    y = 0
    while y < h:
        y += 500
        page.evaluate('window.scrollTo(0, %d)' % y)
        page.wait_for_timeout(90)
        h = page.evaluate('document.body.scrollHeight')
    page.wait_for_timeout(2000)
    imgs = page.eval_on_selector_all('.card img', 'els => els.map(e => ({s:(e.currentSrc||"").split("/").pop(), ok: e.complete && e.naturalWidth>0, w:e.naturalWidth}))')
    out['img_total'] = len(imgs)
    out['img_ok'] = sum(1 for i in imgs if i['ok'])
    out['img_bad'] = [i['s'] for i in imgs if not i['ok']]
    out['img_size'] = sorted({i['w'] for i in imgs})

    # flow copy button
    page.evaluate("window.scrollTo(0,0)")
    page.evaluate("document.getElementById('p-flow').scrollIntoView({block:'start'})")
    page.wait_for_timeout(300)
    cps = page.query_selector_all('.ask .copy')
    cps[0].click()
    page.wait_for_timeout(250)
    out['flow_copy_label'] = cps[0].inner_text()
    page.screenshot(path=OUT + '/n-flow-m.png')

    # 더보기 열기
    page.evaluate("document.getElementById('p-spec').open = true")
    page.wait_for_timeout(300)
    page.evaluate("document.getElementById('p-symptom').open = true")
    page.wait_for_timeout(200)
    page.screenshot(path=OUT + '/n-more-m.png')

    # 모달 — 요르문간드 프롬프트
    page.evaluate('window.scrollTo(0,0)')
    page.click('#stoggle')
    page.wait_for_timeout(200)
    page.fill('#q', '요르문간드')
    page.wait_for_timeout(350)
    page.click('.card:not([hidden])')
    page.wait_for_timeout(600)
    out['modal_title'] = page.eval_on_selector('#m-title', 'e => e.textContent')
    out['modal_stage'] = page.eval_on_selector('#m-stage', 'e => e.textContent')
    out['modal_fields'] = page.eval_on_selector_all('#m-body h4', 'e => e.map(x => x.textContent)')
    pr = page.eval_on_selector('#m-pr', 'e => e.textContent')
    out['prompt_len'] = len(pr)
    out['prompt_head'] = pr.split('\n')[:5]
    out['prompt_has_file'] = 'models/stage10-요르문간드.glb' in pr
    out['prompt_has_bones'] = '20본' in pr
    out['prompt_has_out'] = 'out/stage10-요르문간드.fbx' in pr
    page.click('#m-body .prompt .copy')
    page.wait_for_timeout(300)
    out['modal_copy_label'] = page.eval_on_selector('#m-body .prompt .copy', 'e => e.textContent')
    out['clip_matches'] = page.evaluate("""() => navigator.clipboard.readText().then(t => t === document.getElementById('m-pr').textContent)""")
    out['dialog_overflow'] = page.evaluate("document.querySelector('.dialog').scrollWidth + '/' + document.querySelector('.dialog').clientWidth")
    page.screenshot(path=OUT + '/n-modal-m.png')
    page.keyboard.press('Escape')
    page.wait_for_timeout(250)

    # 코드 모델 모달 (불가사리 — Luau)
    page.fill('#q', '불가사리')
    page.wait_for_timeout(350)
    page.click('.card:not([hidden])')
    page.wait_for_timeout(500)
    out['code_modal'] = page.eval_on_selector('#m-title', 'e => e.textContent')
    out['code_prompt_head'] = page.eval_on_selector('#m-pr', 'e => e.textContent').split('\n')[0]
    out['code_has_luau'] = page.eval_on_selector_all('#m-body .code code', 'e => e.length')
    page.screenshot(path=OUT + '/n-modal-code-m.png')
    page.keyboard.press('Escape')
    page.wait_for_timeout(200)

    # 조개 모달 (Motor6D)
    page.fill('#q', '조개')
    page.wait_for_timeout(350)
    page.click('.card:not([hidden])')
    page.wait_for_timeout(500)
    out['shell_prompt_head'] = page.eval_on_selector('#m-pr', 'e => e.textContent').split('\n')[0]
    page.keyboard.press('Escape')
    page.wait_for_timeout(200)

    # 팽귄 모달 (새 레시피)
    page.fill('#q', '팽귄')
    page.wait_for_timeout(350)
    page.click('.card:not([hidden])')
    page.wait_for_timeout(500)
    out['penguin_bones'] = page.eval_on_selector('#m-body .bones', 'e => e.textContent')[:120]
    page.keyboard.press('Escape')
    page.wait_for_timeout(200)

    out['console_errors'] = errors
    out['failed_requests'] = failed

    # desktop
    ctx2 = b.new_context(viewport={'width': 1280, 'height': 900})
    p2 = ctx2.new_page()
    e2, f2 = [], []
    p2.on('console', lambda m: e2.append(m.type + ': ' + m.text) if m.type == 'error' else None)
    p2.on('pageerror', lambda e: e2.append('pageerror: ' + str(e)))
    p2.on('requestfailed', lambda r: f2.append(r.url))
    p2.goto('http://127.0.0.1:8899/index.html', wait_until='networkidle')
    p2.wait_for_timeout(500)
    out['body_d'] = p2.evaluate('document.body.scrollHeight')
    out['guide_d'] = p2.evaluate("Math.round(document.getElementById('guide').getBoundingClientRect().height)")
    out['flow_d'] = p2.evaluate("Math.round(document.getElementById('p-flow').getBoundingClientRect().height)")
    out['desk_overflow'] = p2.evaluate("document.documentElement.scrollWidth + '/' + window.innerWidth")
    out['desk_cards_row'] = p2.evaluate("getComputedStyle(document.getElementById('grid')).gridTemplateColumns.split(' ').length")
    p2.evaluate("document.getElementById('guide').scrollIntoView({block:'start'})")
    p2.wait_for_timeout(400)
    p2.screenshot(path=OUT + '/n-flow-d.png')
    p2.evaluate('window.scrollTo(0,0)')
    p2.wait_for_timeout(300)
    p2.screenshot(path=OUT + '/n-top-d.png')
    out['desk_errors'] = e2
    out['desk_failed'] = f2

    # 320px
    ctx3 = b.new_context(viewport={'width': 320, 'height': 700}, is_mobile=True, has_touch=True)
    p3 = ctx3.new_page()
    p3.goto('http://127.0.0.1:8899/index.html', wait_until='networkidle')
    out['w320_overflow'] = p3.evaluate("document.documentElement.scrollWidth + '/' + window.innerWidth")
    p3.screenshot(path=OUT + '/n-top-320.png')
    p3.evaluate("document.getElementById('p-flow').scrollIntoView({block:'start'})")
    p3.wait_for_timeout(300)
    p3.screenshot(path=OUT + '/n-flow-320.png')
    b.close()
srv.shutdown()
json.dump(out, open(OUT + '/check_new.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
