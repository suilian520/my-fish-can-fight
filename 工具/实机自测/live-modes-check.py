# -*- coding: utf-8 -*-
"""两模式对比：单人该干净的干净了吗，双人该在的还在吗。"""
import json
from playwright.sync_api import sync_playwright
TARGET = r'C:\Users\29747\Documents\deepseek-harness\default-workspace\TEMP\20261125-鱼游戏像素化\fish-pixel-v3-duo.html'
URL = 'file:' + '/' + TARGET.replace(chr(92), '/')

def snap(pg):
    return pg.evaluate("""()=>({duo:state.duo,
      weeds:state.seaWeeds.length, planks:state.scrapPlanks.length,
      streaks:state.windStreaks.length, weather:state.weather,
      harpoons:state.harpoons.map(h=>h.phase).join(','),
      fish:state.orbitFishes.length, proj:state.projectiles.length,
      seaFish:state.seaFishes.length, frame:state.frame})""")

with sync_playwright() as p:
    br = p.chromium.launch(channel='msedge', headless=True, args=['--disable-gpu'])
    for key, tag in [('1', '单人'), ('2', '双人')]:
        pg = br.new_page(viewport={'width': 1000, 'height': 620})
        pg.on('pageerror', lambda e: print('PAGEERROR', e))
        pg.goto(URL); pg.wait_for_timeout(800)
        pg.keyboard.press(key); pg.wait_for_timeout(2500)
        print('\n[%s模式]' % tag, json.dumps(snap(pg), ensure_ascii=False))
        # 试投 4 次
        pg.evaluate("()=>{window.__ok=0; const o=launchFish; window.launchFish=function(){const r=o.apply(this,arguments); if(r)window.__ok++; return r;};}")
        box = pg.evaluate("()=>{const r=document.querySelector('canvas').getBoundingClientRect();return [r.left,r.top,r.width,r.height]}")
        cx, cy = box[0] + box[2] * 0.6, box[1] + box[3] * 0.2
        for i in range(4):
            pg.evaluate("()=>{ while(state.orbitFishes.length < 2) addOrbitFish(FISH_TYPES[0], true); }")
            pg.mouse.move(cx, cy); pg.mouse.down(); pg.wait_for_timeout(120); pg.mouse.up(); pg.wait_for_timeout(150)
        print('   投掷成功 %d / 4' % pg.evaluate("()=>window.__ok"))
        if tag == '双人':
            pg.keyboard.press('a'); pg.wait_for_timeout(200)
            print('   按 A 之后鱼叉状态:', pg.evaluate("()=>state.harpoons.map(h=>h.phase).join(',')"))
        pg.screenshot(path='_chk_%s.png' % ('solo' if tag == '单人' else 'duo'))
        pg.close()
    br.close()
