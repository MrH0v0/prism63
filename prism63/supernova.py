"""Afterlight. One edit map drives both the voices and the expanding ejecta."""

from bisect import bisect_right
from math import cos, exp, sin

from . import cues

FPS = cues.FPS
COUNT = cues.COUNT
PASSES = cues.PASSES
TITLE = "supernova.mp4"
WORK = cues.WORK / "supernova"
LABELS = dict(cues.LABELS, light="体积星云")
REPRISE_START = 564
DEFAULT_QUALITY = 0.55
GROUPS = [
    (120, "light"),
    (24, "silk ink type plasma"),
    (18, "oil woodcut cranes stars"),
    (24, "light"),
    (12, "mesh glass mercury soap comets cel manga papercut"),
    (6, "typecase blossom porcelain pencil foil deco pearls butterflies"),
    (
        4,
        "lanterns aurora constellation slices blueprint board neon arcade studs blocks lava cathedral",
    ),
    (3, "thread chalk lino newsprint comic daisies streamers pearl"),
    (
        2,
        "plot xray radar scope matrix tape bayer diodes codec thermal ultraviolet opart julia tessera strata vinyl dunes eclipse",
    ),
    (
        1,
        "silk comets stars neon type plasma board aurora constellation arcade chalk ink cranes oil pearls butterflies foil lanterns lava cathedral julia thermal ultraviolet eclipse",
    ),
    (120, "light"),
]

CUTS = []
FIRST = {}
LENGTH = {}
f = 0
for duration, styles in GROUPS:
    for style in styles.split():
        CUTS.append((f, style, duration))
        FIRST.setdefault(style, f)
        LENGTH.setdefault(style, duration)
        f += duration
times = [i for i, name, length in CUTS]
REPRISE = [name for _, name, length in CUTS if length == 1]
assert f == COUNT and FIRST.keys() == cues.FIRST.keys()
assert len(REPRISE) == len(set(REPRISE)) == 24
assert [i for i, name, length in CUTS if length == 1] == list(range(REPRISE_START, 588))


def cue(i):
    start, name, duration = CUTS[bisect_right(times, i) - 1]
    return name, start, start + duration


def ease(a, b, x):
    z = max(0, min(1, (x - a) / (b - a)))
    return z * z * (3 - 2 * z)


def scene(i, offset=0.5):
    name, at, end = cue(i)
    duration = end - at
    t = (i + offset) / FPS
    a = max(0, t - 3.0)
    pinch = ease(1.76, 2.94, t)
    if t < 3.0:
        scale = (0.262 + 0.039 * ease(0, 2, t) + 0.005 * sin(t * 6.8)) * (
            1.0 - 0.968 * pinch**2
        )
    else:
        # The dolly recedes as the expanding shell fills the frame.
        scale = (
            0.013
            + 0.175 * (1 - exp(-1.22 * a))
            + 0.275 * (1 - exp(-0.088 * a))
            + 0.021 * ease(8, 22, a)
        )
        scale += 0.071 * ease(21.26, 22.67, a) - 0.181 * ease(22.61, 25.81, a)
    cx = (
        0.5
        - 0.036 * (1 - ease(0, 2.8, t))
        + 0.006 * sin(0.36 * a)
        + 0.0019 * sin(74.0 * a) * exp(-a * 3)
    )
    cy = 0.51 - 0.011 * cos(0.28 * a) + 0.0021 * sin(53.0 * a) * exp(-a * 3)
    return dict(
        sec=t,
        clock=t,
        t=a,
        R=20 * scale,
        H=0.0,
        cam=100.0,
        slope=0.2,
        eye=0.0,
        yaw=0.0,
        aspect=2.0,
        center=cx,
        horizon=cy,
        level=1.0,
        pinch=pinch,
        blast=1.0 if t >= 3.0 else 0.0,
        kind=PASSES.index(name),
        frameIndex=i,
        beat=(i + offset - at) / FPS,
        phase=(i + offset - at) / duration,
    )
