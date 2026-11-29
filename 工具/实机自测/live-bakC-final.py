# -*- coding: utf-8 -*-
"""bakC 终验：单人模式连扔 8 次 + 鱼是不是真的在转。"""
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
    print('开局:', pg.evaluate("()=>({duo:state.duo, fish:state.orbitFishes.length})"))
    pg.wait_for_timeout(4000)
    print('空等 4 秒:', pg.evaluate("()=>({fish:state.orbitFishes.length})"), '← 自动竿产鱼')
    pg.evaluate("()=>{window.__ok=0; const o=launchFish; window.launchFish=function(){const r=o.apply(this,arguments); if(r)window.__ok++; return r;};}")
    box = pg.evaluate("()=>{const r=document.querySelector('canvas').getBoundingClientRect();return [r.left,r.top,r.width,r.height]}")
    cx, cy = box[0] + box[2] * 0.62, box[1] + box[3] * 0.28
    rots = []
    for i in range(8):
        pg.mouse.move(cx, cy); pg.mouse.down(); pg.wait_for_timeout(110); pg.mouse.up(); pg.wait_for_timeout(60)
        r = pg.evaluate("()=>{const q=state.projectiles[0]; return q?{x:Math.round(q.x), rot:+q.rot.toFixed(2)}:null}")
        if r: rots.append(r)
        pg.wait_for_timeout(420)
    print('投掷成功 %d / 8' % pg.evaluate("()=>window.__ok"))
    print('飞行采样（x, rot）:', json.dumps(rots[:6], ensure_ascii=False))
    br.close()
