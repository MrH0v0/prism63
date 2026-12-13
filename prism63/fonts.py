"""Prefer the original typefaces. No font files need to ship with the renderer."""

import os
from functools import lru_cache

from PIL import ImageFont


@lru_cache(maxsize=None)
def _lookup(role, size):
    candidates = {
        "cjk": (
            os.getenv("PRISM_CJK_FONT"),
            "simkai.ttf",
            "msyh.ttc",
            "NotoSerifCJK-Regular.ttc",
            "NotoSansCJK-Regular.ttc",
            "NotoSansCJKsc-Regular.otf",
            "wqy-zenhei.ttc",
        ),
        "bold": ("consolab.ttf", "DejaVuSansMono-Bold.ttf", "LiberationMono-Bold.ttf"),
        "mono": ("consola.ttf", "DejaVuSansMono.ttf", "LiberationMono-Regular.ttf"),
        "serif": ("cambria.ttc", "DejaVuSerif.ttf", "LiberationSerif-Regular.ttf"),
        "sans": ("segoeui.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf"),
    }
    for name in candidates[role]:
        if name:
            try:
                return ImageFont.truetype(name, size)
            except OSError:
                continue
    return None


def has_cjk():
    return _lookup("cjk", 32) is not None


def face(role, size):
    return (
        _lookup(role, size)
        or _lookup("sans", size)
        or ImageFont.load_default(size=size)
    )
