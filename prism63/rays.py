"""Schwarzschild ray table in units of the Schwarzschild radius.
Integrate u=1/r against azimuth. Keep the paths up to escape or capture.
"""

import numpy as np


def geodesics(w=4096, h=1280):
    # Concentrate angular resolution near the unstable circular photon orbit.
    bbybc = np.exp(np.linspace(-3.75, 3.75, w))
    u = np.zeros(w)
    v = 1 / (bbybc * np.sqrt(6.75))
    step = 3 * np.pi / (h - 1)
    y = np.empty((h, w, 2), np.float32)
    alive = np.ones(w, bool)
    departure = np.zeros(w)

    def bend(u):
        return (1.5 * u - 1) * u

    for j in range(h):
        y[j, :, 0] = u
        a = bend(u)
        U = u + v * step * 0.5
        V = v + a * step * 0.5
        W = u + V * step * 0.5
        X = v + bend(U) * step * 0.5
        Q = u + X * step
        Y = v + bend(W) * step
        un = u + (v + 2 * V + 2 * X + Y) * (step / 6.0)
        vn = v + (a + 2 * bend(U) + 2 * bend(W) + bend(Q)) * (step / 6.0)
        escaped = alive & (un < 0)
        departure[escaped] = (
            j + u[escaped] / (u[escaped] - un[escaped])
        ) * step - np.pi
        alive &= (un > 0) & (un < 1.0)
        u = np.clip(un, 0, 1)
        v = np.where(alive, vn, 0.0)
    y[:, :, 1] = departure
    return y
