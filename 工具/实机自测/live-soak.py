# -*- coding: utf-8 -*-
"""40 秒真浏览器泡测：每 500ms 真点一次左键，记录每次投掷是否生效。"""
import sys, json
from playwright.sync_api import sync_playwright

TARGET = r'C:\Users\29747\Desktop\新建文件夹\fish-gameindex-pixel.html'
URL = 'file:' + '/' + TARGET.replace(chr(92), '/')
errs = []
with sync_playwright() as p:
    br = p.chromium.launch(channel='msedge', headless=True, args=['--disable-gpu'])
    pg = br.new_page(viewport={'width': 1000, 'height': 620})
    pg.on('pageerror', lambda e: errs.append('PAGEERROR ' + str(e)))
    pg.goto(URL); pg.wait_for_timeout(800)
    box = pg.evaluate("()=>{const r=document.querySelector('canvas').getBoundingClientRect();return [r.left,r.top,r.width,r.height]}")
    cx, cy = box[0] + box[2] * 0.62, box[1] + box[3] * 0.40
    lost, rows = 0, []
    for i in range(78):
        pg.wait_for_timeout(500)
        before = pg.evaluate("()=>({proj:state.projectiles.length, fish:state.orbitFishes.length, bite:state.biteT>0, over:state.over, pts:state.points, frame:state.frame})")
        if before['over']:
            rows.append('第%02d 次前就沉船了' % (i + 1)); break
        if before['fish'] == 0:
            rows.append('第%02d 次篓空（不能扔是对的）' % (i + 1))
            continue
        pg.mouse.move(cx, cy)
        pg.mouse.down(button='left'); pg.wait_for_timeout(110); pg.mouse.up(button='left')
        pg.wait_for_timeout(60)
        after = pg.evaluate("()=>state.projectiles.length")
        ok = after > before['proj'] or before['proj'] > 0
        if after == before['proj'] and before['proj'] == 0:
            lost += 1
            rows.append('第%02d 次 没扔出去  咬钩=%s 篓=%d 帧=%d' % (i + 1, before['bite'], before['fish'], before['frame']))
    s = pg.evaluate("()=>({frame:state.frame, pts:state.points, over:state.over, fish:state.orbitFishes.length, killed:state.score, diag:(window.__diag&&__diag.errors.slice(-3))||[]})")
    print(json.dumps(s, ensure_ascii=False))
    for r in rows: print(r)
    print('丢失投掷：%d' % lost)
    print('错误：', errs if errs else 'none')
    br.close()
