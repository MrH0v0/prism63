"""Render a single frame or encode the complete timeline."""

import json
import subprocess as sp
import time

import cv2
import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw

from . import base
from .cues import COUNT, FPS, NEW, PASSES, WORK, cue, scene
from .fonts import face, has_cjk


def atlas(ctx):
    lines = [
        "万千星火凌空而起山河日月尽入画中",
        "天地玄黄宇宙洪荒日月盈昃辰宿列张",
        "金木水火土风雷电光影明灭云气星辰",
        "无穷万象一念生花海潮翻涌长夜破晓",
    ]
    chars = "".join(lines)
    assert len(chars) == 64
    size = 96
    a = Image.new("L", (size * 8, size * 8))
    d = ImageDraw.Draw(a)
    font = face("cjk", 88)
    if not has_cjk():
        chars = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz*+"
    for i, c in enumerate(chars):
        d.text(
            ((i % 8 + 0.5) * size, (i // 8 + 0.455) * size),
            c,
            font=font,
            anchor="mm",
            fill=255,
        )
    tx = ctx.texture(a.size, 1, a.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes())
    tx.build_mipmaps()
    return tx


props = {
    "blossom": 9400,
    "pearls": 23000,
    "cranes": 3550,
    "butterflies": 4700,
    "daisies": 6000,
    "lanterns": 4400,
    "studs": 0,
    "streamers": 9600,
}
metals = {"mercury", "porcelain", "soap", "lava"}
filaments = {"silk": 2240, "comets": 1040}


class Prism(base.Relay):
    def __init__(self, w=1080, q=0.79):
        if w < 128 or w % 4:
            raise ValueError("Width must be a multiple of four, at least 128.")
        if not 0 < q <= 1:
            raise ValueError("Quality must be in (0, 1].")
        super().__init__(w, q)
        self.typeface = atlas(self.c)
        a = self.c.texture((w, self.h), 4, dtype="f1")
        a.repeat_x = a.repeat_y = False
        self.bufs["finish"] = self.c.framebuffer([a])

    def physical(self, style, u):
        self.bufs["geo"].clear()
        c = self.c
        if style in filaments:
            c.enable(gl.BLEND)
            c.blend_func = gl.ONE, gl.ONE
            self.call("filament", "geo", u, filaments[style] * 64 * 6)
            c.disable(gl.BLEND)
        else:
            c.enable(gl.DEPTH_TEST)
            if style in metals:
                nx, ny = 336, 192
                self.call("metal", "geo", dict(u, divs=(nx, ny)), nx * ny * 12)
            elif style == "studs":
                self.call("brick", "geo", u, 53 * 53 * 40 * 36)
            elif style in props:
                self.call(
                    "paper", "geo", dict(u, objects=props[style]), props[style] * 6
                )
            c.disable(gl.DEPTH_TEST)
        self.tex("geo").build_mipmaps()

    def frame(self, i, offset=0.33, override=None, raw=False):
        """Return a top-down uint8 BGR frame, or bottom-up RGBA with raw=True."""
        if not 0 <= i < COUNT:
            raise ValueError(f"Frame index must be between 0 and {COUNT - 1}.")
        if override is not None and override not in PASSES[1:]:
            raise ValueError(f"Unknown style: {override}")
        kind, _, _ = cue(i)
        name = override or kind
        u = scene(i, offset)
        u.update(
            kind=PASSES.index(name), res=(self.w, self.h), aspect=2.0, quality=self.q
        )
        if name != "pixel":
            self.call("world", "world", u)
            for n in range(2):
                self.tex("world", n).build_mipmaps()
        g = dict(lightMap=self.tex("world"), field=self.tex("world", 1))
        target = "finish"
        if name == "light":
            room = self.tex("wet")
            if u["aperture"] > 0.0:
                if self.room is None:
                    self.room = base.studio.Studio(self.c, base.read, self.w, self.h)
                room = base.interior(self.room, u)
            self.call("sea", "sea", u, land=self.tex("world"), room=room)
            self.tex("sea").build_mipmaps()
            self.call("post", "post", u, photo=self.tex("sea"))
            if i >= 564:
                self.call("lightning", "finish", u, photograph=self.tex("post"), **g)
            else:
                target = "post"
        else:
            if name == "plot":
                self.eq.write(base.eq_layer(self.c, u))
                self.eq.build_mipmaps()
            if name == "ink":
                if self.last != i - 1:
                    self.bufs["cloth"].clear()
                self.call("wash", "wet", u, prev=self.tex("cloth"), **g)
                self.bufs["cloth"], self.bufs["wet"] = (
                    self.bufs["wet"],
                    self.bufs["cloth"],
                )
                self.tex("cloth").build_mipmaps()
                self.last = i
            if name in ("stars", "mesh", "glass", "blocks", "blueprint", "pearl"):
                self.geometry(name, u)
            if name == "oil":
                self.strokes(u, g)
            if name in props or name in filaments or name in metals:
                self.physical(name, u)
            if name in NEW:
                self.call(
                    "express",
                    "art",
                    u,
                    meshMap=self.tex("geo"),
                    characters=self.typeface,
                    glyphs=self.glyph,
                    **g,
                )
            else:
                self.call(
                    "art",
                    "art",
                    u,
                    glyphs=self.glyph,
                    characters=self.seal,
                    equations=self.eq,
                    meshMap=self.tex("geo"),
                    paperMap=self.tex("cloth"),
                    paintMap=self.tex("paint"),
                    **g,
                )
            self.tex("art").build_mipmaps()
            self.call(
                "finish", "finish", u, plate=self.tex("art"), field=self.tex("world", 1)
            )
        pix = self.bufs[target].read(components=4, alignment=4)
        p = np.frombuffer(pix, dtype=np.uint8).reshape(self.h, self.w, 4)
        return p if raw else np.ascontiguousarray(p[::-1, :, :3][:, :, ::-1])

    def sample(self, i):
        if 630 <= i < 668:
            k = 10 if 632 <= i < 641 else 6
            window = 0.214 if i < 648 else 0.335
            total = np.zeros((self.h, self.w, 4), np.uint16)
            for j in range(k):
                total += self.frame(i, 0.33 + window * ((j + 0.5) / k - 0.5), raw=True)
            return cv2.convertScaleAbs(total, alpha=1.0 / k)
        if cue(i)[0] == "light":
            return cv2.addWeighted(
                self.frame(i, 0.14, raw=True),
                0.5,
                self.frame(i, 0.53, raw=True),
                0.5,
                0,
            )
        return self.frame(i, raw=True)

    def movie(self):
        WORK.mkdir(exist_ok=True)
        cmd = [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "warning",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgba",
            "-video_size",
            f"{self.w}x{self.h}",
            "-framerate",
            str(FPS),
            "-i",
            "pipe:0",
            "-an",
            "-vf",
            "vflip,scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd,format=yuv420p",
            "-c:v",
            "libx264",
            "-threads",
            "8",
            "-preset",
            "medium",
            "-crf",
            "15.5",
            "-g",
            "48",
            "-color_primaries",
            "bt709",
            "-colorspace",
            "bt709",
            "-color_trc",
            "bt709",
            "-movflags",
            "+faststart",
            str(WORK / "picture.mp4"),
        ]
        logs = []
        start = time.perf_counter()
        proc = sp.Popen(cmd, stdin=sp.PIPE)
        try:
            for i in range(COUNT):
                a = self.sample(i)
                proc.stdin.write(memoryview(a))
                logs.append(dict(index=i, style=cue(i)[0], quality=self.q, **scene(i)))
                if i % 24 == 23:
                    print(
                        i + 1,
                        cue(i)[0],
                        round(time.perf_counter() - start, 1),
                        flush=True,
                    )
        finally:
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError("encoder")
        (WORK / "frames.json").write_text(json.dumps(logs))
        print("Complete", len(logs), flush=True)
