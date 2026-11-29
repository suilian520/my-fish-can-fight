# -*- coding: utf-8 -*-
"""实测双人版文件里的『单人模式』：按 1 开局，看篓子和投掷。"""
import json
from playwright.sync_api import sync_playwright
TARGET = r'C:\Users\29747\Documents\deepseek-harness\default-workspace\TEMP\20261125-鱼游戏像素化\fish-pixel-v3-duo.html'
URL = 'file:' + '/' + TARGET.replace(chr(92), '/')
with sync_playwright() as p:
    br = p.chromium.launch(channel='msedge', headless=True, args=['--disable-gpu'])
    pg = br.new_page(viewport={'width': 1000, 'height': 620})
    pg.on('pageerror', lambda e: print('PAGEERROR', e))
    pg.goto(URL); pg.wait_for_timeout(900)
    pg.keyboard.press('1')          # 1 = 单人
    pg.wait_for_timeout(600)
    print('开局:', json.dumps(pg.evaluate(
        "()=>({duo:state.duo, mode:state.mode, fish:state.orbitFishes.length, proj:state.projectiles.length})"),
        ensure_ascii=False))
    pg.wait_for_timeout(6000)
    print('空等 6 秒后:', json.dumps(pg.evaluate(
        "()=>({fish:state.orbitFishes.length, fishTimer:Math.round(state.fishTimer), cd:state.fishCooldown})"),
        ensure_ascii=False), ' ← 自动竿还产不产鱼')
    box = pg.evaluate("()=>{const r=document.querySelector('canvas').getBoundingClientRect();return [r.left,r.top,r.width,r.height]}")
    cx, cy = box[0] + box[2] * 0.55, box[1] + box[3] * 0.28
    lost = 0
    for i in range(8):
        before = pg.evaluate("()=>({fish:state.orbitFishes.length, proj:state.projectiles.length})")
        pg.mouse.move(cx, cy); pg.mouse.down(); pg.wait_for_timeout(110); pg.mouse.up(); pg.wait_for_timeout(90)
        after = pg.evaluate("()=>({fish:state.orbitFishes.length, proj:state.projectiles.length})")
        ok = after['fish'] < before['fish'] or after['proj'] > before['proj']
        if not ok: lost += 1
        print('  第%d 次投掷：篓 %d→%d  弹道 %d→%d  %s' %
              (i + 1, before['fish'], after['fish'], before['proj'], after['proj'], 'OK' if ok else '没扔出去'))
        pg.wait_for_timeout(500)
    print('>>> 8 次里没扔出去 %d 次' % lost)
    print('>>> 角色投掷动作字段 throwAnim 存在吗：',
          pg.evaluate("()=>('throwAnim' in state) ? '有' : '没有（这文件没这功能）'"))
    br.close()
