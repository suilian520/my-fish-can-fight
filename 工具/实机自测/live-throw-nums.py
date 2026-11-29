# -*- coding: utf-8 -*-
"""把投掷 18 帧里人物位移/竿角度/鱼位置逐帧打出来。"""
from playwright.sync_api import sync_playwright
TARGET = r'C:\Users\29747\Desktop\新建文件夹\fish-gameindex-pixel.html'
URL = 'file:' + '/' + TARGET.replace(chr(92), '/')
with sync_playwright() as p:
    br = p.chromium.launch(channel='msedge', headless=True, args=['--disable-gpu'])
    pg = br.new_page(viewport={'width': 960, 'height': 540})
    pg.goto(URL); pg.wait_for_timeout(900)
    print('帧 | throwAnim | swing | 人物前倾px | 竿角度rad | 空中鱼x')
    pg.evaluate("()=>{window.__log=[]; const _r=requestAnimationFrame; }")
    box = pg.evaluate("()=>{const r=document.querySelector('canvas').getBoundingClientRect();return [r.left,r.top,r.width,r.height]}")
    cx, cy = box[0] + box[2] * 0.6, box[1] + box[3] * 0.2
    pg.mouse.move(cx, cy); pg.mouse.down(); pg.wait_for_timeout(300); pg.mouse.up()
    for i in range(9):
        s = pg.evaluate("""()=>{const ta=state.throwAnim; const k= ta>0? 1-ta/18:0;
          const sw= ta>0? Math.sin(Math.min(1,k*1.25)*Math.PI):0;
          const ck= state.leftDown? Math.min(1,state.chargeTime/35):0;
          return {ta:+ta, sw:+sw.toFixed(2), lean: Math.round(sw*26)-Math.round(ck*11),
                  rod: +(-ck*0.6 + sw*0.95).toFixed(2),
                  px: state.projectiles[0]? Math.round(state.projectiles[0].x):null};}""")
        print('%2d | %9d | %5.2f | %10d | %9.2f | %s' % (i, s['ta'], s['sw'], s['lean'], s['rod'], s['px']))
        pg.wait_for_timeout(30)
    br.close()
