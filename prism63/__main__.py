"""Command line interface. Run from the project root with python -m prism63."""

import argparse
import shutil
import subprocess
import sys

from . import SCENES, timeline_for
from .cues import COUNT, FPS, PASSES


def main():
    ap = argparse.ArgumentParser(
        description="Render the Prism 63 timeline or a selection of stills."
    )
    ap.add_argument(
        "--scene",
        choices=SCENES,
        default="fire",
        help="Timeline, subject and soundtrack (default: fire)",
    )
    ap.add_argument("frames", nargs="*", help="Style names or zero-based frame indices")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument(
        "--list", action="store_true", help="List all styles and their first frames"
    )
    mode.add_argument(
        "--movie",
        action="store_true",
        help="Render and mix a 29.5 s MP4 with the original score",
    )
    mode.add_argument(
        "--picture",
        action="store_true",
        help="Render the complete silent picture track",
    )
    ap.add_argument(
        "--width", type=int, default=1080, help="Width in pixels, divisible by 4"
    )
    ap.add_argument(
        "--quality",
        type=float,
        default=None,
        help="Ray step multiplier (0, 1], smaller is finer (fire: 0.79, supernova/blackhole: 0.55)",
    )
    ap.add_argument(
        "--override",
        choices=PASSES[1:],
        metavar="STYLE",
        help="Force one style for the requested stills",
    )
    args = ap.parse_args()
    timeline = timeline_for(args.scene)
    work = timeline.WORK
    batch = args.list or args.movie or args.picture
    if batch and (args.frames or args.override):
        ap.error("Pass frames and --override in still mode only.")
    if args.list:
        for key, first in timeline.FIRST.items():
            print(f"{key:16} {first:3}  {first / FPS:6.2f}s  {timeline.LABELS[key]}")
        return
    if not batch and not args.frames:
        ap.print_help()
        return
    if batch and not shutil.which("ffmpeg"):
        ap.error("Install FFmpeg with libx264 and add it to PATH first.")
    jobs = []
    for token in args.frames:
        if token in timeline.FIRST:
            index = timeline.FIRST[token] + timeline.LENGTH[token] // 2
        elif token.isascii() and token.isdigit() and int(token) < COUNT:
            index = int(token)
        else:
            ap.error(
                f"{token!r} is not a style or a frame in 0..{COUNT - 1}. Try --list."
            )
        jobs.append((token, index))
    import cv2

    from .render import Prism

    renderer = Prism(args.width, args.quality, scene=args.scene)
    work.mkdir(parents=True, exist_ok=True)
    if batch:
        renderer.movie()
        if args.movie:
            subprocess.run(
                [sys.executable, "-m", "prism63.sound", "--scene", args.scene],
                check=True,
            )
            subprocess.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-y",
                    "-i",
                    work / "picture.mp4",
                    "-i",
                    work / "score.wav",
                    "-map",
                    "0:v:0",
                    "-map",
                    "1:a:0",
                    "-c:v",
                    "copy",
                    "-c:a",
                    "aac",
                    "-b:a",
                    "320k",
                    "-movflags",
                    "+faststart",
                    work / timeline.TITLE,
                ],
                check=True,
            )
            print(work / timeline.TITLE)
        return
    for name, index in jobs:
        dest = work / (name + ("-" + args.override if args.override else "") + ".png")
        if not cv2.imwrite(str(dest), renderer.frame(index, override=args.override)):
            raise OSError(f"Cannot write {dest}")
        print(f"{dest}  frame {index}")


if __name__ == "__main__":
    main()
