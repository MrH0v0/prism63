"""Timeline and CLI checks that can run without OpenGL or FFmpeg."""

import subprocess
import sys
import unittest

from prism63 import SCENES, timeline_for
from prism63.cues import COUNT, FPS, PASSES


class SceneTests(unittest.TestCase):
    def test_scene_selection(self):
        self.assertIs(timeline_for(), timeline_for("fire"))
        self.assertNotEqual(timeline_for().WORK, timeline_for("supernova").WORK)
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
