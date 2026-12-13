"""OpenGL programs, buffers, instanced geometry and the studio pass."""

import os
import re
from functools import lru_cache
from pathlib import Path

import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw

from . import studio
from .fonts import face, has_cjk

HERE = Path(__file__).resolve().parent / "shaders"


@lru_cache(maxsize=None)
def read(name):
    src = (HERE / name).read_text(encoding="utf-8")
    return re.sub(r"#include (\S+)", lambda m: read(m[1]), src)


def atlas(ctx):
    W = 48
    H = 64
    a = Image.new("L", (W * 16, H * 8))
    d = ImageDraw.Draw(a)
    font = face("bold", 60)
    for j in range(32, 127):
        d.text(
            (W * ((j % 16) + 0.5), H * ((j // 16) + 0.445)),
            chr(j),
            font=font,
            fill=255,
            anchor="mm",
        )
    tex = ctx.texture(a.size, 1, a.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes())
    tex.build_mipmaps()
    return tex


def inkseal(ctx):
    plate = Image.new("L", (128, 384))
    d = ImageDraw.Draw(plate)
    d.rounded_rectangle((9, 8, 119, 373), 9, outline=255, width=5)
    font = face("cjk", 102)
    for i, c in enumerate("六三印" if has_cjk() else "P63"):
        d.text((64, 62 + i * 116), c, font=font, anchor="mm", fill=255)
    tx = ctx.texture(
        plate.size, 1, plate.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes()
    )
    tx.build_mipmaps()
    return tx


def eq_layer(ctx, u):
    # Axis typesetting at the final gate resolution.
    a = Image.new("L", (2048, 1024))
    d = ImageDraw.Draw(a)
    mono = face("mono", 22)
    big = face("serif", 35)
    d.text(
        (56, 51), "r₀(t) = 3.32(1 − e⁻²·³⁵ᵗ) + 7.30(1 − e⁻⁰·¹¹ᵗ)", font=big, fill=232
    )
    d.text((59, 109), "h(t) = 1.70(1 − e⁻³ᵗ) + 11.80(1 − e⁻⁰·¹¹ᵗ)", font=big, fill=209)
    d.text((1982, 49), "PRISM 63", anchor="ra", font=mono, fill=238)
    d.text(
        (1982, 91),
        "t = %06.3f     r = %06.3f" % (u["t"], u["R"]),
        anchor="ra",
        font=mono,
        fill=200,
    )
    for j in range(-8, 9):
        if j:
            d.text((1024 + j * 112, 843), str(j), font=mono, anchor="mt", fill=179)
    for j in range(1, 7):
        d.text((117, 828 - j * 112), str(j), font=mono, anchor="rm", fill=171)
    return a.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes()


def interior(room, u):
    s = u["sec"]
    v = u["aperture"]
    room.frame.use()
    room.frame.clear()
    if v <= 0:
        return room.rgb
    room.ctx.enable(gl.DEPTH_TEST)
    # Pull the lens backwards through the open bay before the wall hits.
    x = 1.802 - 1.092 * v + 0.034 * (s - 23.5) * v
    pos = (x, 1.16 - 0.108 * v, -1.73 + 4.08 * v + 0.12 * max(0, s - 23.5))
    h = 0.282 + 0.093 * v
    j = max(0.0, s - 23.5)
    still = studio.pose(3.15)
    bones = studio.pose(3.49 + j * 1.56)
    bones[13:] = studio.pose(20.75 + j)[13:]
    if j == 0:
        bones = still
    room.p["bones"].write(np.ascontiguousarray(bones.transpose((0, 2, 1))).tobytes())
    for k, val in dict(
        u, location=pos, angle=0.0, gate=0.69, shift=h, t=8.0 + s - 23.5, level=1.16
    ).items():
        if k in room.p:
            room.p[k].value = val
    room.display.update(4.0).use(3)
    room.p["monitor"].value = 3
    room.vao.render()
    room.ctx.disable(gl.DEPTH_TEST)
    return room.rgb


class Relay:
    def __init__(self, w, quality, *, scene="fire"):
        self.scene = scene
        self.w = w
        self.h = h = w // 2
        self.q = quality
        backend = os.getenv("PRISM_GL_BACKEND")
        c = self.c = gl.create_standalone_context(
            require=430, **({"backend": backend} if backend else {})
        )
        print(c.info["GL_RENDERER"], w, h, flush=True)
        n = 192
        self.noise = c.texture3d((n, n, n), 4)
        self.noise.bind_to_image(0, read=False, write=True)
        c.compute_shader(read("noise.comp")).run(n // 4, n // 4, n // 4)
        c.memory_barrier()
        self.grain = c.texture(
            (1024, 1024),
            1,
            np.random.default_rng(9495)
            .integers(0, 256, (1024, 1024), dtype=np.uint8)
            .tobytes(),
        )
        self.glyph = atlas(c)
        self.seal = inkseal(c)
        self.eq = c.texture((2048, 1024), 1)
        self.bufs = {}
        self.vaos = {}
        self.room = None

        def fbo(name, n=1, dtype="f2", depth=False):
            texs = [c.texture((w, h), 4, dtype=dtype) for j in range(n)]
            for tx in texs:
                tx.repeat_x = tx.repeat_y = False
            self.bufs[name] = c.framebuffer(
                texs, c.depth_renderbuffer((w, h)) if depth else None
            )

        if scene == "blackhole":
            fbo("gas")
        fbo("world", 2)
        fbo("sea")
        fbo("post", dtype="f1")
        fbo("art")
        fbo("geo", depth=True)
        fbo("paint")
        fbo("wet")
        fbo("cloth")
        self.last = -2
        c.finish()

    def tex(self, name, i=0):
        return self.bufs[name].color_attachments[i]

    def shader(self, name):
        source = read(name)
        if self.scene != "fire":
            # Compile each material once per renderer, with the scene fixed at compile time.
            version, body = source.split("\n", 1)
            defines = "#define SPACE_SCENE\n"
            if self.scene == "blackhole":
                defines += "#define BLACKHOLE\n"
            source = version + "\n" + defines + body
        return source

    def call(self, name, target, u, nverts=3, mode=gl.TRIANGLES, **textures):
        if name not in self.vaos:
            vname = (
                name + ".vert" if (HERE / (name + ".vert")).exists() else "screen.vert"
            )
            vsrc = self.shader(vname)
            if vname != "screen.vert":
                vsrc = (
                    vsrc.replace("in vec2 uv;", "")
                    .replace("layout(location=0) out vec4 frag;", "")
                    .replace("gl_FragCoord.xy", "vec2(0.)")
                )
            p = self.c.program(
                vertex_shader=vsrc, fragment_shader=self.shader(name + ".frag")
            )
            self.vaos[name] = (p, self.c.vertex_array(p, []))
        p, vao = self.vaos[name]
        self.bufs[target].use()
        for k, v in u.items():
            if k in p:
                p[k].value = v
        for i, (k, tex) in enumerate(
            dict(tex=self.noise, grain=self.grain, **textures).items()
        ):
            if k in p:
                p[k].value = i
                tex.use(i)
        vao.render(mode=mode, vertices=nverts)

    def geometry(self, style, u):
        c = self.c
        self.bufs["geo"].clear()
        if style == "stars":
            c.enable(gl.BLEND | gl.PROGRAM_POINT_SIZE)
            c.blend_func = gl.ONE, gl.ONE
            self.call("geometry", "geo", u, 1536000, gl.POINTS)
            c.disable(gl.BLEND | gl.PROGRAM_POINT_SIZE)
        else:
            c.enable(gl.DEPTH_TEST)
            if style == "blocks":
                self.call("geometry", "geo", u, 62 * 62 * 51 * 36)
            else:
                nx, ny = (
                    (72, 34)
                    if style == "mesh"
                    else ((42, 21) if style == "glass" else (98, 49))
                )
                self.call("geometry", "geo", dict(u, divs=(nx, ny)), nx * ny * 12)
            c.disable(gl.DEPTH_TEST)
        self.tex("geo").build_mipmaps()

    def strokes(self, u, main):
        c = self.c
        self.bufs["paint"].clear(0.038, 0.046, 0.098, 1)
        c.enable(gl.BLEND)
        c.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA
        for tier, n in enumerate([16000, 52000, 149000]):
            self.call("brush", "paint", dict(u, tier=tier), n * 6, **main)
        c.disable(gl.BLEND)
        self.tex("paint").build_mipmaps()
