"""Instrument bank and 48 kHz stereo buses shared by both Prism 63 scores."""

import math

import numpy as np
from scipy import signal

from .cues import COUNT, FPS

RATE = 48000
SEC = COUNT / FPS
PI = 2 * np.pi
rnd = np.random.default_rng(63063)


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
