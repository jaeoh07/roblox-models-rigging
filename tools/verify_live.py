# -*- coding: utf-8 -*-
"""라이브 사이트(https://jaeoh07.github.io/roblox-models-rigging/) 검증.

카드 63장 · 썸네일 63/63 · Stage 필터 · 검색 · 모달 프롬프트 · 복사 · 가로 넘침 · 콘솔 에러.
"""
import json
import sys

from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else 'https://jaeoh07.github.io/roblox-models-rigging/'
OUT = '/workspace/tool-results'
res = {}

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                        is_mobile=True, has_touch=True)
    ctx.grant_permissions(['clipboard-read', 'clipboard-write'])
    pg = ctx.new_page()
    errs, failed = [], []
    pg.on('console', lambda m: errs.append(m.type + ': ' + m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.on('requestfailed', lambda r: failed.append(r.url + ' ' + str(r.failure)))
    resp = pg.goto(URL, wait_until='networkidle')
    res['status'] = resp.status
    res['title'] = pg.title()
    pg.wait_for_timeout(700)
    res['cards'] = pg.eval_on_selector_all('.card', 'e=>e.length')
    res['stage_tags'] = pg.eval_on_selector_all('.card .stage-tag', 'e=>e.length')
    res['overflow_m'] = pg.evaluate("document.documentElement.scrollWidth+'/'+window.innerWidth")

    h = pg.evaluate('document.body.scrollHeight')
    y = 0
    while y < h:
        y += 600
        pg.evaluate('window.scrollTo(0,%d)' % y)
        pg.wait_for_timeout(80)
        h = pg.evaluate('document.body.scrollHeight')
    pg.wait_for_timeout(2500)
    imgs = pg.eval_on_selector_all('.card img', 'els=>els.map(e=>({s:(e.currentSrc||"").split("/").pop(),ok:e.complete&&e.naturalWidth>0,w:e.naturalWidth}))')
    res['img_total'] = len(imgs)
    res['img_ok'] = sum(1 for i in imgs if i['ok'])
    res['img_bad'] = [i['s'] for i in imgs if not i['ok']]
    res['img_w'] = sorted({i['w'] for i in imgs})

    pg.evaluate('window.scrollTo(0,0)')
    pg.wait_for_timeout(300)
    pg.click('.stg[data-s="7"]')
    pg.wait_for_timeout(300)
    res['stage7'] = pg.eval_on_selector_all('.card:not([hidden])', 'e=>e.length')
    pg.click('.tab[data-f="3"]')
    pg.wait_for_timeout(300)
    res['stage7_code'] = pg.eval_on_selector_all('.card:not([hidden]) h3', 'e=>e.map(x=>x.textContent)')
    pg.click('.tab[data-f="all"]')
    pg.click('.stg[data-s="all"]')
    pg.wait_for_timeout(300)
    res['all'] = pg.eval_on_selector_all('.card:not([hidden])', 'e=>e.length')

    pg.click('#stoggle')
    pg.wait_for_timeout(200)
    pg.fill('#q', '요르문간드')
    pg.wait_for_timeout(400)
    res['search_hits'] = pg.eval_on_selector_all('.card:not([hidden]) h3', 'e=>e.map(x=>x.textContent)')
    pg.click('.card:not([hidden])')
    pg.wait_for_timeout(700)
    res['modal_title'] = pg.eval_on_selector('#m-title', 'e=>e.textContent')
    res['modal_stage'] = pg.eval_on_selector('#m-stage', 'e=>e.textContent')
    pr = pg.eval_on_selector('#m-pr', 'e=>e.textContent')
    res['prompt_ok'] = ('models/stage10-요르문간드.glb' in pr) and ('20본' in pr) and ('out/stage10-요르문간드.fbx' in pr)
    pg.click('#m-body .prompt .copy')
    pg.wait_for_timeout(400)
    res['copy'] = pg.evaluate("navigator.clipboard.readText().then(t=>t===document.getElementById('m-pr').textContent)")
    res['dialog_overflow'] = pg.evaluate("document.querySelector('.dialog').scrollWidth+'/'+document.querySelector('.dialog').clientWidth")
    pg.keyboard.press('Escape')
    pg.wait_for_timeout(300)
    pg.evaluate('window.scrollTo(0,0)')
    pg.wait_for_timeout(300)
    pg.screenshot(path=OUT + '/live-top-m.png')
    res['errors'] = errs
    res['failed'] = failed

    ctx2 = b.new_context(viewport={'width': 1280, 'height': 900})
    p2 = ctx2.new_page()
    e2 = []
    p2.on('console', lambda m: e2.append(m.type + ': ' + m.text) if m.type == 'error' else None)
    p2.on('pageerror', lambda e: e2.append('pageerror: ' + str(e)))
    p2.goto(URL, wait_until='networkidle')
    p2.wait_for_timeout(600)
    res['desk_overflow'] = p2.evaluate("document.documentElement.scrollWidth+'/'+window.innerWidth")
    res['desk_cards'] = p2.eval_on_selector_all('.card', 'e=>e.length')
    p2.screenshot(path=OUT + '/live-top-d.png')
    res['desk_errors'] = e2
    b.close()

print(json.dumps(res, ensure_ascii=False, indent=1))
