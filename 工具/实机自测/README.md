# 实机自测脚本

这些脚本是改完代码之后用来**在真浏览器里验证**的，不是单元测试。

为什么不做单元测试：这个游戏的 bug 几乎都长在“人眼看到的时序”上——
鱼有没有出现、篓子有没有减、动画有没有帧。用 `dispatchEvent` 造假事件测不出来，
必须由浏览器发**真实鼠标事件**（CDP 级别），否则测的是假的。

## 环境

```bash
pip install playwright
python -m playwright install msedge      # 或 channel='chrome'
```

脚本里用的是 `channel='msedge'`，换成 `chrome` 一样能跑。

## 脚本清单

| 脚本 | 验证什么 |
|---|---|
| `live-test.py` | 冒烟：投掷 8 次是否都成功、右键/空格提竿是否生效 |
| `live-soak.py` | 40 秒负载：每 500ms 扔一次，看会不会在某帧突然扔不出去 |
| `live-spam.py` | 极端连点（220ms / 400ms 一档），看篓子够不够供 |
| `live-fps.py` | 三档分辨率下的帧率与 p95 帧耗时 |
| `live-modes-check.py` | 单人 / 双人两套模式的关键状态对比（海草、风线、鱼叉、投掷） |
| `live-bakC-check.py` | 投掷物是否存在、`rot` 是否在累加（旋转飞行） |
| `live-bakC-handoff.py` | 起手 8 帧期间篓数量是否已在同一帧 -1 |
| `live-bakC-rec.py` / `live-bakC-rec2.py` | 录屏，出 WebM 给 GIF 用 |
| `live-duo-verify.py` | 双人版两模式各 10 次投掷成功率 |
| `live-throw-nums.py` | 把 18 帧投掷动作的位移 / 角度逐帧打出来 |
| `live-record.py` | 通用录屏 |

## 换目标文件

脚本顶部的 `TARGET` 是硬编码路径，改成你自己机器上的路径即可：

```python
TARGET = r'..\游戏\我的鱼会打人.html'
URL = 'file:' + '/' + TARGET.replace(chr(92), '/')
```

## 判定标准

- 投掷：`launchFish()` 的返回值计数，比“弹道数组长度”可靠
  （弹道可能在两帧之间命中并消失，长度不变会被误判成失败）
- 动画：读 `state.projectiles[0].rot` 与 `x` 的序列，两者都必须单调推进
- 篓计数：`state.orbitFishes.length`，在 `mouseup` 后立刻读，别等 100ms
