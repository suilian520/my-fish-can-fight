# -*- coding: utf-8 -*-
"""fish_puffer_v1 —— 投掷物 · 刺豚

28x28 紧凑圆润画布，Strict Left-Facing Side Profile（头朝左）。
圆鼓鼓球状身体 + 外圈短刺 + 嘟嘴，四帧做吸气鼓胀循环。

减法原则，只用 5 个色块：
  金黄背部 Y / 深黄过渡 s / 米白腹部 Q / 亮黄刺尖 h / 黑眼与描边 K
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


W, H = 28, 28
TOTAL = 4

PAL = {
    'K': (11, 18, 32),      # 1px 黑色描边
    'Y': (255, 209, 102),   # 金黄背部
    's': (225, 177, 44),    # 深黄过渡（背脊下半）
    'Q': (255, 233, 168),   # 米白腹部
}


def build(f):
    # 吸气鼓胀：0 松 → 1 鼓 → 2 最鼓 → 3 回缩
    puff = [0, 1, 1, 0][f % 4]
    # 刺跟着一起张合
    spike_len = [1, 2, 2, 1][f % 4]

    g = Grid(W, H)
    cx, cy = 14.0, 15.0
    rx, ry = 10.5 + puff * 0.7, 10.0 + puff * 0.7

    # ══ 1. 圆润身体：上半金黄，下半米白，分界是一条横线 ══
    for y in range(H):
        for x in range(W):
            dx = (x + 0.5 - cx) / rx
            dy = (y + 0.5 - cy) / ry
            d = dx * dx + dy * dy
            if d <= 1.0:
                # 深黄只留 1px 做分界过渡；3px 宽会读成"腰带"
                if y + 0.5 < cy - 0.5:
                    g.set(x, y, 'Y')
                elif y + 0.5 < cy + 0.5:
                    g.set(x, y, 's')
                else:
                    g.set(x, y, 'Q')

    # ══ 2. 尖刺：外圈每 30° 一根，沿法线往外顶 ══
    # 上下（垂直方向）的刺留长，左右（水平方向）的刺留短 ——
    # 等长的放射状刺会读成太阳光芒，长短交替才像河豚
    for deg in range(0, 360, 30):
        # 正右 0°（及两侧 30°/330°）留给尾鳍，长刺会长在尾巴上面
        if deg < 25 or deg > 335:
            continue
        a = math.radians(deg)
        vert = abs(math.sin(a))          # 1=正上/正下, 0=正左/正右
        ln = spike_len + (1 if vert > 0.6 else 0)
        for step in range(1, ln + 1):
            r = 1.0 + step * 0.12
            x = int(round(cx + math.cos(a) * rx * r - 0.5))
            y = int(round(cy + math.sin(a) * ry * r - 0.5))
            g.set(x, y, 'Q' if step == ln else 's')

    # ══ 3. 尾鳍：右侧短小扇形 —— 有没有这片，"鱼"和"仙人球"的分界就在这 ══
    # 尾柄先和身体重叠 2px，否则扇形会飘成右侧一块孤岛
    # 尾鳍用深黄 s：和身体的亮黄 Y 同色会彻底糊成一块，
    # 只靠 1px 黑边分界在 28px 的尺寸下根本看不出来
    g.rect(22, 14, 3, 4, 's')      # 尾柄，和身体重叠 2px
    g.rect(25, 11, 2, 3, 's')      # 上扇
    g.set(26, 9, 'Y')              # 扇尖亮黄，透光感
    g.rect(25, 18, 2, 3, 's')      # 下扇
    g.set(26, 20, 'Y')
    # y14~16 中间不给填充 —— 上下扇之间这个缺口就是"扇形"的扇骨缝，
    # 填满会变成身体右侧长出来的一块方砖

    # ══ 4. 侧鳍：中下部一个朝右下的小三角 ══
    # 深黄做主体、顶端一点亮黄，才像一片有厚度的鳍而不是一道划痕
    g.rect(8, 17, 4, 1, 's')
    g.rect(9, 18, 3, 1, 's')
    g.rect(10, 19, 2, 1, 's')
    g.set(11, 20, 's')
    g.set(8, 16, 'Y')

    # ══ 5. 眼睛：3x3 切两个角变成圆的，配 1px 高光 ══
    for ex in (8, 13):
        g.rect(ex, 10, 3, 3, 'Q')
        g.set(ex, 10, None)            # 左上切角
        g.set(ex + 2, 12, None)        # 右下切角
        g.rect(ex + 1, 11, 1, 2, 'K')  # 黑瞳偏左，"盯着你"
        g.set(ex, 11, 'Q')             # 白色高光

    # ══ 6. 嘟嘴：必须顶到椭圆外面才算"嘟"出来，画在身体里就是一块贴纸 ══
    g.rect(1, 16, 4, 4, 'Y')
    g.rect(1, 17, 1, 2, 'Y')
    g.rect(2, 18, 2, 1, 'K')      # 一条横缝当嘴

    g.outline('K')
    return g


if __name__ == '__main__':
    for i in range(TOTAL):
        print('-- frame %d --' % i)
        for y, r in enumerate(build(i).rows()):
            print('%2d %s' % (y, r))
