# -*- coding: utf-8 -*-
"""录双人版文件里『单人模式』的投掷动作。"""
import os
from playwright.sync_api import sync_playwright
TARGET = r'C:\Users\29747\Documents\deepseek-harness\default-workspace\TEMP\20261125-鱼游戏像素化\fish-pixel-v3-duo.html'
URL = 'file:' + '/' + TARGET.replace(chr(92), '/')
OUT = os.path.abspath('录像-双人版单人模式')
os.makedirs(OUT, exist_ok=True)
with sync_playwright() as p:
    br = p.chromium.launch(channel='msedge', headless=True, args=['--disable-gpu'])
    ctx = br.new_context(viewport={'width': 960, 'height': 540},
                         record_video_dir=OUT, record_video_size={'width': 960, 'height': 540})
    pg = ctx.new_page()
    pg.goto(URL); pg.wait_for_timeout(700)
    pg.keyboard.press('1'); pg.wait_for_timeout(900)
    pg.evaluate("()=>{ while(state.orbitFishes.length < 6) addOrbitFish(FISH_TYPES[0], true); }")
    box = pg.evaluate("()=>{const r=document.querySelector('canvas').getBoundingClientRect();return [r.left,r.top,r.width,r.height]}")
    cx, cy = box[0] + box[2] * 0.60, box[1] + box[3] * 0.22
    pg.mouse.move(cx, cy)
    for i in range(3):
        pg.mouse.down(); pg.wait_for_timeout(430); pg.mouse.up()
        pg.wait_for_timeout(760)
    pg.wait_for_timeout(300)
    path = pg.video.path()
    ctx.close(); br.close()
print('video:', path)
