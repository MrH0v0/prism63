"""Timeline and CLI checks that can run without OpenGL or FFmpeg."""

import subprocess
import sys
import unittest

from prism63 import SCENES, timeline_for
from prism63.cues import COUNT, FPS, PASSES


class SceneTests(unittest.TestCase):
    def test_scene_selection(self):
        self.assertIs(timeline_for(), timeline_for("fire"))
        self.assertEqual(set(SCENES), {"fire", "supernova", "blackhole"})
        self.assertEqual(len({timeline_for(s).WORK for s in SCENES}), len(SCENES))
        with self.assertRaises(ValueError):
            timeline_for("missing")

    def test_scene_lists_match_schedule(self):
        for scene in SCENES:
            with self.subTest(scene=scene):
                tl = timeline_for(scene)
                self.assertEqual(set(tl.FIRST), set(PASSES[1:]))
                first = {}
                for i in range(COUNT):
                    name, at, end = tl.cue(i)
                    self.assertTrue(at <= i < end <= COUNT)
                    self.assertEqual(PASSES[tl.scene(i)["kind"]], name)
                    if name != "pixel":
                        first.setdefault(name, i)
                        if i == first[name]:
                            self.assertEqual(tl.LENGTH[name], end - at)
                self.assertEqual(first, tl.FIRST)
                self.assertEqual(len(set(tl.REPRISE)), FPS)
                for i, style in enumerate(tl.REPRISE, tl.REPRISE_START):
                    self.assertEqual(tl.cue(i), (style, i, i + 1))
                output = subprocess.check_output(
                    [
                        sys.executable,
                        "-X",
                        "utf8",
                        "-m",
                        "prism63",
                        "--scene",
                        scene,
                        "--list",
                    ],
                    encoding="utf-8",
                )
                rows = [line.split() for line in output.splitlines()]
                self.assertEqual([(r[0], int(r[1])) for r in rows], list(first.items()))
                self.assertEqual({r[0]: r[3] for r in rows}, tl.LABELS)

    def test_blackhole_cuts_and_camera(self):
        tl = timeline_for("blackhole")
        self.assertEqual(tl.LABELS["light"], "引力透镜")
        self.assertEqual(
            tl.WORK / tl.TITLE, timeline_for().WORK / "blackhole/blackhole.mp4"
        )
        self.assertEqual(tl.cue(96), ("ink", 96, 120))
        self.assertEqual(tl.REPRISE_START, 540)
        self.assertEqual(tl.cue(564), ("light", 564, COUNT))
        self.assertEqual(sum(d for _, _, d in tl.CUTS), COUNT)
        frames = [tl.scene(i) for i in range(COUNT)]
        self.assertTrue(
            all(b["starA"] > a["starA"] for a, b in zip(frames, frames[1:]))
        )

        # The stream passes inside the apparent shadow on the last orbit.
        def separation(frame):
            return frame["orbitR"] * frame["cam"] * frame["slope"] / frame["R"]

        self.assertGreater(separation(frames[564]), 1)
        self.assertLess(separation(frames[600]), 1)
        self.assertLess(frames[600]["starSize"], frames[564]["starSize"] / 4)
        self.assertAlmostEqual(tl.scene(600, 0)["sec"], 25.0)

    def test_ray_table_distinguishes_capture_and_escape(self):
        import numpy as np

        from prism63.rays import geodesics

        table = geodesics(w=64, h=256)
        self.assertEqual(table.shape, (256, 64, 2))
        self.assertTrue(np.isfinite(table).all())
        np.testing.assert_array_equal(table[0, :, 0], 0)
        np.testing.assert_array_equal(table[-1, :32, 0], 1)
        np.testing.assert_array_equal(table[-1, 32:, 0], 0)
        self.assertGreater(table[-1, 32, 1], table[-1, -1, 1])
        self.assertGreater(table[-1, -1, 1], 0)

    def test_supernova_cuts_and_camera(self):
        tl = timeline_for("supernova")
        self.assertEqual(tl.scene(71)["blast"], 0)
        self.assertEqual(tl.scene(72)["blast"], 1)
        self.assertLess(tl.scene(71)["R"], tl.scene(33)["R"])
        self.assertGreater(tl.scene(300)["R"], tl.scene(96)["R"])
        self.assertEqual(tl.cue(120), ("silk", 120, 144))
        self.assertEqual(tl.cue(588), ("light", 588, 708))
        self.assertEqual((tl.REPRISE_START, timeline_for().REPRISE_START), (564, 540))
        self.assertEqual(tl.LABELS["light"], "体积星云")
        self.assertEqual(timeline_for().LABELS["light"], "体积火云")
        self.assertEqual(sum(d for _, _, d in tl.CUTS), COUNT)


if __name__ == "__main__":
    unittest.main()
