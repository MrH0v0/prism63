"""Check the encoded film against its frame log, fresh renders and a decoded soundtrack."""

import argparse
import json
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw

from . import SCENES, timeline_for
from .cues import COUNT, FPS
from .fonts import face
from .render import Prism


def fingerprint(img):
    return cv2.resize(img, (256, 128), interpolation=cv2.INTER_AREA).astype(np.float32)


def check(scene="fire"):
    if not __debug__:
        raise RuntimeError("Please run without -O so that checks are enabled.")
    timeline = timeline_for(scene)
    work = timeline.WORK
    video = work / timeline.TITLE
    start = timeline.REPRISE_START
    end = start + len(timeline.REPRISE)
    log = json.loads((work / "frames.json").read_text())
    assert len(log) == COUNT and len(timeline.FIRST) == 63
    assert [r["style"] for r in log[start:end]] == timeline.REPRISE
    assert len(set(timeline.REPRISE)) == 24
    assert all(
        v["index"] == i and v["style"] == timeline.cue(i)[0] for i, v in enumerate(log)
    )
    if scene == "fire":
        assert all(
            b["t"] > a["t"] and b["H"] > a["H"] and b["R"] > a["R"]
            for a, b in zip(log[18:], log[19:])
        )
    elif scene == "supernova":
        assert all(row["blast"] == (i >= 72) for i, row in enumerate(log))
        assert log[40]["R"] > 20 * log[70]["R"]
        assert all(b["R"] > a["R"] for a, b in zip(log[72:588], log[73:589]))
        assert log[618]["R"] > log[680]["R"]
    elif scene == "blackhole":
        assert all(b["starA"] > a["starA"] for a, b in zip(log, log[1:]))
        # Projected orbit and shadow use the same zoom during the last turn.
        before, after = log[end], log[600]
        assert before["orbitR"] > before["R"] / (before["cam"] * before["slope"])
        assert after["orbitR"] < after["R"] / (after["cam"] * after["slope"])
        assert after["starSize"] < before["starSize"] / 4
    if scene != "fire":
        assert all(row["sec"] == (i + 0.5) / FPS for i, row in enumerate(log))
    cap = cv2.VideoCapture(str(video))
    assert cap.isOpened(), (
        f"Run python -m prism63 --scene {scene} --movie to create {video}"
    )
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    picks = {
        first + timeline.LENGTH[k] // 2: k
        for k, first in timeline.FIRST.items()
        if k != "light"
    }
    picks[{"fire": 45, "supernova": 33, "blackhole": 47}[scene]] = "light"
    ticks, reprise, samples = [], [], []
    sheet = Image.new("RGB", (7 * 368 + 12, 9 * 224 + 12), "#0c0e12")
    draw = ImageDraw.Draw(sheet)
    label = face("mono", 19)
    levels = []
    prev = None
    for i in range(COUNT):
        ok, img = cap.read()
        assert ok and img.shape[:2] == (width // 2, width), f"Frame {i}"
        ticks.append(cap.get(cv2.CAP_PROP_POS_MSEC))
        fp = fingerprint(img)
        if 18 < i < 700:
            assert not np.array_equal(fp, prev), f"Duplicate at {i}"
        levels.append(cv2.cvtColor(fp, cv2.COLOR_BGR2GRAY).mean())
        if 18 <= i < 700:
            assert levels[-1] >= 1, f"Dark frame at {i}"
        if start <= i < end:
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
                f"f{timeline.FIRST[picks[i]]:03}",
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
    if scene == "blackhole":
        assert levels[599] > 2 * levels[615], "Missing capture flash"
        assert levels[672] > 5 and levels[-1] < 0.1, "Missing final fade"
    assert len(samples) == 63
    stack = np.stack(samples)
    closest = min(
        np.partition(np.abs(stack - fp).mean(axis=(1, 2, 3)), 1)[1] for fp in samples
    )
    assert closest > 5, f"Styles too similar: {closest:.3f}"
    sheet.save(work / "atlas.jpg", quality=89, optimize=True)
    print(
        f"Video: {COUNT} frames at {FPS} fps, {len(samples)} styles, closest pair MAE {closest:.2f}"
    )

    # The one-frame cuts must match re-rendered references in the correct order.
    renderer = Prism(width, log[start].get("quality"), scene=scene)
    refs = np.stack([fingerprint(renderer.frame(i)) for i in range(start, end)])
    for i, actual in enumerate(reprise):
        err = np.abs(refs - actual).mean(axis=(1, 2, 3))
        second = np.sort(err)[1]
        assert np.argmin(err) == i and err[i] < 11 and second > 1.45 * err[i], (
            start + i,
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
    if scene == "fire":
        assert rms[2700:2704].mean() > 3 * rms[2697:2700].mean()
    elif scene == "blackhole":
        # The last pass peaks at 25 s, drops out, then opens into a quiet coda.
        hit = rms[2500:2510].mean()
        rest = rms[2532:2579].mean()
        assert hit > 0.1 and hit > 12.6 * rest, "Missing impact or dropout at capture"
        assert rms[2620:2670].mean() > 2 * rest and rms[-1] < 0.001, "Missing coda"
    elif scene == "supernova":
        # Verify the initial flash and final return to the stellar remnant.
        for frame in (72, 588):
            pos = frame * 48000 // FPS
            before = audio[pos - 2000 : pos]
            after = audio[pos : pos + 2000]
            assert np.mean(after**2) > 4 * np.mean(before**2), f"Missed hit at {frame}"
        assert rms[-1] < 0.001, "Soundtrack did not fade out"
    print(
        f"Audio: stereo, {n / 48000:g} s, peak {20 * np.log10(np.max(np.abs(audio))):.2f} dBFS"
    )
    print("PASS", work / "atlas.jpg")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scene", choices=SCENES, default="fire")
    check(parser.parse_args().scene)
