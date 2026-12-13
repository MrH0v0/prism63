"""Interior set. Coordinates in metres, Y points up, chair at the origin."""

import math
import random
from math import cos, pi, sin

import numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import PchipInterpolator

from .fonts import face, has_cjk


def vec(x):
    return np.array(x, dtype=float)


def unit(v):
    return v / max(1e-8, np.linalg.norm(v))


def T(x=0, y=0, z=0):
    m = np.eye(4)
    m[:3, 3] = [x, y, z]
    return m


def R(x=0, y=0, z=0):
    cx, cy, cz = cos(x), cos(y), cos(z)
    sx, sy, sz = sin(x), sin(y), sin(z)
    return (
        np.array([[cz, -sz, 0, 0], [sz, cz, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])
        @ np.array([[cy, 0, -sy, 0], [0, 1, 0, 0], [sy, 0, cy, 0], [0, 0, 0, 1]])
        @ np.array([[1, 0, 0, 0], [0, cx, -sx, 0], [0, sx, cx, 0], [0, 0, 0, 1]])
    )


def pivot(q, rotation):
    return T(*q) @ rotation @ T(*-vec(q))


def smooth(a, b, t):
    v = max(0, min(1, (t - a) / (b - a)))
    return v * v * (3 - 2 * v)


ANGLE = 0.976
DESK = R(y=ANGLE)


def transform(m, v):
    return m[:3, :3] @ vec(v) + m[:3, 3]


def pose(s):
    t = s - 3.5
    j = max(0, s - 20.75)
    shove = smooth(0.01, 0.36, t)
    lean = shove * 1.08 - 0.2 * smooth(0.32, 0.68, t) + 0.21 * smooth(0.64, 1.31, t)
    gasp = smooth(-0.05, 0.25, t) - 0.4 * smooth(0.26, 0.72, t)
    slouch = smooth(0.37, 1.63, t)
    push = smooth(0.14, 1.81, t)
    knock = sin(j * 15) * math.exp(-3.1 * j)
    slide = push * 0.13 + 0.058 * smooth(0, 1, j)
    look = smooth(0.18, 0.97, t)
    cur = R(y=ANGLE - 0.085 * look) @ T(0.0, -0.054 * slouch, slide)
    chair = cur @ pivot((0, 0.5, 0.26), R(0.182 * lean + 0.08 * knock))
    body = (
        cur
        @ T(0, -0.073 * slouch, 0)
        @ pivot(
            (0, 0.524, 0.036),
            R(
                -0.179 + 0.515 * lean + 0.12 * knock + 0.012 * sin(s * 2.32),
                -0.16 * look,
                0.041 * look,
            ),
        )
    )
    head = body @ pivot(
        (0, 1.16, -0.042),
        R(
            -0.116 + 0.31 * gasp + 0.157 * look + 0.074 * knock + 0.012 * sin(s * 2.84),
            -0.201 * look,
            -0.077 * look,
        ),
    )
    u = cur @ pivot((0, 0.48, 0.04), R(0.03 * lean))
    bones = [DESK, np.eye(4), cur, chair, body, head, u]
    # Upper and lower arms articulate about the shoulder, elbow and wrist.
    for side in (-1, 1):
        shoulder = (side * 0.21, 1.053, -0.032)
        a = body @ pivot(
            shoulder,
            R(
                0.30 - 0.63 * lean + 0.10 * knock,
                0.12 * side * lean,
                0.207 * side * shove,
            ),
        )
        elbow = (side * 0.242, 0.763, -0.081)
        b = a @ pivot(
            elbow,
            R(
                -0.046 + 0.51 * gasp - 1.14 * slouch - 0.07 * side * lean,
                side * 0.24 * slouch,
                0.06 * knock,
            ),
        )
        wrist = (side * 0.23, 0.724, -0.384)
        hand = b @ pivot(
            wrist, R(0.04 - 0.51 * slouch + 0.052 * math.sin(19.0 * s) * (1 - shove))
        )
        bones.extend([a, b, hand])
    for i in range(19):
        rng = random.Random(174 + i)
        start = rng.uniform(0.01, 0.49)
        age = max(0, j - start)
        p = vec(
            [rng.uniform(-1.12, 1.02), 0.734 + 0.001 * i, rng.uniform(-0.97, -0.54)]
        )
        d = vec(
            [
                rng.uniform(-1.33, 1.28) * age,
                min(1.0, age) * 1.13
                + rng.uniform(0.65, 1.79) * math.sin(age * 2.1)
                - 0.68 * age * age,
                rng.uniform(0.56, 2.48) * age,
            ]
        )
        d[1] = max(-0.76, d[1])
        bones.append(
            DESK
            @ T(*(p + d))
            @ R(
                rng.uniform(2.0, 9.0) * age,
                rng.uniform(-0.42, 0.42) + age * 3.5,
                age * 5.4,
            )
        )
    return np.stack(bones).astype("f4")


# material number, linear base reflectance
black = [0, 0.085, 0.089, 0.103]
silver = [7, 0.39, 0.405, 0.409]
dark = [7, 0.091, 0.097, 0.115]
rubber = [0, 0.032, 0.035, 0.043]
jacket = [1, 0.126, 0.148, 0.162]
hair = [2, 0.067, 0.053, 0.052]
skin = [3, 0.469, 0.272, 0.183]
paper = [6, 0.85, 0.82, 0.75]
wood = [8, 0.236, 0.204, 0.177]


class Model:
    def __init__(self):
        self.vertices = []
        self.indices = []
        self.base = 0
        self.bone = 0
        self.rng = random.Random(18)

    def mesh(self, verts, norm, faces, mat, uv=None):
        p = np.array(verts).reshape((-1, 3))
        n = np.array(norm).reshape((-1, 3))
        v = np.empty((len(p), 13), "f4")
        v[:, :3] = p
        v[:, 3:6] = n
        v[:, 6:10] = mat
        v[:, 10:12] = 0 if uv is None else uv
        v[:, 12] = self.bone
        self.indices.append(np.asarray(faces, "i4").reshape(-1) + self.base)
        self.vertices.append(v)
        self.base += len(p)

    def box(self, x, y, z, w, h, d, mat=black, rot=None):
        p = vec([x, y, z])
        e = vec([w, h, d]) * 0.5
        for k in range(3):
            for side in (1, -1):
                norm = np.eye(3)[k] * side
                verts = []
                for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    v = norm * e
                    v[(k + 1) % 3] = a * e[(k + 1) % 3]
                    v[(k + 2) % 3] = b * e[(k + 2) % 3]
                    verts.append(v)
                if rot is not None:
                    verts = verts @ rot[:3, :3].T
                    norm = rot[:3, :3] @ norm
                self.mesh(
                    verts + p,
                    [norm] * 4,
                    [0, 1, 2, 0, 2, 3],
                    mat,
                    [[0, 0], [1, 0], [1, 1], [0, 1]],
                )

    def surface(self, p, mat):
        rows, cols, _ = p.shape
        a = np.roll(p, -1, axis=1) - np.roll(p, 1, axis=1)
        b = np.gradient(p, axis=0)
        norm = np.cross(b, a)
        norm /= np.maximum(np.linalg.norm(norm, axis=-1, keepdims=True), 1e-15)
        ids = np.arange(cols * (rows - 1)).reshape((rows - 1, cols))
        nxt = np.roll(ids, -1, axis=1)
        idx = np.stack([ids, ids + cols, nxt, nxt, ids + cols, nxt + cols], axis=-1)
        self.mesh(p, norm, idx, mat)

    def loft(self, levels, mat, n=40, m=24, fold=0.0, power=1):
        # Cross-sections: elevation, half-width, half-depth, centre-z, centre-x
        vals = vec([list(level) + [0] * (5 - len(level)) for level in levels])
        y = np.linspace(vals[0, 0], vals[-1, 0], m)
        w, d, z, x = PchipInterpolator(vals[:, 0], vals[:, 1:], axis=0)(y).T
        a = np.linspace(0, 2 * pi, n, endpoint=False)[None, :]

        def wrap(f):
            return np.sign(f) * np.abs(f) ** power

        v = y[:, None]
        f = fold * (
            0.00037 * np.cos(37 * a)
            + 0.003 * np.cos(17 * a + 9 * v)
            + 0.004 * np.cos(9 * a - 18 * v)
            + 0.004 * np.cos(76 * v + 4 * np.sin(3 * a + v * 9))
            + 0.003 * np.sin(13 * a + 56 * v)
            + 0.0017 * np.cos(29 * a + 9 * np.cos(2 * a + 16 * v))
        )
        X = x[:, None] + (w[:, None] + f) * wrap(np.cos(a))
        Z = z[:, None] + (d[:, None] + f) * wrap(np.sin(a))
        self.surface(np.stack([X, np.broadcast_to(v, X.shape), Z], axis=-1), mat)

    def egg(self, x, y, z, w, h, d, mat=black, rot=None, n=24):
        a = np.linspace(0, pi * 2, n, endpoint=False)[None, :]
        b = np.linspace(-1.568, 1.568, n // 2 + 1)[:, None]
        v = np.stack(
            [
                np.cos(a) * np.cos(b) * w,
                h * np.sin(b) + a * 0,
                np.sin(a) * np.cos(b) * d,
            ],
            axis=-1,
        )
        if rot is not None:
            v = v @ rot[:3, :3].T
        self.surface(v + vec([x, y, z]), mat)

    def tube(self, path, radii, mat=black, n=9):
        p = vec(path)
        d = np.gradient(p, axis=0)
        d /= np.maximum(1e-8, np.linalg.norm(d, axis=-1, keepdims=True))
        a = np.linspace(0, 2 * pi, n, endpoint=False)[None, :, None]
        u = np.cross(d, vec([0.001, 0, 1]) if abs(d[0, 2]) < 0.89 else vec([1, 0, 0]))
        u /= np.maximum(1e-8, np.linalg.norm(u, axis=-1, keepdims=True))
        v = np.cross(u, d)
        rad = np.broadcast_to(radii, (len(p),))
        self.surface(
            p[:, None, :]
            + rad[:, None, None]
            * (u[:, None, :] * np.cos(a) + v[:, None, :] * np.sin(a)),
            mat,
        )

    def line(self, a, b, r, mat=black, n=12):
        self.tube([a, b], r, mat, n)

    def cable(self, points, r, mat=rubber, n=26):
        from scipy.interpolate import CubicSpline

        t = np.linspace(0, 1, len(points))
        p = CubicSpline(t, points)(np.linspace(0, 1, n))
        self.tube(p, r, mat)

    def screen(self):
        self.box(-0.042, 1.068, -0.891, 0.749, 0.432, 0.033, rubber)
        self.box(-0.042, 1.065, -0.912, 0.599, 0.311, 0.045, dark)
        self.box(-0.042, 1.071, -0.8732, 0.73, 0.411, 0.002, [4, 1, 1, 1])
        self.box(0.309, 0.861, -0.872, 0.012, 0.0019, 0.002, [5, 0.46, 0.95, 1.0])
        self.box(-0.042, 0.855, -0.937, 0.061, 0.246, 0.045, dark)
        self.box(-0.042, 0.739, -0.888, 0.286, 0.018, 0.179, silver)
        for i in range(3):
            self.cable(
                [
                    [-0.042, 0.973, -0.928],
                    [0.038 + 0.05 * i, 0.802, -0.931],
                    [0.065 + 0.05 * i, 0.739, -1.106],
                    [0.52 + 0.04 * i, 0.726, -1.206],
                    [0.736, 0.003, -1.151],
                ],
                0.0034,
            )
        self.box(0.015, 0.735, -0.556, 0.487, 0.023, 0.148, black)
        for i in range(6):
            for j in range(21):
                self.box(
                    -0.199 + j * 0.0216,
                    0.749 + i * 0.0008,
                    -0.50 - 0.0216 * i,
                    0.0191,
                    0.011,
                    0.019,
                    [0, 0.22, 0.234, 0.24] if j < 16 else dark,
                )
        self.box(-0.027, 0.752, -0.492, 0.14, 0.011, 0.022, black)
        self.egg(0.326, 0.75, -0.57, 0.036, 0.024, 0.064, black)
        self.cable(
            [
                [0.325, 0.742, -0.611],
                [0.47, 0.728, -0.94],
                [0.18, 0.725, -1.053],
                [0.13, 0.674, -1.27],
            ],
            0.0019,
        )

    def furnishings(self):
        self.bone = 0
        self.box(0, 0.684, -0.805, 2.32, 0.072, 0.831, wood)
        self.box(0, 0.642, -0.79, 2.201, 0.046, 0.684, rubber)
        for side in (-1, 1):
            self.box(1.01 * side, 0.325, -0.775, 0.07, 0.65, 0.095, dark)
            self.box(1.01 * side, 0.018, -0.775, 0.069, 0.036, 0.74, silver)
        self.screen()
        # A ceramic cup, bands of books, a little speaker and a task light.
        for i in range(4):
            self.box(
                0.774,
                0.74 + 0.038 * i,
                -0.777,
                0.219 + 0.031 * cos(i),
                0.036,
                0.269,
                [0, 0.28, 0.201, 0.142] if i in (0, 3) else dark,
                R(y=0.14 * sin(i + 0.4)),
            )
            self.box(
                0.774,
                0.74 + 0.038 * i,
                -0.772,
                0.215 + 0.031 * cos(i),
                0.029,
                0.266,
                paper,
                R(y=0.14 * sin(i + 0.4)),
            )
        x, z = 0.573, -0.504
        self.loft(
            [
                (0.721, 0.032, 0.032, z, x),
                (0.728, 0.039, 0.039, z, x),
                (0.803, 0.043, 0.043, z, x),
                (0.81, 0.041, 0.041, z, x),
            ],
            silver,
        )
        self.cable(
            [
                [x + 0.026, 0.79, z],
                [x + 0.064, 0.79, z],
                [x + 0.064, 0.751, z],
                [x + 0.032, 0.742, z],
            ],
            0.006,
            silver,
        )
        self.box(-0.566, 0.818, -0.826, 0.124, 0.189, 0.148, black)
        self.egg(-0.566, 0.813, -0.754, 0.053, 0.053, 0.01, rubber)
        self.egg(-0.566, 0.875, -0.754, 0.016, 0.016, 0.009, dark)
        for i in range(19):
            self.bone = 13 + i
            self.box(0, 0, 0, 0.15, 0.00076, 0.193, paper)
        self.bone = 1
        for x in (-2.68, -1.12, 0.417, 3.25, 4.51):
            self.box(x, 1.82, -1.66, 0.063, 4.5, 0.085, dark)
            self.box(x + 0.002, 1.82, -1.60, 0.038, 4.5, 0.042, black)
            self.box(x - 0.024, 1.82, -1.633, 0.006, 4.5, 0.053, silver)
        self.box(1.0, 0.39, -1.68, 11.0, 0.78, 0.153, black)
        self.box(1.0, 0.785, -1.66, 11.0, 0.043, 0.244, dark)
        self.box(1.0, 2.759, -1.66, 11.0, 0.055, 0.122, black)
        self.box(0.0, -0.02, 1.2, 18.0, 0.04, 11.0, dark)
        for j in range(5):
            self.box(0, 2.762 - 0.043 * j, -1.553, 10.0, 0.012, 0.098, dark, R(x=0.22))
        self.cable(
            [
                [3.12, 2.73, -1.53],
                [3.114, 2.03, -1.511],
                [3.109, 1.56, -1.513],
                [3.10, 1.237, -1.52],
            ],
            0.003,
        )

    def seat(self):
        self.bone = 2
        self.line((0, 0.072, 0), (0, 0.442, 0), 0.027, silver)
        self.line((0, 0.052, 0), (0, 0.218, 0), 0.048, black)
        for j in range(5):
            x, z = cos(j * 1.2566), sin(j * 1.2566)
            self.tube(
                [
                    [0.03 * x, 0.14, 0.03 * z],
                    [0.12 * x, 0.102, 0.12 * z],
                    [0.30 * x, 0.076, 0.30 * z],
                ],
                [0.038, 0.028, 0.017],
                dark,
            )
            self.egg(0.30 * x, 0.046, 0.30 * z, 0.032, 0.041, 0.041, rubber)
        self.loft(
            [
                (0.367, 0.196, 0.193),
                (0.403, 0.268, 0.237),
                (0.463, 0.262, 0.262),
                (0.481, 0.22, 0.219),
            ],
            black,
            power=0.49,
        )
        for d in (-1, 1):
            self.cable(
                [
                    [d * 0.14, 0.387, 0],
                    [d * 0.277, 0.413, 0],
                    [d * 0.307, 0.55, -0.023],
                    [d * 0.297, 0.648, -0.034],
                ],
                0.017,
                dark,
            )
            self.box(d * 0.297, 0.651, -0.055, 0.064, 0.036, 0.265, rubber)
        self.bone = 3
        self.loft(
            [
                (0.441, 0.14, 0.018, 0.267),
                (0.52, 0.21, 0.032, 0.247),
                (0.676, 0.22, 0.055, 0.214),
                (0.84, 0.239, 0.039, 0.269),
                (1.003, 0.219, 0.039, 0.288),
                (1.039, 0.171, 0.028, 0.293),
                (1.044, 0.02, 0.016, 0.292),
            ],
            rubber,
            power=0.72,
        )
        for a in [-1, 1]:
            self.cable(
                [
                    [a * 0.08, 0.406, 0.18],
                    [a * 0.14, 0.447, 0.284],
                    [a * 0.168, 0.67, 0.27],
                    [a * 0.199, 0.91, 0.339],
                ],
                0.015,
                dark,
            )
        self.box(0, 0.714, 0.284, 0.318, 0.054, 0.019, dark, R(x=0.162))

    def person(self):
        self.bone = 6
        for a in [-1, 1]:
            self.egg(0.126 * a, 0.512, -0.19, 0.118, 0.104, 0.311, jacket, R(x=0.113))
            self.line(
                (0.155 * a, 0.52, -0.427), (0.157 * a, 0.094, -0.48), 0.079, black
            )
            self.egg(0.158 * a, 0.09, -0.55, 0.082, 0.082, 0.133, hair)
        self.bone = 4
        self.loft(
            [
                (0.504, 0.141, 0.107),
                (0.575, 0.19, 0.135),
                (0.634, 0.176, 0.143, 0.034),
                (0.684, 0.186, 0.132, 0.019),
                (0.73, 0.174, 0.124, 0.031),
                (0.825, 0.171, 0.137, 0.016),
                (0.94, 0.199, 0.144, -0.022),
                (1.041, 0.241, 0.148, -0.028),
                (1.086, 0.237, 0.134, -0.029),
                (1.126, 0.166, 0.119, -0.036),
                (1.154, 0.082, 0.071, -0.044),
            ],
            jacket,
            80,
            67,
            0.91,
        )
        self.loft(
            [
                (0.835, 0.038, 0.024, 0.148),
                (0.914, 0.133, 0.071, 0.145),
                (0.982, 0.161, 0.081, 0.137),
                (1.056, 0.175, 0.089, 0.11),
                (1.122, 0.146, 0.114, 0.037),
                (1.153, 0.112, 0.109, 0.016),
                (1.169, 0.077, 0.061, -0.018),
            ],
            jacket,
            64,
            40,
            1.25,
        )
        self.line((0, 1.068, -0.052), (0, 1.252, -0.091), 0.069, skin)
        self.head()
        for i, a in enumerate((-1, 1)):
            self.bone = 7 + i * 3
            self.loft(
                [
                    (0.713, 0.042, 0.052, -0.09, a * 0.238),
                    (0.768, 0.07, 0.072, -0.08, a * 0.244),
                    (0.868, 0.069, 0.078, -0.056, a * 0.229),
                    (0.981, 0.083, 0.089, -0.039, a * 0.219),
                    (1.049, 0.079, 0.092, -0.034, a * 0.212),
                    (1.091, 0.069, 0.063, -0.039, a * 0.203),
                    (1.108, 0.018, 0.032, -0.037, a * 0.194),
                ],
                jacket,
                56,
                36,
                0.75,
            )
            self.bone += 1
            self.tube(
                [
                    [a * 0.241, 0.762, -0.069],
                    [a * 0.24, 0.747, -0.117],
                    [a * 0.234, 0.735, -0.176],
                    [a * 0.228, 0.737, -0.225],
                    [a * 0.23, 0.728, -0.283],
                    [a * 0.23, 0.724, -0.348],
                    [a * 0.23, 0.723, -0.358],
                ],
                [0.059, 0.071, 0.066, 0.06, 0.058, 0.045, 0.041],
                jacket,
                28,
            )
            self.line(
                (a * 0.23, 0.724, -0.343), (a * 0.23, 0.724, -0.383), 0.042, black
            )
            self.bone += 1
            self.egg(0.23 * a, 0.714, -0.408, 0.042, 0.022, 0.062, skin)
            for k in range(4):
                x = 0.23 * a + a * (k - 1.5) * 0.019
                L = 0.075 - 0.005 * (k - 1) ** 2
                self.tube(
                    [
                        [x, 0.716, -0.44],
                        [x, 0.718, -0.45 - L * 0.31],
                        [x, 0.709, -0.45 - L * 0.64],
                        [x, 0.692, -0.45 - L * 0.92],
                        [x, 0.69, -0.45 - L],
                    ],
                    [0.011, 0.0105, 0.009, 0.008, 0.004],
                    skin,
                    9,
                )
            self.line(
                (0.201 * a, 0.711, -0.394), (0.177 * a, 0.694, -0.458), 0.014, skin
            )

    def head(self):
        self.bone = 5
        self.loft(
            [
                (1.166, 0.025, 0.029, -0.157),
                (1.179, 0.049, 0.059, -0.135),
                (1.203, 0.062, 0.087, -0.114),
                (1.232, 0.074, 0.089, -0.108),
                (1.26, 0.081, 0.094, -0.109),
                (1.288, 0.082, 0.102, -0.098),
                (1.328, 0.081, 0.10, -0.101),
                (1.363, 0.074, 0.089, -0.098),
                (1.391, 0.043, 0.048, -0.1),
                (1.399, 0.005, 0.006, -0.092),
            ],
            skin,
            64,
            40,
            power=0.92,
        )
        self.loft(
            [
                (1.228, 0.012, 0.012, -0.195),
                (1.236, 0.016, 0.017, -0.207),
                (1.243, 0.016, 0.019, -0.211),
                (1.259, 0.012, 0.012, -0.205),
                (1.286, 0.011, 0.009, -0.198),
            ],
            skin,
            32,
            19,
        )
        self.egg(0, 1.216, -0.198, 0.024, 0.0068, 0.012, skin)
        self.egg(0, 1.203, -0.197, 0.023, 0.0057, 0.011, skin)
        for a in (-1, 1):
            self.egg(0.081 * a, 1.246, -0.071, 0.015, 0.029, 0.019, skin, R(x=0.31))
            self.egg(
                0.091 * a, 1.249, -0.074, 0.006, 0.017, 0.012, [3, 0.24, 0.094, 0.046]
            )
            self.line(
                (0.083 * a, 1.271, -0.078), (0.079 * a, 1.274, -0.192), 0.0022, rubber
            )
            self.cable(
                [
                    [0.081 * a, 1.274, -0.191],
                    [0.065 * a, 1.252, -0.207],
                    [0.027 * a, 1.253, -0.218],
                    [0.013 * a, 1.28, -0.219],
                    [0.06 * a, 1.284, -0.207],
                    [0.081 * a, 1.274, -0.191],
                ],
                0.0018,
                dark,
            )
        self.egg(0, 1.313, -0.079, 0.102, 0.115, 0.128, hair, R(x=0.25), 48)
        self.egg(0, 1.268, -0.029, 0.083, 0.095, 0.083, hair)
        rng = self.rng
        for j in range(670):
            a = rng.random() * 2 * pi
            el = rng.uniform(-0.28, 1.55)
            q = vec(
                [0.098 * cos(a) * cos(el), 0.119 * sin(el), 0.125 * sin(a) * cos(el)]
            )
            root = q + vec([0, 1.319, -0.082])
            length = rng.uniform(0.03, 0.084)
            side = (
                vec([0.32, -1, 0.25 + 0.39 * sin(a * 3)])
                if el < 0.77
                else vec([-0.37, -0.45, -1])
            )
            if q[2] < -0.07:
                side = vec([-0.5, -0.78, -0.42])
            v = unit(side) * length
            e = rng.uniform(0.008, 0.031)
            if j % 9 == 0:
                e *= 1.26
            end = root + v + unit(q) * e * 0.43
            middle = root + v * 0.43 + e * unit(q)
            r = rng.uniform(0.0021, 0.0096) if j < 389 else rng.uniform(0.00042, 0.0017)
            self.tube(
                [
                    root,
                    0.35 * root + 0.54 * middle + 0.11 * end,
                    0.13 * root + 0.50 * middle + 0.37 * end,
                    end,
                ],
                [r, r * 0.82, r * 0.54, 0.00009],
                hair,
                5,
            )

    def get(self):
        self.furnishings()
        self.seat()
        self.person()
        return np.vstack(self.vertices), np.concatenate(self.indices)


class Monitor:
    def __init__(self, ctx):
        w, h = 1920, 1080
        self.tex = ctx.texture((w, h), 3)
        self.tex.repeat_x = self.tex.repeat_y = False
        self.latest = None
        y, x = np.ogrid[-350:730, -960:960]
        img = np.zeros((h, w, 3), np.float32) + [9.0, 13.0, 19.0]
        img += np.exp(-((x / 635.0) ** 2 + (y / 379.0) ** 2))[..., None] * [8, 13, 19]
        img += np.exp(-np.sqrt(x * x + y * y)[..., None] / 127) * [32, 54, 81]
        img += np.exp(-np.sqrt((x * 0.5) ** 2 + (y * 3.5) ** 2)[..., None] / 49) * [
            36,
            66,
            81,
        ]
        self.plate = Image.fromarray(np.clip(img, 0, 255).astype("uint8"))
        d = ImageDraw.Draw(self.plate)
        rng = random.Random(714)
        for i in range(1054):
            a = rng.uniform(0, pi * 2)
            r = rng.expovariate(1 / 206) + 55
            xx = 960 + r * cos(a) * 1.82
            yy = 345 + r * sin(a)
            if yy < 481:
                v = int(rng.uniform(73, 220) * math.exp(-r / 500))
                d.ellipse((xx - 1, yy - 1, xx + 1, yy + 1), fill=(v, v + 12, v + 25))
        for j in range(8):
            a = j * pi / 4.0
            b = (j + 1) * pi / 4.0

            def point(theta, r):
                return vec([960, 347]) + r * vec([cos(theta), sin(theta)])

            p1 = point(a, 114 if j % 2 == 0 else 71)
            p2 = point(b, 71 if j % 2 == 0 else 114)
            mid = point((a + b) * 0.5, 13.0)
            d.polygon(
                [(960, 347)]
                + [
                    tuple((1 - u) ** 3 * p1 + 3 * (1 - u) * u * mid + u**3 * p2)
                    for u in np.linspace(0, 1, 30)
                ],
                fill=(232, 248, 255),
            )
        d.text(
            (960, 532), "Prism 63", font=face("sans", 97), fill="#F2F7FD", anchor="mm"
        )
        d.rounded_rectangle(
            (418, 678, 1502, 821), 71, fill="#131e29", outline="#435565", width=3
        )
        d.ellipse((1386, 700, 1484, 798), fill="#E6F1FC")
        d.line((1435, 772, 1435, 727), fill="#0B1522", width=6)
        d.line((1415, 746, 1435, 726, 1455, 746), fill="#0B1522", width=6)
        self.font = face("cjk", 53)

    def update(self, s):
        steps = (0.19, 0.31, 0.49, 0.61, 0.83, 1.04, 1.19, 1.38, 1.62)
        count = sum(s >= a for a in steps)
        key = count, s < 1.91 or 2.18 < s < 3.48, s >= 3.45
        if self.latest != key:
            screen = self.plate.copy()
            d = ImageDraw.Draw(screen)
            tx = "让我看看你的极限。" if has_cjk() else "Show me what you can do."
            tx = tx[: round(len(tx) * count / len(steps))]
            d.text((491, 746), tx, font=self.font, anchor="lm", fill="#D9E9F7")
            x = 494 + d.textlength(tx, font=self.font)
            if key[1]:
                d.rectangle((x, 720, x + 3, 778), fill="#A4F7FB")
            if key[2]:
                d.ellipse((1386, 700, 1484, 798), fill="#456277")
            self.tex.write(screen.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes())
            self.tex.build_mipmaps()
            self.latest = key
        return self.tex


class Studio:
    def __init__(self, ctx, shader, w, h):
        self.ctx = ctx
        self.p = ctx.program(
            vertex_shader=shader("studio.vert"), fragment_shader=shader("studio.frag")
        )
        self.display = Monitor(ctx)
        v, i = Model().get()
        self.vao = ctx.vertex_array(
            self.p,
            [
                (
                    ctx.buffer(v.tobytes()),
                    "3f 3f 4f 2f 1f",
                    "pos",
                    "normal",
                    "mat",
                    "st",
                    "bone",
                )
            ],
            ctx.buffer(i.tobytes()),
        )
        self.rgb = ctx.texture((w, h), 4, dtype="f2")
        self.rgb.repeat_x = self.rgb.repeat_y = False
        self.frame = ctx.framebuffer([self.rgb], ctx.depth_renderbuffer((w, h)))
