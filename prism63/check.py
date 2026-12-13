"""Check the encoded film against its frame log, fresh renders and a decoded soundtrack."""

import json
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw

from .cues import COUNT, FIRST, FPS, LENGTH, REPRISE, TITLE, WORK, cue
from .fonts import face
from .render import Prism


def fingerprint(img):
    return cv2.resize(img, (256, 128), interpolation=cv2.INTER_AREA).astype(np.float32)


def check():
    if not __debug__:
        raise RuntimeError("Please run without -O so that checks are enabled.")
    video = WORK / TITLE
    log = json.loads((WORK / "frames.json").read_text())
    assert len(log) == COUNT and len(FIRST) == 63
    assert [r["style"] for r in log[540:564]] == REPRISE and len(set(REPRISE)) == 24
    assert all(
        b["t"] > a["t"] and b["H"] > a["H"] and b["R"] > a["R"]
        for a, b in zip(log[18:], log[19:])
    )
    assert all(v["index"] == i and v["style"] == cue(i)[0] for i, v in enumerate(log))
    cap = cv2.VideoCapture(str(video))
    assert cap.isOpened(), f"Run python -m prism63 --movie to create {video}"
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    picks = {FIRST[k] + LENGTH[k] // 2 if k != "light" else 45: k for k in FIRST}
    ticks, reprise, samples = [], [], []
    sheet = Image.new("RGB", (7 * 368 + 12, 9 * 224 + 12), "#0c0e12")
    draw = ImageDraw.Draw(sheet)
    label = face("mono", 19)
    prev = None
    for i in range(COUNT):
        ok, img = cap.read()
        assert ok and img.shape[:2] == (width // 2, width), f"Frame {i}"
        ticks.append(cap.get(cv2.CAP_PROP_POS_MSEC))
        fp = fingerprint(img)
        if 18 < i < 700:
            assert not np.array_equal(fp, prev), f"Duplicate at {i}"
        if 18 <= i < 700:
            assert cv2.cvtColor(fp, cv2.COLOR_BGR2GRAY).mean() >= 1, (
                f"Dark frame at {i}"
            )
        if 540 <= i < 564:
            reprise.append(fp)
        if i in picks:
            n = len(samples)
            x, y = 12 + n % 7 * 368, 12 + n // 7 * 224
            tile = Image.fromarray(img[:, :, ::-1]).resize(
                (356, 178), Image.Resampling.LANCZOS
            )
            sheet.paste(tile, (x, y))
            draw.text(
                (x + 2, y + 196), f"{n + 1:02}", font=label, fill="#ffa06f", anchor="lm"
            )
            draw.text(
                (x + 42, y + 196), picks[i], font=label, fill="white", anchor="lm"
            )
            draw.text(
                (x + 353, y + 196),
                f"f{FIRST[picks[i]]:03}",
                font=label,
                fill="#9da4af",
                anchor="rm",
            )
            samples.append(fp)
        prev = fp
    assert not cap.read()[0], "Extra frames after the last cut"
    cap.release()
    assert np.allclose(np.arange(COUNT) * 1000.0 / FPS, ticks, atol=0.1), (
        "Frame timestamps drifted"
    )
    assert len(samples) == 63
    stack = np.stack(samples)
    closest = min(
        np.partition(np.abs(stack - fp).mean(axis=(1, 2, 3)), 1)[1] for fp in samples
    )
    assert closest > 5, f"Styles too similar: {closest:.3f}"
    sheet.save(WORK / "atlas.jpg", quality=89, optimize=True)
    print(
        f"Video: {COUNT} frames at {FPS} fps, {len(samples)} styles, closest pair MAE {closest:.2f}"
    )

    # The one-frame cuts must match re-rendered references in the correct order.
    renderer = Prism(width, log[540].get("quality", 0.79))
    refs = np.stack([fingerprint(renderer.frame(i)) for i in range(540, 564)])
    for i, actual in enumerate(reprise):
        err = np.abs(refs - actual).mean(axis=(1, 2, 3))
        second = np.sort(err)[1]
        assert np.argmin(err) == i and err[i] < 11 and second > 1.45 * err[i], (
            540 + i,
            err[i],
            second,
        )
    print("Reprise: 24/24 frames matched fresh renders")

    pcm = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-i",
            video,
            "-vn",
            "-f",
            "f32le",
            "pipe:1",
        ]
    )
    audio = np.frombuffer(pcm, dtype=np.float32).reshape(-1, 2)
    n = COUNT * 48000 // FPS
    assert n <= len(audio) < n + 1024 and np.max(np.abs(audio)) < 1
    rms = np.sqrt((audio[:n].reshape(-1, 480, 2) ** 2).mean(axis=(1, 2)))
    assert rms[2700:2704].mean() > 3 * rms[2697:2700].mean()
    print(
        f"Audio: stereo, {n / 48000:g} s, peak {20 * np.log10(np.max(np.abs(audio))):.2f} dBFS"
    )
    print("PASS", WORK / "atlas.jpg")


if __name__ == "__main__":
    check()
