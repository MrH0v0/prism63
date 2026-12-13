"""The Last Orbit / 24 fps to 48 kHz. All instruments are synthesized locally."""

import math

import numpy as np
from scipy import ndimage

from .blackhole import COUNT, CUTS, FPS, REPRISE_START, path
from .instruments import (
    PI,
    RATE,
    T,
    add,
    air,
    boom,
    bow,
    brass,
    filt,
    fx,
    glass,
    mallet,
    music,
    noise,
    note,
    osc,
    pressure,
    ramp,
    room,
    rush,
    smooth,
    sweep,
    thud,
    timebase,
    verb,
    wander,
)


def compose():
    assert len(T) == COUNT * RATE // FPS
    rng = np.random.default_rng(20731)
    keys = music.copy()
    pipes = music.copy()
    sequence = music.copy()
    # Fundamental, choir voicing, pitches available to the cut arpeggiator.
    harmony = [
        (0, 26, (45, 50, 57, 64), (50, 57, 62, 64, 69, 74)),
        (2, 26, (45, 53, 57, 62, 65), (50, 53, 57, 62, 65, 69)),
        (4, 34, (46, 53, 57, 62, 65), (46, 53, 57, 62, 65, 69)),
        (6, 31, (43, 50, 53, 58, 62), (43, 50, 53, 58, 62, 67)),
        (8, 26, (38, 45, 50, 53, 57, 64), (50, 53, 57, 62, 64, 69)),
        (10, 36, (43, 48, 52, 55, 62), (48, 55, 60, 62, 64, 67)),
        (11.5, 34, (46, 50, 55, 58, 62), (46, 50, 55, 58, 62, 67)),
        (13, 34, (41, 46, 53, 57, 62, 65), (46, 53, 57, 62, 65, 69)),
        (15, 36, (43, 48, 52, 55, 62, 67), (48, 55, 60, 62, 64, 67)),
        (17, 26, (45, 50, 53, 57, 62, 64), (50, 53, 57, 62, 64, 69)),
        (18, 29, (41, 48, 53, 57, 60, 65), (41, 48, 53, 57, 60, 65)),
        (19, 31, (43, 50, 55, 58, 62, 69), (43, 50, 55, 58, 62, 69)),
        (20, 33, (45, 52, 57, 62, 64, 69), (45, 52, 57, 62, 64, 69)),
        (21.5, 33, (45, 52, 55, 61, 64, 69), (45, 52, 55, 61, 64, 69)),
        (22.5, 33, (45, 49, 52, 58, 61, 64), (45, 49, 52, 58, 61, 64)),
        (23.5, 26, (38, 45, 50, 53, 57, 62), (50, 53, 57, 62, 65, 69)),
        (25, 26, (), ()),
    ]

    def chord(at):
        return next(h for h in reversed(harmony) if h[0] <= at)

    def felt(at, k, g, side=0, span=3.57):
        # Hammer impulse, two strings and separate damper noise.
        t = timebase(span)
        f = note(k)
        y = 0
        for j, w in enumerate([1, 0.39, 0.263, 0.095, 0.057, 0.039, 0.018, 0.014], 1):
            base = f * j * math.sqrt(1 + 0.00016 * j * j)
            tone = osc(t, base, 0.27 * j) + 0.36 * osc(t, base * 1.00165, 0.321 * j)
            y += w * tone * np.exp(-t * (0.98 + 0.095 * j * j) * (f / 330) ** 0.41)
        y += 0.03 * noise(t, 127, 2450) * np.exp(-t * 64)
        add(keys, at, y * ramp(t, 0.0035, 0.521), g, side)

    def organ(at, duration, ch, g, slow=0.24):
        t = timebase(duration)
        for j, k in enumerate(ch):
            f = note(k)
            for pan in (-0.71, 0.71):
                v = (
                    PI
                    / RATE
                    * np.cumsum(
                        f
                        * (
                            1
                            + 0.00294 * pan
                            + 0.0008 * wander(t, 3)
                            + 0.001 * osc(t, 4.71 + j * 0.08)
                        )
                    )
                )
                v += rng.uniform(0, PI)
                horn = (
                    np.sin(v)
                    + 0.39 * np.sin(2 * v + 0.03)
                    + 0.23 * np.sin(3 * v + 0.64)
                    + 0.083 * np.sin(4 * v)
                    + 0.049 * np.sin(6 * v)
                )
                e = ramp(t, slow, min(0.66, duration * 0.51)) * (
                    0.945 + 0.045 * osc(t, 5.42 + 0.14 * pan)
                )
                add(pipes, at, horn * e, g * (1.05 - 0.071 * j), pan)

    def bass(at, duration, k, g):
        t = timebase(duration)
        f = note(k)
        x = (
            osc(t, f)
            + 0.356 * osc(t, f * 2, 0.45)
            + 0.175 * osc(t, f * 3, 0.19)
            + 0.067 * osc(t, 4 * f + 0.03)
        )
        add(sequence, at, x * ramp(t, 0.059, min(0.31, duration * 0.21)), g)

    def spark(at, k, g, pan, life):
        t = timebase(life)
        p = PI * t * note(k)
        x = (
            np.sin(p + 0.79 * np.sin(2 * p) * np.exp(-19 * t))
            + 0.13 * np.sin(3 * p)
            + 0.081 * np.sin(4.006 * p)
        )
        add(sequence, at, x * np.exp(-4.85 * t / life) * ramp(t, 0.004, 0.045), g, pan)

    def drum(at, k, v, pan):
        t = timebase(0.974)
        f = note(k)
        body = (
            sweep(f * (1 + 0.56 * np.exp(-18 * t)))
            + 0.56 * sweep(1.523 * f + 59 * np.exp(-34 * t))
            + 0.251 * osc(t, 2.162 * f)
        )
        body += 0.31 * noise(t, 165, 671) + 0.25 * noise(t, 1160, 5200) * np.exp(
            -62 * t
        )
        add(room, at, np.tanh(body) * np.exp(-5.7 * t) * ramp(t, 0.002, 0.17), v, pan)

    def comet(at, duration, v, glide):
        t = timebase(duration)
        u = t / duration
        for j in [-1, 1]:
            y = (
                noise(t, 127, 467) * 0.22
                + noise(t, 396, 1600) * 0.12
                + noise(t, 1800, 7800) * 0.093
            )
            for n in range(4):
                f = note(38 + 12 * n) * 2 ** (glide * u) * (1 + 0.0061 * j)
                y += sweep(f) * (0.41 - 0.068 * n) * (0.89 + 0.15 * wander(t, 2.1))
            env = ramp(t, duration * 0.9, duration * 0.38)
            add(fx, at, y * env, v, j * 0.83)

    print("low strings, subharmonics and organ", flush=True)
    pressure(0.026, 3.65, note(26), 0.101)
    comet(0.10, 4.06, 0.073, 1.94)
    for j, (at, root, voicing, arp) in enumerate(harmony[:-1]):
        length = harmony[j + 1][0] - at
        power = 0.39 + 0.61 * float(smooth(0, 19, at))
        start = max(0.0, at - 0.07)
        organ(start, length + 0.44, voicing, 0.036 * power, 0.21 if at > 1 else 1.27)
        bow(start, length + 0.31, voicing[1:5], 0.019 * power, 0.32, 0.518, 0.154)
        bass(at, length + 0.068, root, 0.143 * power)
        if at in [4, 8, 13, 17, 19, 21.5, 23.5]:
            brass(at, length + 0.63, [root + 12, voicing[1], voicing[3]], 0.051 * power)
            rush(at - 0.94, 0.953, 0.104 * power, -0.3)
            rush(at, 1.74, 0.12 * power, 0.58, True)
        if at in (4, 6, 8, 10, 13, 15, 17, 18, 19, 20, 21.5, 22.5, 23.5):
            thud(at, 0.266 * power + (0.128 if at in (4, 8, 13, 17, 23.5) else 0), 38)
        if at in (4, 8, 13, 17, 19, 23.5):
            boom(at, 0.169 if at != 23.5 else 0.282, -0.17, 0.57)
            boom(at + 0.08, 0.081, 0.79, 0.29)
            pressure(at, 1.8, note(root), 0.094)

    # A falling fifth is answered by an ascending second each time the star moves closer.
    print("recurring theme and cuts", flush=True)
    for at, k, g in [
        (0.19, 74, 0.106),
        (1.03, 69, 0.068),
        (1.77, 76, 0.078),
        (2.04, 77, 0.07),
        (3.03, 69, 0.074),
        (4, 74, 0.121),
        (4.76, 69, 0.088),
        (5.5, 76, 0.086),
        (6, 77, 0.091),
        (6.74, 74, 0.077),
        (7.46, 67, 0.061),
        (8, 81, 0.117),
        (8.76, 77, 0.082),
        (9.51, 76, 0.072),
        (10.0, 79, 0.097),
        (11.0, 76, 0.089),
        (11.5, 74, 0.078),
        (12.25, 70, 0.061),
        (13, 86, 0.128),
        (13.76, 81, 0.078),
        (14.51, 76, 0.063),
        (15, 79, 0.093),
        (16, 76, 0.078),
        (16.75, 72, 0.06),
        (17, 77, 0.111),
        (17.75, 76, 0.075),
        (18, 81, 0.104),
        (18.75, 77, 0.078),
        (19, 82, 0.107),
        (20, 81, 0.099),
        (20.75, 76, 0.084),
        (21.5, 85, 0.119),
        (22.5, 88, 0.088),
        (23.5, 86, 0.131),
        (23.506, 74, 0.08),
    ]:
        p = 0.29 * np.sin(at * 3.12)
        felt(at, k, g, p)
        if g > 0.087:
            glass(at, note(k + 12), g * 0.238, -p, 2.6)
            felt(at + 0.031, k - 12, g * 0.523, -p, 2.94)
            felt(at + 0.376, k, g * 0.22, -0.43, 1.36)

    for j, (frame, name, hold) in enumerate(CUTS[1:-1]):
        at = frame / FPS
        root, arp = chord(at)[1], chord(at)[3]
        p = 0.57 * np.cos(2.3 * j)
        if hold == 1:
            idx = frame - REPRISE_START
            step = [45, 52, 57, 61, 64, 67, 70, 73, 76, 79, 82, 85, 88]
            k = step[idx // 2 + idx % 2]
            spark(at, k, 0.067, p, 0.235)
            mallet(at, k, 0.047, -p, 0.15)
        else:
            k = arp[[0, 2, 3, 5, 4, 2, 1, 3][j % 8]]
            spark(at, k + 12, 0.083, p, min(0.861, hold / FPS * 1.6))
            mallet(
                at,
                k,
                0.136 if hold >= 6 else 0.092,
                -p,
                min(0.86, 0.29 + hold / FPS),
                0.18,
            )
            if hold >= 12:
                glass(at, note(k + 12), 0.052, 0.28, 2.14)
                rush(at - 0.183, 0.192, 0.087, -p)
                rush(at, 0.42, 0.083, p, True)
            if name in ("silk", "comets", "stars", "plasma"):
                comet(at - 0.28, 0.51, 0.038, 0.65)
    for j in range(32, 188):
        at = j / 8
        if at < 8 and j % 4:
            continue
        if at < 15 and j % 2:
            continue
        if at >= 22.5:
            continue
        arp = chord(at)[3]
        idx = (j // 2 if at < 15 else j) % 8
        k = arp[[0, 2, 1, 3, 4, 1, 2, 4][idx]]
        g = 0.094 if idx in (0, 3, 6) else 0.064
        spark(at, k, g, 0.41 * math.sin(7.13 * at), 0.42 if j % 2 else 0.534)
        if j % 4 == 0:
            spark(at, chord(at)[1] + 12, 0.123, 0.0, 0.585)
        if j % 4 == 2:
            t = timebase(0.19)
            add(
                room,
                at,
                noise(t, 3864, 12000) * np.exp(-30 * t) * ramp(t, 0.005, 0.073),
                0.025,
                math.sin(at * 6.2) * 0.67,
            )

    for j, at in enumerate(
        [
            1.0,
            1.24,
            2.97,
            3.24,
            5.5,
            7,
            7.5,
            8.75,
            9,
            9.5,
            10.5,
            11.5,
            12,
            12.5,
            12.75,
            13.5,
            14,
            14.75,
            15.5,
            16,
            16.5,
            16.75,
            17.5,
            18.5,
            18.75,
            19.25,
            19.5,
            19.75,
            20.5,
            20.75,
            21,
            21.25,
            21.5,
            21.75,
            22.0,
            22.25,
            22.5,
            22.75,
            23.0,
            23.125,
            23.25,
        ]
    ):
        g = 0.074 if at < 4 else 0.117 if at < 13 else 0.153
        p = 0.49 * math.cos(j * 2.61)
        drum(at, 43 + j % 2 * 2, g, p)
        drum(at + 0.019, 38, g * 0.76, -p)
        if at % 1 == 0.5 or at < 4:
            thud(at, 0.153, 34)
    for at, dur, amp in [
        (8.0, 2.71, 0.079),
        (13.0, 2.36, 0.087),
        (17.0, 3.61, 0.074),
        (21.5, 4.0, 0.078),
        (23.5, 3.55, 0.126),
    ]:
        comet(at - dur + 0.32, dur, amp, 2.32)
    print("bent pitches and the vanishing point", flush=True)
    # The pitch and stereo movement of this layer track the trajectory on screen.
    t = timebase(21.17)
    angles = path(t + 3.94)[:, 6]
    for j in [-1, 1]:
        v = 1 + 0.11 * np.sin(angles) * smooth(11.0, 19.0, t) + 0.007 * j
        f = note(50) * v * (1.0 + smooth(15.0, 21.0, t) * 2.04)
        wav = (
            sweep(f)
            + 0.47 * sweep(2 * f)
            + 0.156 * sweep(4.02 * f)
            + noise(t, 1420, 5800) * 0.129
        )
        pos = 0.53 + j * 0.42 * np.cos(angles)
        add(fx, 3.94, wav * pos * ramp(t, 17.6, 0.26), 0.047, j * 0.94)
    t = timebase(1.6)
    glide = 2 ** (4.2 * (t / 1.6) ** 2)
    for j in (-0.87, 0.87):
        riser = (
            sweep((55 + j) * glide)
            + 0.37 * sweep((220 + j * 4) * glide)
            + noise(t, 369, 7264) * 0.282
        )
        add(fx, 23.441, riser * ramp(t, 1.47, 0.061), 0.126, j)
    rush(23.56, 1.466, 0.284)
    pressure(23.5, 1.73, note(26), 0.162)
    boom(24.982, 0.343, 0.0, 0.67)
    thud(25.0, 0.514, 34)
    # The ring remains. Let a small harmonic reappear across the cut to darkness.
    organ(25.97, 3.6, [38, 45, 57, 64, 69], 0.013, 0.75)
    felt(26.214, 74, 0.059, -0.28, 3.19)
    glass(26.226, note(86), 0.021, 0.38, 3.25)
    felt(27.11, 69, 0.038, 0.27, 2.19)
    pressure(26.026, 3.32, note(26), 0.072)
    t = timebase(3.8)
    for p in [-0.74, 0.74]:
        wind = noise(t, 92, 401) * 0.24 + noise(t, 1560, 7320) * 0.047
        add(air, 25.693, wind * ramp(t, 1.24, 2.46), 0.032, p)

    def delay(x, seconds):
        result = np.zeros_like(x)
        samples = round(seconds * RATE)
        result[samples:] = x[:-samples, ::-1]
        return result

    print("master", flush=True)
    orchestra = pipes + music + keys
    delays = 0.19 * delay(sequence + keys, 0.375) + 0.091 * delay(keys + sequence, 0.75)
    hall = verb(
        filt(orchestra + sequence * 0.56, 210, "highpass", 2), 4.65, 6530, 0.057
    )
    roomtone = verb(filt(room + 0.41 * fx, 89, "highpass", 2), 2.9, 3621, 0.029)
    dry = (
        orchestra
        + delays
        + sequence
        + fx
        + air
        + room
        + 0.162 * filt(hall, 180, "highpass", 2)
        + 0.159 * roomtone
    )
    dry = filt(filt(dry, 26.0, "highpass"), 17600.0, "lowpass", 2)
    dry *= (
        (1 - 0.987 * smooth(25.044, 25.234, T) * smooth(26.35, 25.841, T))
        * ramp(T, 0.039, 1.382)
    )[:, None]
    power = np.sqrt(
        np.maximum(
            1e-10, ndimage.uniform_filter1d((dry * dry).mean(axis=1), int(0.192 * RATE))
        )
    )
    compression = (1 + (power / 0.217) ** 3) ** (-0.213)
    mix = np.tanh(1.364 * dry * compression[:, None]) * 0.874
    return mix
