"""Compare Prism 63 looks or cut a continuous excerpt without changing the film."""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

# Prefer the matching checkout when using its bundled skill. A separately
# installed skill uses the prism63 package in the selected Python environment.
skill = Path(__file__).resolve().parents[1]
repo = skill.parent.parent.parent
if skill.parent.parent.name == ".agents" and (repo / "prism63/render.py").is_file():
    sys.path.insert(0, str(repo))


def parse_args():
    from prism63 import SCENES, timeline_for
    from prism63.cues import COUNT, FPS

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scene", choices=SCENES, default="fire")
    modes = parser.add_subparsers(dest="mode", required=True)
    sheet = modes.add_parser("compare", help="Compare styles at the same instant")
    cut = modes.add_parser("clip", help="Keep time advancing across style changes")
    for mode, width, suffix in [(sheet, 480, ".png"), (cut, 768, ".mp4")]:
        mode.add_argument("--scene", choices=SCENES, default=argparse.SUPPRESS, help="Source picture and soundtrack")
        mode.add_argument("styles", nargs="+", metavar="STYLE",
                          help="English ID or Chinese label. Clip mode also accepts STYLE:FRAMES.")
        mode.add_argument("--width", type=int, default=width, help="Width per rendered frame")
        mode.add_argument("-o", "--out", type=Path, required=True, help=f"New {suffix} file")
    sheet.add_argument("--frame", type=int, default=510)
    cut.add_argument("--start", type=int, default=240, help="First source frame, zero-based")
    cut.add_argument("--hold", type=int, default=FPS, help="Default frames per style")
    cut.add_argument("--score", action="store_true", help="Synthesize and trim the original score")
    args = parser.parse_args()
    clip = args.mode == "clip"
    suffix = ".mp4" if clip else ".png"
    if args.out.suffix.lower() != suffix:
        parser.error(f"Output must end in {suffix}")
    if args.out.exists():
        parser.error(f"Output exists. Choose a new filename: {args.out}")
    if args.width < 128 or args.width % 4:
        parser.error("Width must be at least 128 and divisible by 4.")
    if clip and args.hold <= 0:
        parser.error("--hold must be positive.")
    timeline = timeline_for(args.scene)
    styles = {**{k: k for k in timeline.FIRST}, **{v: k for k, v in timeline.LABELS.items()}}
    args.shots = []
    for token in args.styles:
        style, sep, frames = token.partition(":")
        name = styles.get(style.lower())
        if name is None:
            parser.error(f"Unknown style {style!r}. Run python -m prism63 --scene {args.scene} --list.")
        if sep and (not clip or not frames.isdecimal() or int(frames) < 1):
            parser.error("Use STYLE:FRAMES only for clips, with a positive frame count.")
        hold = int(frames) if sep else (args.hold if clip else 1)
        args.shots.append((name, hold))
    start = args.start if clip else args.frame
    args.count = sum(n for _, n in args.shots) if clip else 1
    if start < 0 or start + args.count > COUNT:
        parser.error(f"Requested frames {start}..{start+args.count-1}, available 0..{COUNT-1}.")
    if clip and not shutil.which("ffmpeg"):
        parser.error("FFmpeg with libx264 is required for clips.")
    return args


def compare(renderer, args, dest):
    from PIL import Image, ImageDraw

    from prism63.fonts import face

    w, h = renderer.w, renderer.h
    cols = min(3, len(args.shots))
    rows = (len(args.shots) + cols - 1) // cols
    gap, caption = max(4, w // 50), max(24, w // 11)
    font = face("mono", max(11, w // 24))
    board = Image.new("RGB", (cols*(w+gap)+gap, rows*(h+caption)+gap), "#0c0e12")
    draw = ImageDraw.Draw(board)
    for n, (style, _) in enumerate(args.shots):
        x, y = gap+n%cols*(w+gap), gap+n//cols*(h+caption)
        bgr = renderer.frame(args.frame, override=style)
        board.paste(Image.fromarray(bgr[:, :, ::-1]), (x, y))
        draw.text((x, y+h+caption//2), style, font=font, anchor="lm", fill="#f3f4f7")
        draw.text((x+w, y+h+caption//2), f"f{args.frame:03}", font=font, anchor="rm", fill="#ffa06f")
    board.save(dest)


def clip(renderer, args, dest):
    from prism63.cues import FPS

    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-f", "rawvideo", "-pix_fmt", "bgr24",
           "-s", f"{renderer.w}x{renderer.h}", "-framerate", str(FPS), "-i", "pipe:0"]
    if args.score:
        import prism63

        # Synthesize this scene in private so the user’s original mix stays untouched.
        env = os.environ.copy()
        env["PYTHONPATH"] = os.pathsep.join(
            filter(None, (str(Path(prism63.__file__).resolve().parent.parent), env.get("PYTHONPATH")))
        )
        subprocess.run([sys.executable, "-m", "prism63.sound", "--scene", args.scene], cwd=dest.parent,
                       env=env, stdout=subprocess.DEVNULL, check=True)
        duration = args.count / FPS
        fade = min(.08, duration / 4)
        cmd += ["-ss", str(args.start/FPS), "-t", str(duration),
                "-i", str(dest.parent / renderer.timeline.WORK / "score.wav"),
                "-af", f"afade=t=in:d={fade},afade=t=out:st={duration-fade}:d={fade}",
                "-c:a", "aac", "-b:a", "256k"]
    cmd += ["-c:v", "libx264", "-threads", "4", "-crf", "16", "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", str(dest)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        i = args.start
        for style, hold in args.shots:
            print(f"{i:03}..{i+hold-1:03}  {style}", flush=True)
            for _ in range(hold):
                proc.stdin.write(memoryview(renderer.frame(i, override=style)))
                i += 1
    if proc.returncode:
        raise subprocess.CalledProcessError(proc.returncode, cmd)
    print(f"{args.count} frames at {FPS} fps, {args.count/FPS:g} s")


def main():
    args = parse_args()
    from prism63.render import Prism

    renderer = Prism(w=args.width, scene=args.scene)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.out.parent) as temp:
        dest = Path(temp).resolve() / ("render" + args.out.suffix.lower())
        (compare if args.mode == "compare" else clip)(renderer, args, dest)
        with dest.open("rb") as src, args.out.open("xb") as dst:
            shutil.copyfileobj(src, dst)
    print(args.out.resolve())


if __name__ == "__main__":
    main()
