# -*- coding: utf-8 -*-
"""最暴力的玩家：每 220ms 真点一次左键，看篓会不会被掏空。"""
from playwright.sync_api import sync_playwright
TARGET = r'C:\Users\29747\Desktop\新建文件夹\fish-gameindex-pixel.html'
URL = 'file:' + '/' + TARGET.replace(chr(92), '/')
with sync_playwright() as p:
    br = p.chromium.launch(channel='msedge', headless=True, args=['--disable-gpu'])
    pg = br.new_page(viewport={'width': 1000, 'height': 620})
    pg.goto(URL); pg.wait_for_timeout(800)
    box = pg.evaluate("()=>{const r=document.querySelector('canvas').getBoundingClientRect();return [r.left,r.top,r.width,r.height]}")
    cx, cy = box[0] + box[2] * 0.60, box[1] + box[3] * 0.38
    empty, threw, hints = 0, 0, 0
    for i in range(60):
        pg.wait_for_timeout(400)
        s = pg.evaluate("()=>({fish:state.orbitFishes.length, proj:state.projectiles.length, over:state.over, hint:state.emptyHintT>0})")
        if s['over']: print('第%d 次前沉船' % (i+1)); break
        if s['hint']: hints += 1
        if s['fish'] == 0:
            empty += 1
        pg.mouse.move(cx, cy); pg.mouse.down(); pg.wait_for_timeout(90); pg.mouse.up(); pg.wait_for_timeout(50)
        if pg.evaluate("()=>state.orbitFishes.length") < s['fish'] or s['fish'] > 0:
            threw += 1
    print('点了 60 次 / 有效投掷 %d / 篓空 %d 次 / 提示 %d 次' % (threw, empty, hints))
    print(pg.evaluate("()=>({fish:state.orbitFishes.length, pts:state.points, frame:state.frame, over:state.over})"))
    br.close()
