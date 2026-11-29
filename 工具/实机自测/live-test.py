# -*- coding: utf-8 -*-
"""真浏览器实测：Playwright 驱动真输入，不是 dispatchEvent 假事件。

跑法：D:/python/python.exe live-test.py
"""
import sys, time, json
from playwright.sync_api import sync_playwright

TARGET = sys.argv[1] if len(sys.argv) > 1 else r'C:\Users\29747\Desktop\新建文件夹\fish-gameindex-pixel.html'
URL = 'file:' + '/' + TARGET.replace(chr(92), '/')
errs = []

with sync_playwright() as p:
    br = p.chromium.launch(channel='msedge', headless=True, args=['--disable-gpu'])
    pg = br.new_page(viewport={'width': 1000, 'height': 620})
    pg.on('pageerror', lambda e: errs.append('PAGEERROR ' + str(e)))
    pg.on('console', lambda m: errs.append('CONSOLE ' + m.type + ': ' + m.text) if m.type in ('error', 'warning') else None)
    pg.goto(URL)
    pg.wait_for_timeout(1500)

    def snap(tag):
        s = pg.evaluate("""() => ({frame: state.frame, over: state.over, fish: state.orbitFishes.length,
            biteT: state.biteT, leftDown: state.leftDown, proj: state.projectiles.length,
            pts: state.points, vis: document.visibilityState,
            diag: (window.__diag && __diag.errors.slice(-3)) || []})""")
        print('%-18s %s' % (tag, json.dumps(s, ensure_ascii=False)))
        return s

    a = snap('载入 1.5s')
    pg.wait_for_timeout(1200)
    b = snap('再等 1.2s')
    print('帧前进:', b['frame'] - a['frame'])

    box = pg.evaluate("()=>{const r=document.querySelector('canvas').getBoundingClientRect();return [r.left,r.top,r.width,r.height]}")
    cx, cy = box[0] + box[2] * 0.62, box[1] + box[3] * 0.42
    print('canvas 框', box, '点这里', round(cx), round(cy))

    # 按住左键 300ms 看是否蓄力，再松手看是否扔出去
    pg.mouse.move(cx, cy)
    pg.mouse.down(button='left')
    pg.wait_for_timeout(300)
    snap('按住左键 300ms')
    pg.mouse.up(button='left')
    pg.wait_for_timeout(120)
    s = snap('松手')
    print('>>> 投掷结果：弹道 +%d，篓 %d' % (s['proj'], s['fish']))

    # 连扔 8 次（含咬钩窗口时段）
    lost = 0
    for i in range(8):
        pg.wait_for_timeout(450)
        before = pg.evaluate("()=>state.projectiles.length")
        n_fish = pg.evaluate("()=>state.orbitFishes.length")
        if n_fish == 0:
            pg.evaluate("()=>addOrbitFish(FISH_TYPES[0], true)")
        pg.mouse.move(cx, cy)
        pg.mouse.down(button='left')
        pg.wait_for_timeout(120)
        pg.mouse.up(button='left')
        pg.wait_for_timeout(80)
        after = pg.evaluate("()=>state.projectiles.length")
        if after == before:
            lost += 1
            print('   第 %d 次没扔出去 (咬钩窗口=%s)' % (i + 1, pg.evaluate("()=>state.biteT>0")))
    print('>>> 8 次投掷丢失 %d 次' % lost)

    # 右键提竿
    pg.evaluate("()=>{state.biteT=12; state.perfectCount=0;}")
    pg.mouse.down(button='right')
    pg.wait_for_timeout(60)
    pg.mouse.up(button='right')
    pg.wait_for_timeout(60)
    print('>>> 右键提竿 perfectCount =', pg.evaluate("()=>state.perfectCount"))

    # 空格提竿
    pg.evaluate("()=>{state.biteT=12;}")
    pg.keyboard.press('Space')
    pg.wait_for_timeout(60)
    print('>>> 空格提竿 perfectCount =', pg.evaluate("()=>state.perfectCount"), 'biteT =', pg.evaluate("()=>state.biteT"))

    pg.screenshot(path='_live.png')
    br.close()

print('')
print('错误日志：', errs if errs else 'none')
