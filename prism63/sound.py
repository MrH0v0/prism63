"""Prism 63 — original stereo score and effects. No samples required."""

import math

import numpy as np
import soundfile as sf
from scipy import ndimage, signal

from .cues import COUNT, CUES, FPS, WORK

RATE = 48000
SEC = COUNT / FPS
PI = 2 * np.pi
rnd = np.random.default_rng(63063)
out = WORK
out.mkdir(exist_ok=True)


def timebase(seconds):
    return np.arange(round(RATE * seconds), dtype=np.float64) / RATE


T = timebase(SEC)


def curves(t, *pairs):
    return np.interp(t, pairs[::2], pairs[1::2])


def sat(x):
    return np.clip(x, 0.0, 1.0)


def smooth(a, b, t):
    x = sat((t - a) / (b - a))
    return x * x * (3 - 2 * x)


def ramp(t, a, b):
    return smooth(0, a, t) * smooth(t[-1], t[-1] - b, t)


def osc(t, f, p=0):
    return np.sin(PI * f * t + p)


def sweep(f):
    return np.sin(PI / RATE * np.cumsum(f))


def filt(x, frequency, kind="lowpass", order=3):
    return signal.sosfilt(
        signal.butter(order, frequency, fs=RATE, btype=kind, output="sos"), x, axis=0
    )


def norm(x):
    return x / (np.mean(x**2) ** 0.5 + 1e-9)


def noise(t, lo, hi, order=3):
    return norm(filt(rnd.normal(size=len(t)), [lo, hi], "bandpass", order))


def wander(t, hz):
    k = np.arange(0, t[-1] + 1 / hz, 1 / hz)
    return np.interp(t, k, rnd.uniform(-1, 1, len(k)))


fx = np.zeros((len(T), 2))
music = fx.copy()
room = fx.copy()
air = fx.copy()


def add(track, start, x, vol=1.0, pan=0.0):
    pos = int(round(RATE * start))
    n = min(len(x), len(track) - pos)
    if n <= 0:
        return
    pan = np.array([math.sqrt(1.0 - pan), math.sqrt(1.0 + pan)])
    track[pos : pos + n] += x[:n, None] * pan[None, :] * vol


def verb(track, duration, cut, delay=0.04):
    t = timebase(duration)
    mono = track.mean(axis=1)
    result = np.zeros_like(track)
    for i in range(2):
        ir = (
            noise(t, 160.0, cut, 2)
            * np.exp(-t * 6.3 / duration)
            * smooth(delay, delay + 0.025, t)
        )
        ir += (
            0.21
            * noise(t, 70.0, 700.0, 2)
            * np.exp(-t * 4.6 / duration)
            * smooth(0.01, 0.07, t)
        )
        ir /= np.sqrt(sum(ir * ir))
        result[:, i] = signal.oaconvolve(mono, ir)[: len(mono)]
    return result


# Short, pitched switch impacts followed by the softer reset of the key.
def key(start, pitch, level, pan):
    for delay, a, offset in ((0, 1, 1), (0.012, 0.45, 0.62), (0.063, 0.39, 1.34)):
        t = timebase(0.128)
        crack = (
            noise(t, 1150, 7300) * np.exp(-t * 459) * 0.54
            + noise(t, 380, 2400) * np.exp(-t * 131) * 0.27
        )
        ring = sum(
            w * osc(t, f * pitch * offset, rnd.random()) * np.exp(-t * d)
            for f, w, d in [
                (193, 0.53, 82),
                (387, 0.37, 110),
                (730, 0.34, 143),
                (1448, 0.38, 241),
                (3280, 0.22, 265),
            ]
        )
        add(
            room,
            start + delay,
            (crack + ring) * ramp(t, 0.00035, 0.005),
            level * a,
            pan,
        )


# Bowed, detuned glass resonances.
def glass(start, f, amp, pan, length=3.8):
    t = timebase(length)
    x = np.zeros_like(t)
    for j, (mul, weight) in enumerate(
        [(1, 1), (1.003, 0.32), (2.006, 0.31), (3.088, 0.084), (4.173, 0.031)]
    ):
        x += weight * osc(t, f * mul, 0.3 * j) * np.exp(-(1.28 + 0.56 * j) * t)
    add(music, start, x * ramp(t, 0.004, 0.32), amp, pan)


# Chord beds. Each voice has independent bowing, pitch drift, and harmonic falloff.
def ensemble(at, duration, notes, gain, attack, release, edge=0.0):
    t = timebase(duration)
    env = ramp(t, attack, release)
    for i, f in enumerate(notes):
        for detune, pan in [(-0.0032, -0.74), (0.0029, 0.79), (0.00013, 0.0)]:
            f0 = f * (1.0 + detune)
            phase = (
                PI
                / RATE
                * np.cumsum(
                    f0
                    * (
                        1
                        + 0.0017 * wander(t, 2.8)
                        + 0.00136 * osc(t, 4.83 + 0.14 * i, rnd.uniform(0, PI))
                    )
                )
            )
            phase += rnd.uniform(0, PI)
            x = np.sin(phase)
            g = env * (0.91 + 0.088 * wander(t, 3.5))
            for k in range(2, 8):
                x += (
                    np.sin(k * phase + 0.31 * k)
                    * ((0.7 + edge) ** 0.55 / k**1.48)
                    * (0.24 + (0.76 + edge) * g)
                )
            x = x * g
            add(music, at, x, gain * (0.81 if i > 2 else 1.0), pan)


# Reversed breath into a near vacuum.
def rush(start, duration, weight, pan=0, reverse=False):
    t = timebase(duration)
    v = t / duration
    e = np.exp(-6.0 * (v if reverse else (1 - v)))
    wind = (
        0.63 * noise(t, 70, 270)
        + 0.22 * noise(t, 370, 1180)
        + 0.084 * noise(t, 2100, 7100)
    )
    add(fx, start, wind * e * ramp(t, 0.017, 0.034), weight, pan)


def pressure(at, duration, fund, gain):
    t = timebase(duration)
    phase = PI * (fund * t + 2.38 * (1 - np.exp(-31 * t)) + 0.65 * (1 - np.exp(-3 * t)))
    env = ramp(t, 0.009, min(1.6, duration * 0.49)) * (0.52 + 0.62 * np.exp(-t * 2.6))
    y = np.sin(phase) + 0.37 * np.sin(phase * 2) + 0.136 * np.sin(phase * 3.017)
    add(air, at, gain * (y + 0.33 * noise(t, 28, 85)) * env)


def boom(at, strength, pan, bite):
    t = timebase(5.21)
    wall = np.exp(-t * 0.85)
    hit = np.exp(-t * 5.2)
    fast = np.exp(-t * 33.0)
    low = noise(t, 33, 116) * (0.75 * wall + 0.65 * hit)
    middle = noise(t, 121, 376) * (0.39 * wall + 0.83 * hit)
    high = (
        noise(t, 400, 1850) * (0.43 * hit + 0.59 * fast)
        + noise(t, 1100, 6530) * fast * 0.69
    )
    x = low + middle + bite * high
    x *= ramp(t, 0.002, 0.5) * (1 + 0.37 * wander(t, 11.3))
    add(air, at, np.tanh(0.88 * x), strength, pan)


# Tuned, accelerating pulses. Every accent is addressed by the corresponding picture frame.
def note(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def mallet(start, keyno, level, pan, life=0.49, wood=0):
    f = note(keyno)
    t = timebase(life)
    harm = [(1.0, 1.0), (2.004, 0.35), (3.006, 0.154), (4.015, 0.062), (5.12, 0.07)]
    s = sum(w * osc(t, k * f) * np.exp(-(3.1 + k) * t / life) for k, w in harm)
    s += wood * 0.61 * noise(t, 920.0, 5810.0) * np.exp(-233 * t)
    add(music, start, s * ramp(t, 0.0017, 0.034), level, pan)


def chip(start, keyno, level, pan):
    t = timebase(0.172)
    f = note(keyno)
    phase = f * t + 0.18 * np.sin(t * 11.0)
    y = 1.8 * (np.mod(phase, 1.0) < 0.28) - 0.504
    y = filt(y, 5100.0, "lowpass")
    y = np.round(y * 18) / 18
    add(music, start, y * ramp(t, 0.002, 0.06) * np.exp(-5.2 * t), level, pan)


def thud(start, v, keyno=38):
    t = timebase(0.714)
    f = note(keyno)
    sound = sweep(f + 176 * np.exp(-t * 48.0) + 39 * np.exp(-t * 11.0))
    sound += 0.23 * noise(t, 79.0, 294.0) + 0.197 * noise(t, 733.0, 3888.0) * np.exp(
        -t * 68
    )
    add(
        room, start, np.tanh(sound * 1.3) * np.exp(-6.31 * t) * ramp(t, 0.002, 0.093), v
    )


def bow(start, dur, tones, v, a=0.4, b=0.6, brilliance=0.2):
    ensemble(start, dur, [note(k) for k in tones], v, a, b, brilliance)


def brass(start, dur, keys, gain):
    t = timebase(dur)
    for j, k in enumerate(keys):
        f = note(k)
        a = (
            PI
            / RATE
            * np.cumsum(f * (1.0 - 0.039 * np.exp(-12.0 * t) + 0.0022 * wander(t, 4.7)))
        )
        sig = np.zeros_like(t)
        for h in range(1, 14):
            sig += np.sin(h * a + 0.18 * h) * np.exp(-h * 0.186) / math.sqrt(h)
        y = ramp(t, 0.117, 1.32) * (0.63 + 0.37 * np.exp(-t * 1.74)) * sig
        add(music, start, y, gain, (-0.55, 0.55, 0.02, 0.24)[j % 4])


# Point of light, implosion, then the first subsonic roll.
key(0.066, 1.23, 0.105, -0.16)
mallet(0.078, 93, 0.047, 0.29, 0.67)
t = timebase(0.494)
add(
    fx,
    0.246,
    sweep(1890.0 * np.exp(-t * 7.27) + 64) * 0.036 * ramp(t, 0.132, 0.048),
    1,
    -0.01,
)
rush(0.003, 0.747, 0.098, 0.06)
pressure(0.75, 1.658, 41.2, 0.135)
t = timebase(2.57)
x = (
    0.012 * osc(t, 1586.0) + 0.003 * osc(t, 1899.0) + 0.021 * noise(t, 2190.0, 9860.0)
) * np.exp(-2.46 * t)
add(fx, 0.751, x * ramp(t, 0.021, 0.13))
bow(0.778, 3.93, [38, 45, 50, 57], 0.013, 1.3, 1.13)
# The top line is a three-note call that returns at full size after the sprint.
glass(1.136, 440, 0.035, -0.08)
glass(1.58, 659.25, 0.034, 0.37)
glass(2.00, 587.33, 0.036, -0.22)
for ch in (-0.84, 0.84):
    sw = curves(
        T,
        0,
        0,
        0.75,
        0,
        1.9,
        0.35,
        2.5,
        0.72,
        4.21,
        0.92,
        6.46,
        0.28,
        7.45,
        0.37,
        9.0,
        0.79,
        11.0,
        0.62,
        14.0,
        0.87,
        16.5,
        0.62,
        21.47,
        1.0,
        23.38,
        1.0,
        23.5,
        0.67,
        24.5,
        0.96,
        26.94,
        0.14,
        27.01,
        1.0,
        29.50,
        0.0,
    )
    y = (
        0.030 * noise(T, 30, 134)
        + 0.014 * noise(T, 144, 443)
        + 0.005 * noise(T, 620, 3201)
    )
    add(air, 0, y * sw * (1.0 + 0.36 * wander(T, 8.1)), 1, ch)
# The mechanical double of the opening key turns into two keyboard registers.
for i in range(26):
    key(
        2.0 + i * 0.053,
        rnd.uniform(0.83, 1.48),
        rnd.uniform(0.03, 0.087),
        rnd.uniform(-0.72, 0.72),
    )
    if i % 3 == 0:
        mallet(
            2.0 + i * 0.053, [74, 81, 86, 89][i % 4], 0.037, math.sin(i * 1.9), 0.169
        )
pressure(2.0, 2.18, 36.71, 0.128)
bow(1.9, 3.2, [38, 45, 53, 57, 64], 0.014, 0.7, 0.9)
for i, k in enumerate([62, 69, 76, 77, 81, 89]):
    x = 3.5 + i * 0.124
    mallet(x, k, 0.067, 0.54 * math.cos(3.1 * i), 0.8, 0.37)
    mallet(x + 0.173, k, 0.019, -0.63 * math.cos(3.1 * i), 0.6, 0.17)
rush(3.87, 0.38, 0.144, -0.76)
boom(4.25, 0.148, 0.08, 0.61)
pressure(4.25, 2.23, 43.65, 0.127)
brass(4.25, 2.2, [41, 48, 53, 57], 0.044)
bow(4.13, 2.41, [53, 57, 65, 72], 0.017, 0.35, 0.91, 0.38)
# Paper, brush, petals. Quiet enough to hear the fold.
for j in range(3):
    t = timebase(0.22)
    add(
        room,
        5.748 + j * 0.214,
        noise(t, 1015, 7260) * np.exp(-t * 24.0) * ramp(t, 0.024, 0.05),
        0.041,
        -0.48 + 0.42 * j,
    )
for i, k in enumerate([81, 76, 74, 69, 64]):
    mallet(
        6.5 + [0, 0.179, 0.26, 0.51, 0.74][i],
        k,
        0.104 - i * 0.008,
        (-0.47 + 0.21 * i),
        1.42,
        0.78,
    )
t = timebase(1.57)
add(
    music,
    6.54,
    (
        sweep(586.0 + 2.64 * osc(t, 4.87) + 28 * np.exp(-7 * t))
        + 0.21 * noise(t, 491, 1149)
    )
    * ramp(t, 0.203, 0.753),
    0.037,
    0.36,
)
for i in range(24):
    mallet(
        7.23 + rnd.uniform(0.01, 0.79),
        rnd.choice([81, 84, 86, 89, 93, 96, 98]),
        rnd.uniform(0.006, 0.023),
        rnd.uniform(-1.0, 1.0),
        0.39,
    )
# The arcade phrase splinters into the fireworks.
for i, k in enumerate([74, 81, 86, 89, 88, 81, 74, 79]):
    chip(8.0 + i * 0.079, k, 0.036, 0.45 * math.cos(i * 2.64))
    if i % 3 == 0:
        chip(8.0 + i * 0.079, k - 24, 0.043, -0.47)
bow(7.75, 3.73, [34, 41, 50, 53, 57], 0.0145, 0.62, 0.969)
pressure(8.0, 2.95, 29.14, 0.115)
boom(8.5, 0.123, -0.31, 0.74)
for i in range(94):
    k = rnd.choice([69, 72, 74, 81, 84, 86, 89, 93, 96, 98])
    mallet(
        8.59 + rnd.uniform(0.01, 0.96),
        k,
        rnd.uniform(0.005, 0.023),
        rnd.uniform(-1.0, 1.0),
        rnd.uniform(0.066, 0.383),
    )
glass(9.53, 439.9, 0.054, 0.17)
glass(10.56, 659.25, 0.056, -0.31)
glass(11.0, 587.33, 0.067, 0.16)
t = timebase(0.88)
add(
    fx, 9.5, sweep(316 + 144 * t + 76 * osc(t, 3.0)) * ramp(t, 0.033, 0.184), 0.043, 0.2
)
bow(10.52, 3.96, [36, 43, 52, 55, 62], 0.016, 0.91, 1.43, 0.41)
pressure(11.0, 2.98, 32.70, 0.112)
bow(12.31, 3.47, [53, 57, 64, 69, 72], 0.012, 1.13, 1.02, 0.34)
bow(13.87, 4.42, [34, 41, 46, 53, 57], 0.016, 0.42, 1.18, 0.61)
bow(15.39, 4.97, [50, 53, 57, 65, 69, 74], 0.0113, 1.99, 1.1, 0.29)
bow(17.81, 3.61, [36, 43, 48, 55, 62, 64], 0.017, 0.71, 0.45, 0.68)
bow(20.14, 3.32, [45, 52, 57, 62, 64, 69], 0.016, 0.51, 0.28, 0.79)
pressure(14.0, 3.95, 29.14, 0.109)
pressure(18.0, 2.48, 32.70, 0.119)
pressure(20.5, 2.88, 36.71, 0.134)
# One accelerating, pitched line. At 24 cuts a second it fuses into a single buzz.
for i, (fr, name) in enumerate(CUES):
    at = fr / FPS
    if fr < 48 or fr >= 564:
        continue
    step = (CUES[i + 1][0] - fr) / FPS
    k = [38, 45, 50, 52, 53, 57, 60, 62, 64, 65, 69, 72, 74, 77, 81, 84, 86]
    if fr < 432:
        thud(
            at,
            0.148 if name not in ("ink", "pencil", "porcelain", "blossom") else 0.053,
        )
        if step > 0.48:
            rush(at - step * 0.59, step * 0.59, 0.061, (-1) ** i * 0.57)
    if 240 <= fr < 540:
        v = 0.086 if fr < 432 else 0.062 if fr < 492 else 0.043
        mallet(
            at,
            k[min(16, (fr - 240) // 22 + 1 + i % 3)],
            v,
            (-1) ** i * 0.57,
            0.185 + step * 0.55,
            0.53,
        )
    if fr >= 432:
        t = timebase(0.092)
        click = noise(t, 586, 3621) * 0.68 + osc(t, 194.0 + i * 2)
        add(
            room,
            at,
            click * np.exp(-66.0 * t) * ramp(t, 0.00053, 0.041),
            0.119 if fr < 540 else 0.073,
            math.sin(i * 1.73) * 0.66,
        )
for i in range(11):
    thud(18.0 + i * 0.5, 0.107, 36)
rush(20.81, 2.59, 0.146, 0.43)
rush(21.57, 1.86, 0.128, -0.59)
t = timebase(3.09)
add(music, 20.356, sweep(73.42 * 2 ** (t * 1.19)) * ramp(t, 1.913, 0.075), 0.046, -0.15)
# Full aperture at frame 564. Sustained D minor plus a fifth in the upper octave.
pressure(23.5000, 3.44, 36.71, 0.189)
boom(23.5000, 0.191, 0.32, 0.48)
boom(23.7100, 0.099, -0.79, 0.44)
brass(23.5000, 3.51, [38, 45, 50, 53], 0.063)
bow(23.4100, 4.2, [50, 53, 57, 62, 69], 0.023, 0.435, 1.67, 0.65)
bow(23.4900, 3.78, [69, 76, 77, 81, 86], 0.0091, 1.0, 1.26, 0.32)
glass(23.5000, 440, 0.082, -0.32)
glass(24.2300, 659.25, 0.077, 0.38)
glass(25.0000, 587.33, 0.068, -0.17)
rush(25.4500, 1.19, 0.085, 0.73)
# The lens crosses the window. A structural rattle, then one close shock.
air *= curves(
    T, 0, 1, 26.0300, 1.0, 26.5800, 0.083, 26.9500, 0.055, 26.9990, 1, 29.5000, 1
)[:, None]
t = timebase(0.71)
add(
    room,
    26.2900,
    noise(t, 393, 2344)
    * np.maximum(osc(t, 29.0), 0.0) ** 5
    * t**2
    * ramp(t, 0.167, 0.051),
    0.067,
    0.67,
)
pressure(27.0000, 2.46, 35.1, 0.334)
for s, v, p, b in [
    (27.0000, 0.49, 0.04, 1.16),
    (27.0350, 0.316, -0.93, 0.81),
    (27.1170, 0.295, 0.86, 0.94),
    (27.2960, 0.129, -0.33, 0.49),
    (27.7800, 0.147, 0.35, 0.77),
]:
    boom(s, v, p, b)
rush(27.0000, 2.17, 0.178, -0.65, True)
rush(27.0520, 2.41, 0.195, 0.58, True)
t = timebase(0.27)
add(
    room,
    27.0000,
    (0.63 * noise(t, 410, 6307) + 0.87 * noise(t, 70, 826))
    * np.exp(-t * 41.0)
    * ramp(t, 0.001, 0.044),
    0.42,
    -0.1,
)
for j in range(43):
    t = timebase(0.32)
    p = rnd.uniform(-1, 1)
    f = rnd.uniform(1172, 4782)
    y = (
        osc(t, f)
        + 0.47 * osc(t, 1.493 * f)
        + 0.89 * noise(t, 1847, 8518) * np.exp(-114 * t)
    )
    add(
        room,
        27.0170 + rnd.exponential(0.52),
        y * np.exp(-t * rnd.uniform(21, 52)) * ramp(t, 0.00081, 0.09),
        0.017,
        p,
    )
glass(27.9100, 587.33, 0.065, -0.17, 1.55)
# Master. The camera pullback narrows the apparent acoustic space.
score = music + 0.318 * verb(music, 3.61, 4820)
score *= curves(
    T,
    0,
    1,
    23.1800,
    1.0,
    23.4780,
    0.36,
    23.5410,
    1.0,
    26.1200,
    1.0,
    26.9200,
    0.26,
    27.8800,
    0.69,
    29.5000,
    0.55,
)[:, None]
dry = (
    fx
    + score
    + room
    + 0.228 * verb(room, 0.731, 5880, 0.012)
    + air
    + 0.197 * verb(air, 3.48, 2098, 0.067)
)
dry = filt(dry, 26.0, "highpass")
dry *= ramp(T, 0.026, 1.19)[:, None]
power = np.sqrt(
    np.maximum(
        1e-10, ndimage.uniform_filter1d((dry * dry).mean(axis=1), int(0.216 * RATE))
    )
)
compressor = (1 + (power / 0.221) ** 3) ** (-0.177)
mix = np.tanh(1.353 * dry * compressor[:, None]) * 0.879
sf.write(out / "score.wav", mix, RATE, subtype="PCM_24")
print("Stereo, peak dBFS", 20 * np.log10(np.max(np.abs(mix))))
print(
    "RMS dBFS / half second",
    np.round(10 * np.log10((mix.reshape(-1, 24000, 2) ** 2).mean(axis=(1, 2))), 1),
)
