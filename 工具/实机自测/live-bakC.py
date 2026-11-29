# -*- coding: utf-8 -*-
"""bakC 复测：单人/双人各扔一条，按旋转角抽帧看是否真的在翻滚。"""
import json
from playwright.sync_api import sync_playwright
TARGET = r'C:\Users\29747\Documents\deepseek-harness\default-workspace\TEMP\20261125-鱼游戏像素化\fish-pixel-v3-duo.bakC-132606.html'
URL = 'file:' + '/' + TARGET.replace(chr(92), '/')
with sync_playwright() as p:
    br = p.chromium.launch(channel='msedge', headless=True, args=['--disable-gpu'])
    for key, tag in [('1', 'solo'), ('2', 'duo')]:
        pg = br.new_page(viewport={'width': 960, 'height': 540})
        pg.on('pageerror', lambda e: print('PAGEERROR', e))
        pg.goto(URL); pg.wait_for_timeout(800)
        pg.keyboard.press(key); pg.wait_for_timeout(600)
        pg.evaluate("()=>{ while(state.orbitFishes.length < 3) addOrbitFish(FISH_TYPES[0], true); }")
        box = pg.evaluate("()=>{const r=document.querySelector('canvas').getBoundingClientRect();return [r.left,r.top,r.width,r.height]}")
        cx, cy = box[0] + box[2] * 0.55, box[1] + box[3] * 0.24
        pg.mouse.move(cx, cy); pg.mouse.down(); pg.wait_for_timeout(120); pg.mouse.up()
        samples = []
        for i in range(4):
            pg.wait_for_timeout(45)
            samples.append(pg.evaluate("""()=>{const q=state.projectiles[0];
                return q?{x:Math.round(q.x), y:Math.round(q.y), rot:+q.rot.toFixed(2)}:null}"""))
        print('[%s] 连续采样:' % tag, json.dumps(samples, ensure_ascii=False))
        pg.screenshot(path='_bc2_%s.png' % tag)
        pg.close()
    br.close()
