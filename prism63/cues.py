"""The 63 first appearances and the 24 single-frame recapitulation, counted from zero."""

from bisect import bisect_right
from pathlib import Path

from scipy.interpolate import PchipInterpolator

from . import timeline as old

WORK = Path("output")
FPS = 24
COUNT = 708
TITLE = "prism63.mp4"
REPRISE_START = 540
DEFAULT_QUALITY = 0.79
# The opening dot and the return to natural light do not add to the tally.
NEW = [
    "typecase",
    "plasma",
    "papercut",
    "blossom",
    "comets",
    "silk",
    "mercury",
    "porcelain",
    "pearls",
    "deco",
    "cranes",
    "studs",
    "manga",
    "board",
    "cathedral",
    "butterflies",
    "xray",
    "slices",
    "constellation",
    "scope",
    "diodes",
    "tape",
    "soap",
    "chalk",
    "codec",
    "aurora",
    "lava",
    "tessera",
    "daisies",
    "opart",
    "julia",
    "dunes",
    "streamers",
    "vinyl",
    "lanterns",
    "eclipse",
]
PASSES = old.PASSES + NEW
# Characterisation belongs to a cut, not a new simulation.
GROUPS = [
    (30, "light", "体积火云"),
    (
        18,
        "type typecase mesh plasma cel papercut ink blossom",
        "字符雨 活字 天幕线框 等离子 赛璐璐 剪纸 水墨 樱吹雪",
    ),
    (
        12,
        "arcade comets stars silk plot mercury porcelain oil pearls pencil glass deco",
        "像素 烟花 点云 光丝 函数曲线 液态银 青花瓷 油画 珠群 铅笔 切面 装饰艺术",
    ),
    (
        8,
        "woodcut cranes blocks studs comic manga neon board foil cathedral thread butterflies",
        "木版画 纸鹤 体素 积木 波普 黑白漫画 霓虹 电路 金箔 彩窗 十字绣 蝶群",
    ),
    (
        6,
        "thermal xray blueprint slices strata constellation matrix scope bayer diodes",
        "热像 透视片 蓝图 层析 等高线 星图 二进制 示波器 抖色 发光阵列",
    ),
    (
        3,
        "radar tape pearl soap newsprint chalk ultraviolet lino",
        "雷达 录像带 珠光 皂膜 网点 粉笔 紫外 胶版",
    ),
    (
        2,
        "codec aurora lava tessera daisies opart julia dunes streamers vinyl lanterns eclipse",
        "信号错位 极光 熔岩 马赛克 花海 欧普 分形 沙丘 彩带 黑胶 天灯 日蚀",
    ),
]
CUES = [(0, "pixel")]
LABELS = {}
LENGTH = {}
FIRST = {}
f = 18
for d, names, labels in GROUPS:
    for name, label in zip(names.split(), labels.split(), strict=True):
        CUES.append((f, name))
        LABELS[name] = label
        LENGTH[name] = d
        FIRST[name] = f
        f += d
assert len(FIRST) == 63 and set(FIRST) == set(PASSES[1:]) and f == 540
REPRISE = "stars silk plasma neon type board scope mercury studs blocks arcade pearls butterflies cranes comets aurora lanterns oil lava foil cathedral constellation cel eclipse".split()
assert len(set(REPRISE)) == len(REPRISE) == 24 and all(a in FIRST for a in REPRISE)
CUES.extend((f + i, name) for i, name in enumerate(REPRISE))
CUES.extend([(564, "light"), (COUNT, None)])
times = [i for i, _ in CUES]


def cue(i):
    j = bisect_right(times, i) - 1
    return CUES[j][1], times[j], times[j + 1]


# Smooth time map. At the end of the one-second sprint the dolly has six seconds
# left, so the shock is still in phase with the flex of the chair.
clock = PchipInterpolator(
    [0, 0.75, 2.0, 5.0, 8.0, 11.0, 14.0, 18.0, 20.0, 23.5, 25.0, 29.5],
    [0, 0.75, 2.45, 5.65, 8.85, 11.6, 13.96, 16.30, 17.47, 20.0, 21.5, 26.0],
)


def scene(i, offset=0.33):
    s = (i + offset) / FPS
    v = old.lens(float(clock(s)))
    name, start, end = cue(i)
    v.update(
        kind=PASSES.index(name),
        clock=s,
        frameIndex=i,
        beat=s - start / FPS,
        phase=(i + offset - start) / (end - start),
    )
    return v


if __name__ == "__main__":
    print(len(FIRST), len(NEW), len(REPRISE), COUNT / FPS)
    for i, n in enumerate(FIRST):
        print(i + 1, FIRST[n], n, LABELS[n], PASSES.index(n))
