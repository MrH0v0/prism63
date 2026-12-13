"""Afterlight. A single stereo arrangement addressed by picture frames."""

import math

import numpy as np
from scipy import ndimage

from .instruments import (
    PI,
    RATE,
    T,
    add,
    air,
    boom,
    bow,
    brass,
    chip,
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
from .supernova import CUTS, FPS


def compose():
    # C# minor to E major. The last chord takes its third from the opening glass motif.
    chords = [
        (0, 25, [49, 56, 59, 63, 68], [61, 68, 71, 75, 80]),
        (3, 25, [44, 49, 52, 59, 63, 68], [61, 68, 71, 76, 80, 83]),
        (5, 33, [45, 52, 56, 59, 61, 64], [61, 64, 68, 71, 76, 80]),
        (7, 28, [44, 47, 52, 56, 59, 66], [59, 64, 68, 71, 76, 78]),
        (9, 35, [42, 47, 52, 54, 61, 66], [59, 61, 66, 71, 73, 76]),
        (10.5, 35, [42, 47, 51, 54, 59, 63], [59, 63, 66, 71, 75, 78]),
        (12, 25, [44, 49, 52, 59, 63, 68], [61, 64, 68, 71, 76, 80]),
        (13, 33, [45, 52, 56, 59, 61, 64], [61, 64, 68, 71, 76, 80]),
        (15, 28, [44, 47, 52, 56, 59, 66], [59, 64, 68, 71, 76, 78]),
        (17, 35, [42, 47, 51, 54, 59, 63], [59, 63, 66, 71, 75, 78]),
        (19, 25, [44, 49, 52, 59, 63, 68], [61, 64, 68, 71, 76, 80]),
        (21, 33, [45, 52, 56, 59, 61, 64], [61, 64, 68, 71, 76, 80]),
        (22, 35, [42, 47, 52, 54, 61, 66], [59, 61, 66, 71, 73, 76]),
        (23.5, 35, [42, 47, 51, 54, 59, 63], [59, 63, 66, 71, 75, 78]),
        (24.5, 28, [40, 47, 52, 56, 59, 66, 71], [59, 64, 68, 71, 76, 78]),
    ]

    def harmony(at):
        return next(row for row in reversed(chords) if row[0] <= at)

    pulse = music.copy()
    melody = music.copy()

    def shimmer(start, duration, level, up=True):
        t = timebase(duration)
        u = t / duration if up else 1 - t / duration
        for side in [-1, 1]:
            breath = (
                noise(t, 2400.0, 13500.0) * 0.29
                + noise(t, 520, 3800) * 0.32
                + noise(t, 170.0, 520.0) * 0.37
            )
            veil = 0
            for k in range(4):
                freq = (205 * 2**k) * 2 ** (1.85 * u) + side * (1.4 + k * 0.8)
                veil += sweep(freq) * (0.153 - 0.021 * k) * (0.6 + 0.4 * wander(t, 8))
            add(
                fx,
                start,
                (veil + breath) * ramp(t, 0.02, 0.083) * u**3.4,
                level,
                side * 0.91,
            )

    def halo(start, dur, keyno, amp, pan=0):
        # Singing, slowly shifting stereo harmonics.
        t = timebase(dur)
        for j in [-1, 1]:
            f = note(keyno) * (1 + j * 0.00132)
            phi = (
                PI
                / RATE
                * np.cumsum(
                    f
                    * (
                        1.0
                        + 0.00092 * osc(t, 4.19 + 0.03 * j) * smooth(0.13, 0.45, t)
                        + 0.0017 * wander(t, 4.5)
                    )
                )
            )
            a = 0.13 + 0.22 * smooth(0.04, 0.37, t)
            x = (
                np.sin(phi + 0.061 * osc(t, 3.1))
                + a * np.sin(phi * 2 + 0.5)
                + 0.095 * np.sin(phi * 3 - 0.3)
                + 0.062 * np.sin(phi * 4 + 0.18)
            )
            add(
                melody,
                start,
                x * ramp(t, min(0.122, dur * 0.24), min(dur * 0.79, 0.72)),
                amp,
                pan + j * 0.48,
            )

    def sequencer(at, key, level, pan, life=0.52):
        t = timebase(life)
        f = note(key)
        ph = PI * t * f
        s = (
            np.sin(ph + 0.64 * np.exp(-19 * t) * np.sin(2 * ph))
            + 0.24 * np.sin(ph * 2.001)
            + 0.08 * np.sin(ph * 3.004)
        )
        add(pulse, at, s * np.exp(-4.82 * t / life) * ramp(t, 0.004, 0.045), level, pan)

    def drum(at, k, amp, pan=0):
        t = timebase(0.72)
        strike = note(k) * (0.99 + 0.6 * np.exp(-25 * t))
        b = sweep(strike) + 0.46 * sweep(strike * 1.55) + 0.32 * sweep(strike * 2.13)
        b += noise(t, 170, 590) * 0.39 + noise(t, 1200, 3900) * np.exp(-58 * t) * 0.56
        add(room, at, np.tanh(b) * ramp(t, 0.002, 0.16) * np.exp(-6.23 * t), amp, pan)

    def bass(at, dur, key, amp):
        t = timebase(dur)
        f = note(key)
        x = (
            osc(t, f)
            + 0.36 * osc(t, 2 * f, 0.6)
            + 0.12 * osc(t, 3 * f, -0.4)
            + 0.082 * osc(t, 4 * f + 0.28)
        )
        add(
            pulse,
            at,
            x * ramp(t, 0.046, min(0.47, dur * 0.41)) * (0.8 + 0.2 * np.exp(-3.5 * t)),
            amp,
        )

    print("star / core collapse", flush=True)
    bow(0.0, 2.79, [44, 49, 56, 59, 63], 0.019, 0.87, 0.47, 0.05)
    pressure(0.035, 2.62, note(25), 0.094)
    for at, k, amp, pan in [
        (0.18, 80, 0.054, -0.31),
        (0.935, 76, 0.054, 0.33),
        (1.436, 71, 0.042, 0.21),
        (2.0, 78, 0.054, -0.32),
    ]:
        glass(at, note(k), amp, pan, min(2.76 - at, 2.53))
    for at, amp in [
        (0.29, 0.141),
        (0.496, 0.062),
        (1.34, 0.177),
        (1.54, 0.083),
        (2.14, 0.2),
        (2.323, 0.073),
    ]:
        thud(at, amp, 37)
    t = timebase(1.52)
    x = sweep(31.0 + 91 * (t / 1.52) ** 3.2) + 0.21 * sweep(93 + 368 * (t / 1.52) ** 4)
    add(fx, 1.23, x * 0.11 * ramp(t, 1.34, 0.168))
    rush(1.22, 1.54, 0.25, -0.22)
    shimmer(0.92, 1.851, 0.116)
    # A slight vacuum separates the contraction from the blast.
    t = timebase(0.11)
    add(fx, 2.786, osc(t, 2109) * ramp(t, 0.001, 0.091), 0.011, 0.15)
    boom(3, 0.56, 0.0, 1.23)
    boom(3.047, 0.29, -0.85, 0.75)
    boom(3.114, 0.342, 0.84, 0.61)
    boom(3.432, 0.168, 0.25, 0.34)
    thud(3.0, 0.52, 34)
    pressure(3, 2.55, note(25), 0.26)
    rush(3.025, 3.94, 0.201, 0.08, True)
    shimmer(3, 2.93, 0.12, False)
    t = timebase(4.25)
    for d in [-1, 1]:
        y = sweep(70 + 560 * np.exp(-4.1 * t) + 2.3 * d) * 0.76 + 0.26 * sweep(
            247 + 810 * np.exp(-3 * t) + 3.8 * d
        )
        y += 0.66 * noise(t, 65.0, 302.0) + 0.17 * noise(t, 370, 890)
        add(air, 3.015, y * np.exp(-1.3 * t) * ramp(t, 0.018, 0.48), 0.092, d * 0.85)
    brass(3.0, 2.7, [37, 44, 49, 52], 0.074)
    glass(3.022, note(83), 0.109, 0.4, 4.6)
    halo(3.172, 1.97, 80, 0.026)
    print("orchestral arc", flush=True)
    for n, (at, root, notes, arp) in enumerate(chords[1:], 1):
        tail = at == 24.5
        length = chords[n + 1][0] - at if n + 1 < len(chords) else 4.75
        g = 0.023 if at <= 10.5 else 0.029 if at <= 17 else 0.033
        if tail:
            bow(at, 4.81, notes, 0.026, 0.226, 2.95, 0.17)
            bass(at, 3.84, root, 0.146)
        else:
            bow(
                at - 0.042,
                length + 0.432,
                notes,
                g,
                0.246,
                0.608,
                0.16 + 0.34 * (at / 24),
            )
            if at != 3:
                bass(at, length + 0.08, root, 0.151 if at < 13 else 0.182)
            if at in (5, 9, 12, 13, 17, 19, 21, 22, 23.5):
                brass(
                    at,
                    length + 0.55,
                    [root + 12, notes[1], notes[2]],
                    0.033 + 0.021 * (at > 16),
                )
        if at in (5, 9, 12, 13, 17, 19, 21, 22, 24.5):
            rush(at - 0.95, 0.952, 0.134, -0.45)
            rush(at, 1.5, 0.103, 0.57, True)
            thud(at, 0.296 if at < 17 else 0.378, root + 12 if root < 28 else root)
        if at in (5, 12, 17, 21):
            boom(at, 0.138, 0, 0.49)
    for start, notes in [
        (
            5,
            [
                (0, 80, 1.18),
                (0.98, 76, 0.78),
                (1.75, 71, 0.58),
                (2.26, 78, 1.058),
                (3.04, 76, 1.13),
            ],
        ),
        (9, [(0, 73, 1.05), (0.75, 71, 0.96), (1.5, 75, 1.53)]),
        (
            12,
            [
                (0, 80, 1.47),
                (1, 83, 1.28),
                (2, 80, 0.738),
                (2.75, 76, 0.778),
                (3.5, 78, 1.266),
                (4.5, 76, 0.858),
            ],
        ),
        (
            17,
            [
                (0, 75, 1.35),
                (1, 71, 1.02),
                (2, 73, 0.89),
                (2.75, 76, 0.96),
                (3.5, 80, 0.95),
                (4, 83, 1.43),
                (5, 85, 1.804),
                (6.5, 87, 0.909),
            ],
        ),
    ]:
        for off, k, dur in notes:
            at = start + off
            a = 0.034 if at < 12 else 0.045
            halo(at, dur, k, a * 0.82, 0.0)
            glass(at, note(k), a * 1.64, 0.31 * math.sin(at * 4), min(dur + 0.82, 2.35))
            mallet(at, k - 12, 0.065, 0.0, 1.06)

    print("cut-driven pulse", flush=True)
    # Picking pattern: triplet-like 3+3+2 grouping against the half/quarter beats.
    for idx in range(28, 192):
        at = idx / 8.0
        if 11.91 <= at < 12.76 or 22.93 <= at < 24:
            continue
        root, arp = harmony(at)[1], harmony(at)[3]
        if at < 15 and idx % 2:
            continue
        if at < 5 and idx % 4:
            continue
        m = (idx // 2 if at < 15 else idx) % 8
        position = [0, 1, 2, 4, 1, 2, 3, 2][m]
        amp = 0.084 if at < 15 else 0.069
        sequencer(
            at,
            arp[position] - 12,
            amp * (1 if m in (0, 3, 6) else 0.64),
            0.42 * math.sin(at * 3.5),
            0.57 if at < 15 else 0.347,
        )
        if idx % 4 == 0 or (idx % 4 == 3 and at >= 17):
            sequencer(
                at,
                root + 12,
                0.112 if idx % 4 == 0 else 0.068,
                0,
                0.549 if idx % 4 == 0 else 0.287,
            )
        if at >= 15 and idx % 4 == 2:
            t = timebase(0.19)
            add(
                room,
                at,
                noise(t, 4100, 12300) * np.exp(-41 * t) * ramp(t, 0.003, 0.102),
                0.03,
                math.cos(at * 6) * 0.58,
            )

    for at in [
        6,
        7,
        8,
        8.75,
        9.75,
        10.5,
        11.25,
        14,
        14.75,
        15,
        16,
        16.5,
        17.75,
        18,
        18.75,
        19.75,
        20,
        20.5,
        21.5,
        22.5,
        23,
        23.5,
        23.75,
        24.0,
    ]:
        strength = 0.235 if at % 1 == 0 else 0.167
        thud(at, strength, 35)
    for j, at in enumerate(
        [
            6.5,
            8.5,
            10.5,
            11.25,
            11.5,
            11.75,
            13.5,
            14.5,
            15.5,
            16.25,
            16.5,
            16.75,
            17.5,
            18.5,
            19.5,
            20.5,
            21.25,
            21.5,
            21.75,
            22.25,
            22.5,
            22.75,
            23.125,
            23.25,
            23.375,
            23.5,
            23.625,
            23.75,
            23.875,
            24.0,
            24.125,
        ]
    ):
        side = -0.55 if j % 2 else 0.55
        drum(at, 44 if j % 2 == 0 else 47, 0.143 if at < 23.1 else 0.116, side)
        drum(at + 0.014, 38, 0.119, -0.38 * side)

    # Each onset matches an image boundary. At the fastest speed percussive sounds
    # dissolve into a single rising chord rather than 24 separate drum attacks.
    for j, (frame, name, length) in enumerate(CUTS[1:-1]):
        at = frame / FPS
        root, arp = harmony(at)[1], harmony(at)[3]
        side = 0.64 * np.sin(j * 1.87)
        m = (
            [0, 3, 1, 4, 2, 3, 4, 5][j % 8]
            if length > 2
            else [0, 1, 2, 1, 2, 3, 4, 5][j % 8]
        )
        k = arp[m]
        if length >= 12:
            mallet(at, k, 0.118, side, 1.044, 0.24)
            glass(at, note(k + 12), 0.033, -side, 1.47)
            if name in ("type", "plasma", "mesh"):
                chip(at, k - 12, 0.057, -side)
            if name in ("ink", "woodcut", "cranes", "manga", "papercut"):
                rush(at - 0.23, 0.232, 0.115, -side)
                rush(at, 0.39, 0.11, side, True)
        elif length > 1:
            sequencer(at, k, 0.088, side, 0.343)
            mallet(at, k + 12, 0.044, -side, 0.296, 0.093)
            if name in (
                "arcade",
                "board",
                "matrix",
                "bayer",
                "codec",
                "radar",
                "diodes",
            ):
                chip(at, k, 0.036, side)
        else:
            lane = frame - 564
            k = [47, 51, 54, 59, 63, 66, 71, 75, 78, 83, 87, 90][lane // 2] + (
                7 if lane % 2 else 0
            )
            sequencer(at, k, 0.064, side, 0.217)
            mallet(at, k, 0.052, -side, 0.24)
    for at, dur, amp in [
        (12, 1.72, 0.068),
        (17, 2.24, 0.067),
        (21, 2.5, 0.078),
        (24.43, 3.24, 0.137),
    ]:
        shimmer(at - dur, dur, amp)
    t = timebase(4.41)
    for side in (-0.92, 0.92):
        gliss = sum(
            sweep((68 * 2**n + side * 2.11) * 2 ** (2.1 * (t / 4.41) ** 1.64))
            * (0.74**n)
            for n in range(5)
        )
        add(fx, 20, gliss * ramp(t, 4.11, 0.082), 0.023, side)

    # Return to the slow exposure. Reprise four tones, now with a major third.
    print("remnant", flush=True)
    boom(24.5, 0.262, -0.29, 0.62)
    boom(24.568, 0.154, 0.77, 0.37)
    pressure(24.5, 3.57, note(28), 0.189)
    brass(24.503, 2.37, [40, 47, 52, 56], 0.05)
    shimmer(24.515, 3.63, 0.087, False)
    for at, k, a, pan in [
        (24.50, 88, 0.114, -0.41),
        (24.53, 76, 0.094, 0.11),
        (24.58, 71, 0.083, 0.57),
        (25.27, 83, 0.057, 0.38),
        (25.77, 80, 0.051, -0.25),
        (26.51, 78, 0.036, 0.35),
        (27.016, 76, 0.043, -0.21),
    ]:
        glass(at, note(k), a, pan, 4.3)
    halo(24.5, 2.74, 76, 0.037, 0.02)
    halo(25.5, 2.7, 68, 0.021, 0.0)

    print("stereo print", flush=True)

    def echo(track, offset):
        y = np.zeros_like(track)
        s = round(offset * RATE)
        y[s:] = track[:-s, ::-1]
        return y

    lead = melody + music + pulse
    delay = (
        echo(melody + pulse, 0.375) * 0.203
        + echo(melody + pulse, 0.75) * 0.113
        + echo(music, 0.5) * 0.076
    )
    ambience = filt(
        verb(
            filt(music + 0.65 * melody + 0.43 * pulse, 270, "highpass", 2),
            4.73,
            6900,
            0.061,
        ),
        165.0,
        "highpass",
        2,
    )
    drumSpace = filt(verb(room + 0.35 * fx, 2.32, 3280, 0.023), 117.0, "highpass", 2)
    dry = lead + delay + ambience * 0.162 + room + drumSpace * 0.173 + fx + air
    dry = filt(dry, 26.0, "highpass")
    dry = filt(dry, 17500.0, "lowpass", 2)
    # Release to silence at the very end, leave room for the hot first frame.
    dip = 1 - 0.962 * smooth(2.677, 2.805, T) * smooth(3.0, 2.97, T)
    dip *= 1 - 0.674 * smooth(24.127, 24.399, T) * smooth(24.507, 24.477, T)
    dry *= (ramp(T, 0.046, 1.606) * dip)[:, None]
    power = np.sqrt(
        np.maximum(
            1e-10, ndimage.uniform_filter1d((dry * dry).mean(axis=1), int(0.216 * RATE))
        )
    )
    compression = (1 + (power / 0.208) ** 3) ** (-0.219)
    mix = np.tanh(1.316 * dry * compression[:, None]) * 0.862
    return mix
