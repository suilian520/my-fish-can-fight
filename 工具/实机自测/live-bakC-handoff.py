# -*- coding: utf-8 -*-
"""验：扔一条，头顶那条离开 → 篓数量同一帧减一 → 弧线划到出手点。"""
import json
from playwright.sync_api import sync_playwright
TARGET = r'C:\Users\29747\Documents\deepseek-harness\default-workspace\TEMP\20261125-鱼游戏像素化\fish-pixel-v3-duo.bakC-132606.html'
URL = 'file:' + '/' + TARGET.replace(chr(92), '/')
with sync_playwright() as p:
    br = p.chromium.launch(channel='msedge', headless=True, args=['--disable-gpu'])
    pg = br.new_page(viewport={'width': 960, 'height': 540})
    pg.on('pageerror', lambda e: print('PAGEERROR', e))
    pg.goto(URL); pg.wait_for_timeout(800)
    pg.keyboard.press('1'); pg.wait_for_timeout(600)
    pg.evaluate("()=>{ while(state.orbitFishes.length < 6) addOrbitFish(FISH_TYPES[0], true); }")
    box = pg.evaluate("()=>{const r=document.querySelector('canvas').getBoundingClientRect();return [r.left,r.top,r.width,r.height]}")
    cx, cy = box[0] + box[2] * 0.62, box[1] + box[3] * 0.30
    before = pg.evaluate("()=>state.orbitFishes.length")
    pg.mouse.move(cx, cy); pg.mouse.down(); pg.wait_for_timeout(120); pg.mouse.up()
    rows = []
    for i in range(7):
        pg.wait_for_timeout(35)
        rows.append(pg.evaluate("""()=>{const q=state.projectiles[0];
          return {篓:state.orbitFishes.length, handoff:q?q.handoff:null,
                  x:q?Math.round(q.x):null, rot:q?+q.rot.toFixed(2):null}}"""))
        if i in (1, 3):
            pg.screenshot(path='_ho_%d.png' % i)
    print('抛出前篓 =', before)
    for i, r in enumerate(rows):
        print(' +%3dms  %s' % (i * 35, json.dumps(r, ensure_ascii=False)))
    br.close()
