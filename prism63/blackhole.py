"""The Last Orbit | one camera and one edit map shared with the music."""

from bisect import bisect_right

from scipy.interpolate import PchipInterpolator

from . import cues

FPS = cues.FPS
COUNT = cues.COUNT
PASSES = cues.PASSES
TITLE = "blackhole.mp4"
WORK = cues.WORK / "blackhole"
LABELS = dict(cues.LABELS, light="引力透镜")
REPRISE_START = 540
DEFAULT_QUALITY = 0.55

GROUPS = [
    (96, "light"),
    (24, "ink type silk plasma"),
    (48, "light"),
    (12, "oil woodcut manga cranes stars mesh"),
    (48, "light"),
    (6, "comets glass foil papercut pencil porcelain mercury soap"),
    (
        4,
        "typecase lanterns blossom butterflies pearls deco aurora constellation neon cel arcade board",
    ),
    (
        3,
        "cathedral studs blocks lava pearl comic thread chalk lino newsprint daisies streamers plot blueprint xray radar scope matrix tape diodes",
    ),
    (
        2,
        "slices bayer codec thermal ultraviolet opart julia tessera strata vinyl dunes eclipse",
    ),
    (
        1,
        "woodcut oil silk stars type plasma xray comets mesh glass mercury pearl ink typecase cranes butterflies neon constellation aurora lava julia thermal ultraviolet eclipse",
    ),
    (144, "light"),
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
assert [i for i, name, length in CUTS if length == 1] == list(
    range(REPRISE_START, REPRISE_START + FPS)
)


def cue(i):
    start, name, duration = CUTS[bisect_right(times, i) - 1]
    return name, start, start + duration


# All lengths are in units of gate height. Angle is unwrapped.
keys = [
    # t     x     y    shadow  roll   elevation  orbit radius / azimuth    star radius
    (0, 0.712, 0.451, 0.133, -0.166, 0.137, 1.118, 2.881, 0.144),
    (2, 0.684, 0.465, 0.151, -0.129, 0.169, 0.953, 2.934, 0.148),
    (4, 0.664, 0.476, 0.166, -0.084, 0.217, 0.823, 3.037, 0.136),
    (7, 0.633, 0.502, 0.166, 0.044, 0.225, 0.720, 3.171, 0.124),
    (8.5, 0.612, 0.521, 0.182, 0.097, 0.25, 0.655, 3.223, 0.114),
    (10, 0.6, 0.545, 0.201, 0.151, 0.285, 0.596, 3.323, 0.102),
    (13, 0.557, 0.578, 0.217, 0.217, 0.316, 0.463, 3.709, 0.085),
    (14.6, 0.528, 0.568, 0.237, 0.191, 0.314, 0.409, 4.285, 0.073),
    (16.5, 0.464, 0.526, 0.198, 0.106, 0.263, 0.356, 5.425, 0.060),
    (18, 0.448, 0.464, 0.186, -0.061, 0.231, 0.333, 6.647, 0.056),
    (19.5, 0.506, 0.451, 0.188, -0.173, 0.164, 0.318, 8.351, 0.049),
    (21.5, 0.514, 0.503, 0.201, -0.281, 0.202, 0.289, 11.573, 0.044),
    (22.5, 0.484, 0.483, 0.208, -0.294, 0.224, 0.274, 13.825, 0.040),
    (23.5, 0.509, 0.492, 0.213, -0.268, 0.232, 0.264, 16.476, 0.039),
    (24.5, 0.5, 0.5, 0.226, -0.208, 0.205, 0.239, 19.941, 0.024),
    (25, 0.5, 0.5, 0.24, -0.162, 0.17, 0.20, 22.223, 0.006),
    (26, 0.5, 0.5, 0.229, -0.092, 0.128, 0.106, 26.235, 0.001),
    (28.7, 0.5, 0.5, 0.157, 0.082, 0.105, 0.07, 35.0, 0.001),
    (29.5, 0.5, 0.5, 0.147, 0.104, 0.103, 0.07, 37.0, 0.001),
]
path = PchipInterpolator([v[0] for v in keys], [v[1:] for v in keys])


def scene(i, offset=0.5):
    name, start, end = cue(i)
    s = (i + offset) / FPS
    x, y, B, roll, mu, dist, ang, sz = map(float, path(s))

    def ease(lo, hi):
        v = max(0.0, min(1.0, (s - lo) / (hi - lo)))
        return v * v * (3 - 2 * v)

    zoom = 1.0 + 0.325 * (ease(23.28, 25.1) - ease(25.12, 28.17))
    B *= zoom
    dist *= zoom
    sz *= zoom * (1.0 + 0.32 * ease(17.0, 23.1))
    return {
        "sec": s,
        "clock": s,
        "t": s,
        "center": x,
        "horizon": y,
        "R": B * 20.0,
        "H": 0.0,
        "slope": 0.2,
        "eye": 0.0,
        "cam": 100.0,
        "yaw": 0.0,
        "aspect": 2.0,
        "level": 1.0,
        "kind": PASSES.index(name),
        "beat": (i + offset - start) / FPS,
        "frameIndex": i,
        "phase": (i + offset - start) / (end - start),
        "roll": roll,
        "incl": mu,
        "orbitR": dist,
        "starA": ang,
        "starSize": sz,
    }
