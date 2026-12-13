"""Continuous camera and cloud curves, in scene time."""

from math import exp

PASSES = [
    "pixel",
    "light",
    "type",
    "mesh",
    "cel",
    "ink",
    "arcade",
    "stars",
    "plot",
    "oil",
    "pencil",
    "glass",
    "woodcut",
    "blocks",
    "comic",
    "neon",
    "foil",
    "thread",
    "thermal",
    "blueprint",
    "strata",
    "matrix",
    "bayer",
    "radar",
    "pearl",
    "newsprint",
    "ultraviolet",
    "lino",
]


def ease(a, b, t):
    u = min(1, max(0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def lens(s):
    # Constant velocity at the splices. Each method sees the same evolving geometry.
    x = max(0, s - 0.75)
    t = 0.432 * x + 0.0091 * x * x
    a = 1 - exp(-0.11 * t)
    radius = 0.02 + 3.32 * (1 - exp(-2.35 * t)) + 7.3 * a + 1.54 * ease(5, 16, t)
    height = 1.7 * (1 - exp(-3 * t)) + 11.8 * a
    reveal = ease(22.31, 23.68, s)
    cam = 35.6 + 1.63 * ease(1, 22, s)
    eye = 1.13 + 1.04 * ease(0, 20, s)
    horizon = 0.249 - 0.035 * ease(0.7, 13, s) + 0.156 * reveal
    span = 14.13 + 7.31 * (1 - exp(-0.181 * t)) + 10.05 * reveal
    yaw = -0.183 + 0.014 * s - 0.058 * reveal
    center = 0.5 + 0.182 * reveal
    flash = 0 if s < 0.75 else 5.2 * exp(-13.7 * x) + 0.057 * exp(-5 * x)
    level = 0 if s < 0.75 else 0.81 + 0.19 * exp(-0.115 * t)
    return dict(
        sec=s,
        t=t,
        cam=cam,
        slope=span / cam,
        center=center,
        horizon=horizon,
        yaw=yaw,
        flash=flash,
        eye=eye,
        level=level,
        aperture=reveal,
        R=radius,
        H=height,
    )
