# -*- coding: utf-8 -*-
"""实机录屏：真鼠标玩 6 秒，把投掷动作全程录下来。"""
import os
from playwright.sync_api import sync_playwright
TARGET = r'C:\Users\29747\Desktop\新建文件夹\fish-gameindex-pixel.html'
URL = 'file:' + '/' + TARGET.replace(chr(92), '/')
OUT = os.path.abspath('录像')
os.makedirs(OUT, exist_ok=True)
with sync_playwright() as p:
    br = p.chromium.launch(channel='msedge', headless=True, args=['--disable-gpu'])
    ctx = br.new_context(viewport={'width': 960, 'height': 540},
                         record_video_dir=OUT, record_video_size={'width': 960, 'height': 540})
    pg = ctx.new_page()
    pg.goto(URL); pg.wait_for_timeout(1000)
    box = pg.evaluate("()=>{const r=document.querySelector('canvas').getBoundingClientRect();return [r.left,r.top,r.width,r.height]}")
    cx, cy = box[0] + box[2] * 0.55, box[1] + box[3] * 0.26
    pg.mouse.move(cx, cy)
    for i in range(4):
        pg.mouse.down(); pg.wait_for_timeout(420); pg.mouse.up()
        pg.wait_for_timeout(700)
    pg.wait_for_timeout(400)
    path = pg.video.path() if pg.video else None
    ctx.close(); br.close()
print('video:', path)
