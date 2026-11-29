# -*- coding: utf-8 -*-
"""fish_salted_v1 —— 投掷物 · 高浓度生化臭味咸鱼

32x16 横长画布，Strict Left-Facing Side Profile（头朝左）。
干瘪修长、略带僵硬弧度的陈年发霉鱼身 + 灵魂臭气波纹。

减法原则，只用 7 个色块：
  干褐鱼身 w / 泛黄腹部 r / 霉绿斑 g / 深褐斑 f
  毒绿臭气 L / 黄绿臭气 Y / 死鱼眼白 T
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


W, H = 32, 16
TOTAL = 4

PAL = {
    'K': (11, 18, 32),      # 1px 深色描边
    'w': (138, 108, 74),    # 干褐鱼身（腌过头）
    'r': (176, 122, 84),    # 泛黄腹部
    'g': (74, 122, 52),     # 霉绿斑
    'f': (61, 43, 31),      # 深褐斑点
    'L': (123, 237, 159),   # 毒绿臭气
    'Y': (255, 209, 102),   # 黄绿臭气
    'T': (223, 249, 251),   # 死鱼眼白
}


def build(f):
    sag = [0, 1, 0, -1][f % 4]        # 鱼身僵硬摆动
    drift = [0, 1, 2, 1][f % 4]       # 臭气飘相位
    g = Grid(W, H)

    def R(x, y, w, h, c):
        g.rect(x, y, w, h, c)

    # ══ 2. 尾鳍：干枯分叉，叉口要够宽才读得出"分" ══
    R(25, 7, 2, 6, 'w')               # 尾柄
    R(27, 4, 3, 3, 'w')               # 上叉
    R(30, 3, 1, 2, 'f')               # 上叉尖端枯掉
    R(27, 11, 3, 3, 'w')              # 下叉
    R(30, 13, 1, 2, 'f')

    # ══ 3. 鱼身：干瘪修长，背线中段塌陷出僵硬的弧 ══
    # 背线：头尾高、中段低，塌 1px 就有"腌干"的味
    for x in range(8, 25):
        t = (x - 8) / 16.0
        dip = 1 if 0.28 < t < 0.72 else 0
        R(x, 7 + dip + sag, 1, 1, 'w')
    R(8, 8 + sag, 17, 3, 'w')         # 身主体
    R(9, 11 + sag, 15, 1, 'r')        # 泛黄腹部
    R(10, 12 + sag, 13, 1, 'r')

    # ══ 4. 斑点：霉绿 + 深褐，稀而准，不是噪点 ══
    R(12, 9 + sag, 2, 1, 'g')
    R(18, 8 + sag, 1, 2, 'g')
    R(21, 10 + sag, 2, 1, 'g')
    R(15, 10 + sag, 1, 1, 'f')
    R(20, 9 + sag, 1, 1, 'f')
    R(23, 8 + sag, 1, 1, 'f')

    # ══ 5. 鱼头：朝左，吻部前突，下颌下垂 ══
    R(3, 7 + sag, 6, 5, 'w')
    R(2, 8 + sag, 1, 3, 'w')          # 吻突
    R(3, 11 + sag, 5, 1, 'r')         # 下颌泛黄

    # 死鱼眼：翻白眼，眼白偏大，黑瞳贴角
    R(4, 8 + sag, 2, 2, 'T')
    g.set(4, 8 + sag, 'K')

    # 干瘪的嘴缝
    R(2, 11 + sag, 2, 1, 'K')

    g.outline('K')

    # ══ 6. 灵魂臭气：画在 outline 之后，1px 细丝不加黑边 ══
    # 天空是浅蓝，黄绿在它上面自带对比，加黑边反而糊成一条毛毛虫
    # 2px 厚 + 紧贴背线：1px 在 32px 宽的画布上必然断成虚线，
    # 离背线太远又读成"鱼上方三个符号"而不是"这条鱼在冒臭气"
    # 形状硬编码成 ~ 折线，不用 sin —— 32px 画布上 sin 的频率没法同时
    # 做到"看得出是一整波"和"不糊成栅栏"
    WAVES = [
        (4,  [(0, 1), (1, 0), (2, 0), (3, 1), (4, 2), (5, 2), (6, 1)], 'Y', 0),
        (14, [(0, 2), (1, 1), (2, 1), (3, 2), (4, 2), (5, 1), (6, 0)], 'L', 1),
        (23, [(0, 1), (1, 0), (2, 0), (3, 1), (4, 1), (5, 0)], 'Y', 2),
    ]
    for bx, pts, col, ph in WAVES:
        shift = [0, 1, 1, 0][(drift + ph) % 4]
        for dx, dy in pts:
            g.rect(bx + dx, 2 + dy + shift, 1, 2, col)
    return g


if __name__ == '__main__':
    for i in range(TOTAL):
        print('-- frame %d --' % i)
        for y, r in enumerate(build(i).rows()):
            print('%2d %s' % (y, r))
