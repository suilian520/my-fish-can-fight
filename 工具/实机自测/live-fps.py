# -*- coding: utf-8 -*-
"""实机测帧率：不同窗口尺寸/DPR 下，这游戏到底跑多少帧。
动画只有 10 帧，帧率一塌，短动画就看不见。"""
import json
from playwright.sync_api import sync_playwright
TARGET = r'C:\Users\29747\Desktop\新建文件夹\fish-gameindex-pixel.html'
URL = 'file:' + '/' + TARGET.replace(chr(92), '/')
CASES = [(960, 540, 1), (1440, 810, 1), (1920, 1080, 2)]
with sync_playwright() as p:
    br = p.chromium.launch(channel='msedge', headless=True, args=['--disable-gpu'])
    for w, h, dpr in CASES:
        pg = br.new_page(viewport={'width': w, 'height': h}, device_scale_factor=dpr)
        pg.goto(URL); pg.wait_for_timeout(1200)
        r = pg.evaluate("""() => new Promise(res => {
          const t = []; let last = performance.now(), n = 0;
          function tick() {
            const now = performance.now(); t.push(now - last); last = now;
            if (++n < 180) requestAnimationFrame(tick);
            else {
              t.sort((a, b) => a - b);
              const avg = t.reduce((a, b) => a + b, 0) / t.length;
              res({avg: +avg.toFixed(2), p50: +t[Math.floor(t.length*0.5)].toFixed(2),
                   p95: +t[Math.floor(t.length*0.95)].toFixed(2), max: +t[t.length-1].toFixed(2),
                   fps: +(1000/avg).toFixed(1), diagWorst: +(__diag.worst||0).toFixed(1)});
            }
          }
          requestAnimationFrame(tick);
        })""")
        fps_note = '流畅' if r['fps'] > 50 else ('掉帧' if r['fps'] > 25 else '幻灯片')
        print('%4dx%-5d dpr=%d  平均 %5.1f 帧/秒  p50 %5.1fms  p95 %6.1fms  最慢 %6.1fms  → %s'
              % (w, h, dpr, r['fps'], r['p50'], r['p95'], r['max'], fps_note))
        pg.close()
    br.close()
