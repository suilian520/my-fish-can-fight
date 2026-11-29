# -*- coding: utf-8 -*-
"""fish_flying_v1 —— 轻型高速投掷物 · 小飞鱼

32x20 横长画布，Strict Left-Facing Side Profile（头朝左）。
纤细梭形鱼身 + 一对展开的滑翔翼状胸鳍 + 燕尾分叉尾鳍。

减法原则，只用 5 个色块：
  天蓝背 B / 浅蓝翼 9 / 银白腹 T / 亮青脉 F / 描边与眼 K
"""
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


W, H = 32, 20
TOTAL = 4

PAL = {
    'K': (11, 18, 32),      # 1px 黑色描边
    'B': (0, 168, 255),     # 天蓝背部
    '9': (96, 166, 214),    # 浅蓝翅膀
    'T': (223, 249, 251),   # 银白腹部
    'F': (29, 209, 161),    # 亮青鳍脉
}


def build(f):
    # 振翅相位：0 平展 → 1 上扬 → 2 下压 → 3 恢复
    wing = [0, -2, 2, 0][f % 4]
    lean = [0, -1, -1, 0][f % 4]

    g = Grid(W, H)

    def R(x, y, w, h, c):
        g.rect(x, y, w, h, c)

    # ══ 1. 燕尾尾鳍：向左开口的剪刀，上叉长下叉短 ══
    R(26, 9, 3, 3, 'B')            # 尾柄，和身体重叠
    # 上叉：一路斜向右上
    R(28, 8, 2, 2, 'B')
    R(29, 5, 2, 3, 'B')
    g.set(31, 4, 'B')
    # 下叉：斜向右下，比上叉短一截
    R(28, 11, 2, 2, 'B')
    R(29, 13, 2, 4, 'B')
    g.set(31, 16, 'B')
    # y10 这一行留给剪刀口

    # ══ 2. 梭形鱼身：头窄尾窄中段厚 ══
    for x in range(4, 27):
        t = (x - 4) / 22.0
        thick = 2 + int(round(3 * (1 - abs(t - 0.45) * 1.8)))
        top = 9 - thick // 2 + lean
        R(x, top, 1, thick // 2 + 1, 'B')
        R(x, top + thick // 2 + 1, 1, thick - thick // 2, 'T')

    # ══ 3. 滑翔翼状胸鳍：最关键的锚点 ══
    # 每一行给 (起点 x, 宽度)，从翼根往上逐行变宽再收窄，
    # 得到"前缘陡、后缘缓、翼尖在右上"的翼形；
    # 用等宽梯形会读成帆或旗子
    WING = [
        (14, 3), (14, 5), (13, 8), (13, 10), (14, 11),
        (16, 10), (19, 7), (21, 4), (23, 2),
    ]
    for i, (x0, w) in enumerate(WING):
        y = 8 + lean + wing // 2 - i
        R(x0, y, w, 1, '9')
    # 翼脉：银白斜线，比亮青更贴"半透明"的观感
    for px_, py_ in ((16, 6), (17, 5), (19, 4), (20, 3)):
        g.set(px_, py_ + lean + wing // 2, 'T')

    # 下翼：小一号，反向
    LOWER = [(14, 3), (13, 5), (14, 5), (16, 3)]
    for i, (x0, w) in enumerate(LOWER):
        y = 13 + lean - wing // 2 + i
        R(x0, y, w, 1, '9')

    # ══ 4. 机灵的小眼睛 ══
    R(7, 9 + lean, 2, 2, 'K')
    g.set(7, 9 + lean, 'T')

    # ══ 5. 尖嘴 ══
    g.set(3, 10 + lean, 'B')
    g.set(2, 10 + lean, 'B')

    g.outline('K')
    return g


if __name__ == '__main__':
    for i in range(TOTAL):
        print('-- frame %d --' % i)
        for y, r in enumerate(build(i).rows()):
            print('%2d %s' % (y, r))
