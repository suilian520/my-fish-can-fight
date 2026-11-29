# -*- coding: utf-8 -*-
"""fish_shark_v1 —— 重型投掷物 · 大白鲨

40x20 横长画布，Strict Left-Facing Side Profile（头朝左）。
体量比 fish_salted_v1（32x16）粗一圈：身更厚、背鳍更高、牙更狠。

减法原则，只用 6 个色块：
  深蓝灰背部 n / 亮白腹部 T / 纯白尖牙 H
  黑眼与鳃裂 K / 背鳍边缘 k / 口腔暗红 p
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


W, H = 40, 20
TOTAL = 4

PAL = {
    'K': (11, 18, 32),      # 1px 黑色描边
    'n': (51, 61, 71),      # 深蓝灰背部
    'k': (32, 40, 48),      # 背鳍边缘压深一档
    'T': (223, 249, 251),   # 亮白腹部
    'H': (255, 255, 255),   # 纯白尖牙
    'p': (192, 57, 43),     # 口腔暗红
}


def build(f):
    # 尾鳍摆动相位：0/-1/+1/0，四帧走完一个来回
    tail = [0, -1, 1, 0][f % 4]
    # 嘴的开合：微张 → 张大 → 合拢 → 微张
    jaw = [1, 2, 0, 1][f % 4]
    # 整体轻微起伏，模拟游动的身体波浪
    bob = [0, 1, 0, -1][f % 4]

    g = Grid(W, H)

    def R(x, y, w, h, c):
        g.rect(x, y + bob, w, h, c)

    # ══ 1. 尾鳍：月牙叉状，跟相位左右摆 ══
    # 尾柄先和身体连死，上叶下叶再从尾柄长出去，
    # 否则两片叶子会飘成右上角一块浮岛
    R(31, 9, 4, 5, 'n')
    # 上叶：从尾柄向右上斜出，y 逐段递减
    R(35, 7 + tail, 3, 3, 'n')
    R(37, 4 + tail, 2, 4, 'n')
    R(38, 2 + tail, 1, 3, 'n')
    # 下叶：从尾柄向右下斜出
    R(35, 12 - tail, 3, 3, 'n')
    R(37, 14 - tail, 2, 3, 'n')
    # 中间 y9~11 只留尾柄 —— 这个缺口就是月牙的"月" 

    # ══ 2. 背鳍：高耸三角，核心剪影锚点 ══
    R(17, 5, 6, 5, 'n')
    R(19, 2, 4, 4, 'n')
    R(20, 0, 2, 3, 'n')
    R(20, 0, 1, 2, 'k')            # 背鳍顶端压深

    # ══ 3. 鱼身：流线型，背部深蓝灰 / 腹部亮白，硬分界 ══
    # 背半部
    for x in range(4, 34):
        t = (x - 4) / 30.0
        # 中段最厚，头尾收窄
        top = 8 - int(round(2.6 * (1 - abs(t - 0.5) * 2)))
        R(x, top, 1, 7, 'n')
    # 腹半部：亮白高对比分界，分界线就是 y=13 这一行
    for x in range(5, 33):
        t = (x - 5) / 28.0
        bot = 14 + int(round(1.4 * (1 - abs(t - 0.5) * 2)))
        R(x, 13, 1, bot - 13, 'T')

    # ══ 4. 鳃裂：侧身 2 道深色短线 ══
    R(14, 10 + bob, 1, 4, 'K')
    R(16, 10 + bob, 1, 4, 'K')

    # ══ 5. 头部与嘴：左侧前端，随 jaw 开合 ══
    # 吻部：上缘逐格收窄，鲨鱼头是尖的不是方的
    R(0, 12, 1, 2, 'n')
    R(1, 11, 2, 4, 'n')
    R(3, 10, 2, 5, 'n')
    # 口腔：暗红压在牙后方，只做"里面有肉"的暗示
    if jaw > 0:
        R(4, 13, 1, 2, 'p')
    if jaw >= 2:
        R(3, 14, 2, 1, 'p')
    # 上颌
    R(0, 11 + bob, 5, 1, 'n')
    # 下颌
    R(0, 15 + jaw, 5, 1, 'T')

    # 尖牙：上颌一颗 2px 宽的粗牙（1px 会被描边吃成白点）
    # 位置压在吻部最前端，飞出去时第一眼看到的就是这颗牙
    R(1, 12, 2, 2, 'H')
    R(4, 12, 1, 2, 'H')           # 第二颗，中间留 1px 黑缝分隔
    if jaw >= 2:
        R(1, 14, 1, 1, 'H')       # 张大时下颌再露一颗

    # 眼睛：犀利的小黑点，贴在吻部后方
    R(7, 10 + bob, 2, 2, 'K')

    g.outline('K')
    return g


if __name__ == '__main__':
    for i in range(TOTAL):
        print('-- frame %d --' % i)
        for y, r in enumerate(build(i).rows()):
            print('%2d %s' % (y, r))
