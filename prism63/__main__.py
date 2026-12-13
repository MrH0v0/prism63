"""Command line interface. Run from the project root with python -m prism63."""

import argparse
import shutil
import subprocess
import sys

from .cues import COUNT, FIRST, FPS, LABELS, LENGTH, TITLE, WORK


def main():
    ap = argparse.ArgumentParser(
        description="Render the Prism 63 timeline or a selection of stills."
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
        default=0.79,
        help="Ray step multiplier (0, 1], smaller is finer",
    )
    ap.add_argument(
        "--override",
        choices=list(FIRST),
        metavar="STYLE",
        help="Force one style for the requested stills",
    )
    args = ap.parse_args()
    batch = args.list or args.movie or args.picture
    if batch and (args.frames or args.override):
        ap.error("Pass frames and --override in still mode only.")
    if args.list:
        for key, first in FIRST.items():
            print(f"{key:16} {first:3}  {first / FPS:6.2f}s  {LABELS[key]}")
        return
    if not batch and not args.frames:
        ap.print_help()
        return
    if batch and not shutil.which("ffmpeg"):
        ap.error("Install FFmpeg with libx264 and add it to PATH first.")
    jobs = []
    for token in args.frames:
        if token in FIRST:
            index = FIRST[token] + LENGTH[token] // 2
        elif token.isascii() and token.isdigit() and int(token) < COUNT:
            index = int(token)
        else:
            ap.error(
                f"{token!r} is not a style or a frame in 0..{COUNT - 1}. Try --list."
            )
        jobs.append((token, index))
    import cv2

    from .render import Prism

    renderer = Prism(args.width, args.quality)
    WORK.mkdir(exist_ok=True)
    if batch:
        renderer.movie()
        if args.movie:
            subprocess.run([sys.executable, "-m", "prism63.sound"], check=True)
            subprocess.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-y",
                    "-i",
                    WORK / "picture.mp4",
                    "-i",
                    WORK / "score.wav",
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
                    WORK / TITLE,
                ],
                check=True,
            )
            print(WORK / TITLE)
        return
    for name, index in jobs:
        dest = WORK / (name + ("-" + args.override if args.override else "") + ".png")
        if not cv2.imwrite(str(dest), renderer.frame(index, override=args.override)):
            raise OSError(f"Cannot write {dest}")
        print(f"{dest}  frame {index}")


if __name__ == "__main__":
    main()
