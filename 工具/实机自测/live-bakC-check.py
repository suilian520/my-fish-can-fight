# -*- coding: utf-8 -*-
"""终验：单人模式下鱼有没有飞出去、有没有在转。"""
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
    pg.evaluate("()=>{ while(state.orbitFishes.length < 3) addOrbitFish(FISH_TYPES[0], true); }")
    box = pg.evaluate("()=>{const r=document.querySelector('canvas').getBoundingClientRect();return [r.left,r.top,r.width,r.height]}")
    cx, cy = box[0] + box[2] * 0.62, box[1] + box[3] * 0.28
    pg.mouse.move(cx, cy); pg.mouse.down(); pg.wait_for_timeout(120); pg.mouse.up()
    seq = []
    for i in range(5):
        pg.wait_for_timeout(40)
        seq.append(pg.evaluate("()=>{const q=state.projectiles[0]; return q?{x:Math.round(q.x), y:Math.round(q.y), rot:+q.rot.toFixed(2)}:null}"))
    print('单人模式飞行采样:', json.dumps(seq, ensure_ascii=False))
    pg.screenshot(path='_rot.png')
    br.close()
