# -*- coding: utf-8 -*-
"""mermaidman_glide_green_v1 —— 滑翔绿超人（空中飞行敌怪）

44x32 横长画布，Strict Left-Facing Side Profile。
身体几乎水平，超人式俯冲滑翔：双臂前伸、双腿向后伸直。

动作结构、4 帧序列、披风摆动完全沿用 v1 —— 本次只做调色板替换：
肤色从偏老气的棕色 #c48a60 换成鲜明草绿 #7bed9f，
让角色更有活力，也跟深绿手套/靴子（#286c34）拉开明度差。

减法原则：只用 9 个色块，不加渐变、不加杂点。
  白发 H / 紫海星面罩 V / 亮橙上衣 O / 浅蓝贝壳 9
  亮蓝 M 扣 B / 黑腰带短裤 K / 深绿手套靴 v / 紫红披风 J
  草绿皮肤 L
"""
import math
from PIL import Image


class Grid:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = [[None] * w for _ in range(h)]

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def rect(self, x, y, w, h, c):
        for j in range(h):
            for i in range(w):
                self.set(x + i, y + j, c)

    def outline(self, c='K'):
        add = []
        for y in range(self.h):
            for x in range(self.w):
                if self.px[y][x] is not None:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < self.w and 0 <= ny < self.h and self.px[ny][nx] is not None:
                        add.append((x, y))
                        break
        for x, y in add:
            self.px[y][x] = c

    def rows(self):
        return [''.join(ch if ch else '.' for ch in row) for row in self.px]


W, H = 44, 32
TOTAL = 4

PAL = {
    'K': (11, 18, 32),      # 1px 描边黑
    'H': (255, 255, 255),   # 白发
    'V': (165, 94, 234),    # 紫海星面罩
    'O': (255, 159, 67),    # 亮橙上衣
    '9': (96, 166, 214),    # 浅蓝贝壳胸饰
    'B': (0, 168, 255),     # 亮蓝 M 腰带扣
    'v': (40, 108, 52),     # 深绿手套 / 长靴
    'J': (150, 52, 56),     # 紫红披风
    'L': (123, 237, 159),   # 草绿皮肤（原棕色肤色 #c48a60 的替代）
    'n': (51, 61, 71),      # 深灰蓝短裤（和描边区分开）
}


def build(f):
    bob = [0, -1, -1, 0][f % 4]
    wave = [0, 1, 2, 1][f % 4]
    g = Grid(W, H)

    def R(x, y, w, h, c):
        g.rect(x, y + bob, w, h, c)

    # ══ 1. 披风：一整片从肩背向右上翻卷。每行起点连续渐变，
    #      不再跳行 —— 跳行会变成百叶窗条纹。波浪用正弦调起点。 ══
    # 角色是水平俯冲，披风就该横着往后扬，不是竖着翘
    for y in range(6, 17):
        k = (y - 6) / 10.0
        curl = int(round(2 * math.sin((k * 2.6 + wave * 1.7) * math.pi)))
        x0 = 35 + curl
        w = 7 - int(round(abs(k - 0.45) * 4))     # 中间最宽，上下收边
        R(x0, y, max(3, w), 1, 'J')

    # ══ 2. 躯干：斜平行四边形，从肩(左高)向臀(右低)俯冲 ══
    for y in range(10, 21):
        k = (y - 10) / 10.0
        x0 = 15 + int(round(k * 7))
        x1 = 31 + int(round(k * 7))
        R(x0, y, x1 - x0, 1, 'O')

    # 贝壳胸饰（跟着躯干斜率走）
    R(23, 12, 3, 3, '9')
    R(26, 13, 3, 3, '9')
    g.set(25, 13 + bob, 'K')

    # 黑腰带（贴躯干下沿）
    for y in range(21, 24):
        k = (y - 10) / 10.0
        x0 = 15 + int(round(k * 7))
        x1 = 31 + int(round(k * 7))
        R(x0, y, x1 - x0, 1, 'K')
    R(24, 21, 4, 3, 'B')                  # 亮蓝 M 扣
    g.set(25, 22 + bob, 'K')

    # ══ 3. 双腿向后下方并拢 ══
    for y in range(24, 28):
        k = (y - 24) / 4.0
        x0 = 30 + int(round(k * 6))
        R(x0, y, 12 - int(round(k * 4)), 1, 'n')
    R(33, 27, 7, 3, 'v')                  # 深绿长靴
    R(39, 27, 3, 2, 'v')

    # ══ 4. 双臂向前上方伸出（超人飞行） ══
    for i in range(16):
        R(2 + i, 12 - (1 if i > 9 else 0), 1, 5, 'v')
    R(0, 11, 3, 5, 'v')                   # 拳头

    # ══ 5. 头：面朝左，压在肩前方 ══
    R(6, 7, 10, 11, 'L')
    R(7, 6, 8, 2, 'L')                    # 额头前突

    # 白发
    R(10, 3, 7, 3, 'H')
    R(12, 2, 4, 1, 'H')
    R(8, 5, 3, 2, 'H')

    # 紫色海星面罩（五角简化）
    R(8, 9, 7, 2, 'V')
    R(6, 11, 11, 2, 'V')
    R(9, 13, 5, 2, 'V')
    g.set(8, 10 + bob, 'V')
    g.set(13, 10 + bob, 'V')

    # 紫星下沿露一只眼（侧脸只能看到一只）
    R(8, 14, 2, 2, 'K')
    g.set(8, 14 + bob, 'H')

    # 嘴
    R(7, 17, 3, 1, 'K')

    g.outline('K')
    return g


if __name__ == '__main__':
    for i in range(TOTAL):
        print('-- frame %d --' % i)
        for y, r in enumerate(build(i).rows()):
            print('%2d %s' % (y, r))
