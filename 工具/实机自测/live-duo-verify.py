# -*- coding: utf-8 -*-
"""双人版文件：单人模式投掷 10 连 + 出手点位置 + 截图；再验双人模式没坏。"""
import json
from playwright.sync_api import sync_playwright
TARGET = r'C:\Users\29747\Documents\deepseek-harness\default-workspace\TEMP\20261125-鱼游戏像素化\fish-pixel-v3-duo.html'
URL = 'file:' + '/' + TARGET.replace(chr(92), '/')

def run(pg, mode_key, tag, shot_prefix):
    pg.goto(URL); pg.wait_for_timeout(900)
    pg.keyboard.press(mode_key); pg.wait_for_timeout(700)
    # 包一层 launchFish 计数器，避免"弹道数不变"这种误判
    pg.evaluate("""()=>{window.__n=0; window.__ok=0; window.__spawn=[];
      const old = launchFish;
      window.launchFish = function(){ const r = old.apply(this, arguments);
        window.__n++; if (r) window.__ok++;
        if (r) { const p = state.projectiles[state.projectiles.length-1];
                 window.__spawn.push([Math.round(p.x), Math.round(p.y)]); }
        return r; }; }""")
    info = pg.evaluate("()=>({duo:state.duo, fish:state.orbitFishes.length})")
    print('\n[%s] duo=%s 开局篓=%d' % (tag, info['duo'], info['fish']))
    pg.wait_for_timeout(2500)
    box = pg.evaluate("()=>{const r=document.querySelector('canvas').getBoundingClientRect();return [r.left,r.top,r.width,r.height]}")
    cx, cy = box[0] + box[2] * 0.55, box[1] + box[3] * 0.26
    for i in range(10):
        pg.evaluate("()=>{ while(state.orbitFishes.length < 2) addOrbitFish(FISH_TYPES[0], true); }")
        pg.mouse.move(cx, cy); pg.mouse.down(); pg.wait_for_timeout(120); pg.mouse.up()
        pg.wait_for_timeout(120)
        if i == 4:
            pg.screenshot(path='_%s_飞行.png' % shot_prefix)
        pg.wait_for_timeout(300)
    r = pg.evaluate("()=>({n:window.__n, ok:window.__ok, spawn:window.__spawn.slice(0,3), fish:state.orbitFishes.length})")
    print('[%s] 投掷调用 %d 次，成功 %d 次；出手点样本 %s' % (tag, r['n'], r['ok'], r['spawn']))
    pg.screenshot(path='_%s_全景.png' % shot_prefix)

with sync_playwright() as p:
    br = p.chromium.launch(channel='msedge', headless=True, args=['--disable-gpu'])
    pg = br.new_page(viewport={'width': 1000, 'height': 620})
    pg.on('pageerror', lambda e: print('PAGEERROR', e))
    run(pg, '1', '单人模式', 'solo')
    run(pg, '2', '双人模式', 'duo')
    br.close()
