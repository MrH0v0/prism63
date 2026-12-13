"""Synthesize one complete scene in a fresh process with an independent mix."""

import argparse

import numpy as np
import soundfile as sf

from . import SCENES, timeline_for


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scene", choices=SCENES, default="fire")
    args = parser.parse_args()
    work = timeline_for(args.scene).WORK
    work.mkdir(parents=True, exist_ok=True)
    from .instruments import RATE

    if args.scene == "supernova":
        from .supernova_score import compose
    elif args.scene == "blackhole":
        from .blackhole_score import compose
    else:
        from .fire_score import compose
    mix = compose()
    sf.write(work / "score.wav", mix, RATE, subtype="PCM_24")
    print("Stereo, peak dBFS", 20 * np.log10(np.max(np.abs(mix))))
    print(
        "RMS dBFS / half second",
        np.round(10 * np.log10((mix.reshape(-1, 24000, 2) ** 2).mean(axis=(1, 2))), 1),
    )


if __name__ == "__main__":
    main()
