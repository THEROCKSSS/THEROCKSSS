import datetime
import hashlib
import os
import sys
import unittest
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import generate_scene as gs  # noqa: E402
import scene_v1  # noqa: E402


# sha256 of iteration 1's output. The t=0 digest is the shipped assets/scene.svg
# from commit b3b6d08 - the art that was live on the profile before the ladder.
FROZEN_SHA = {
    0.0: "efff27af0d6c25ce7169a9666c729c4451d5c3528202d0c33e5c18e6045a8648",
    2.4: "5276b388724931683ea2b14a593e0ac6ce38fa5099a5f5fcf74c4e6503e72b75",
}

class LadderTests(unittest.TestCase):
    def test_iteration_1_is_the_scene_that_shipped(self):
        """A hash, not a call.

        Comparing ``generate_scene.build(t, 1)`` to ``scene_v1.build(t)`` is a
        tautology - stage 1 *is* ``return build_v1(...)`` - so it could never
        fail and guarded nothing. These digests are the real anchor: the t=0
        one is the sha256 of the ``assets/scene.svg`` that was live on
        github.com/THEROCKSSS before the ladder existed (commit b3b6d08).
        Any edit to scene_v1.py breaks it.
        """
        for t, want in FROZEN_SHA.items():
            got = hashlib.sha256(gs.build(t, 1).encode("utf-8")).hexdigest()
            self.assertEqual(got, want,
                             "scene_v1.build() changed at t=%s - iteration 1 is "
                             "frozen, edit generate_scene.py instead" % t)
        self.assertEqual(len(gs.build(0.0, 1)), 162767)

    def test_every_iteration_builds_and_parses(self):
        for stage in range(1, 11):
            svg = gs.build(0.0, stage, "winter")
            ET.fromstring(svg)
            self.assertIn('aria-labelledby="t d"', svg)
            self.assertIn("<title id=\"t\">", svg)
            self.assertIn('<desc id="d">', svg)

    def test_each_iteration_adds_something(self):
        """Iteration N must not be iteration N-1 with a different caption."""
        seen = {}
        for stage in range(2, 11):
            svg = gs.build(0.0, stage, "winter")
            self.assertNotEqual(svg, gs.build(0.0, stage - 1, "winter"),
                                "iteration %d changed nothing" % stage)
            seen[stage] = len(svg)
        self.assertEqual(len(set(seen.values())), len(seen))

    def test_stage_notes_cover_the_ladder(self):
        numbers = [n for n, _, _ in gs.STAGE_NOTES]
        self.assertEqual(numbers, list(range(1, 11)))
        self.assertTrue(all(note for _, _, note in gs.STAGE_NOTES))

    def test_build_is_deterministic(self):
        for stage in (1, 5, 10):
            for season in gs.SEASON_ORDER:
                a = gs.build(2.4, stage, season)
                b = gs.build(2.4, stage, season)
                self.assertEqual(a, b)


class LoopTests(unittest.TestCase):
    def test_loop_closes_from_the_weather_pass_on(self):
        """Every animated period divides LOOP, so t=LOOP must equal t=0."""
        for stage in (7, 8, 9, 10):
            for season in gs.SEASON_ORDER:
                self.assertEqual(gs.build(0.0, stage, season),
                                 gs.build(gs.LOOP, stage, season),
                                 "loop does not close at iteration %d/%s"
                                 % (stage, season))

    def test_early_iterations_inherit_the_original_loose_loop(self):
        """Iteration 1 shipped with per-flake speeds of 0.8-1.2x, so its snow
        teleported at the loop point. That is the bug the weather pass fixes -
        keep it visible here rather than pretending the loop was always clean."""
        self.assertNotEqual(gs.build(0.0, 6), gs.build(gs.LOOP, 6))
        self.assertNotEqual(gs.build(0.0, 1), gs.build(gs.LOOP, 1))

    def test_frame_count_matches_the_documented_duration(self):
        self.assertEqual(int(round(gs.LOOP * 12.5)), 60)


class SeasonTests(unittest.TestCase):
    def test_every_season_builds_and_differs(self):
        seen = set()
        for season in gs.SEASON_ORDER:
            svg = gs.build(0.0, 10, season)
            ET.fromstring(svg)
            self.assertIn(season, svg)
            seen.add(svg)
        self.assertEqual(len(seen), 4, "two seasons render identically")

    def test_seasons_do_not_exist_before_iteration_9(self):
        """Below the season pass the scene is winter whatever you ask for."""
        self.assertEqual(gs.build(0.0, 8, "autumn"), gs.build(0.0, 8, "winter"))

    def test_month_mapping(self):
        cases = {1: "winter", 3: "spring", 6: "summer", 9: "autumn", 12: "winter"}
        for month, expected in cases.items():
            self.assertEqual(gs.season_for(datetime.date(2026, month, 15)), expected)


class ChristmasTests(unittest.TestCase):
    """Mira's point: ~490 lines of new Christmas logic had no test at all."""

    def test_christmas_differs_from_classic_and_parses(self):
        classic = gs.build(0.0, 10, "winter")
        xmas = gs.build(0.0, 10, "winter", theme="christmas")
        ET.fromstring(xmas)
        self.assertNotEqual(classic, xmas)
        self.assertIn('data-theme="christmas"', xmas)
        self.assertIn('data-theme="classic"', classic)

    def test_no_santa_removes_him_but_keeps_the_decorations(self):
        with_santa = gs.build(0.0, 10, "winter", theme="christmas")
        without = gs.build(0.0, 10, "winter", theme="christmas", no_santa=True)
        self.assertNotEqual(with_santa, without)
        self.assertIn('data-no-santa="1"', without)
        # decorations survive: the tree's star glow is not part of santa()
        self.assertIn("starGlow", without)

    def test_christmas_loop_closes(self):
        self.assertEqual(gs.build(0.0, 10, "winter", theme="christmas"),
                         gs.build(gs.LOOP, 10, "winter", theme="christmas"))

    def test_santa_never_crosses_the_branding(self):
        """The whole point of the flight path; checked on every frame, not one."""
        import re
        box = (56.0, 44.0, 500.0, 282.0)
        for i in range(60):
            svg = gs.build(i * gs.LOOP / 60, 10, "winter", theme="christmas")
            m = re.search(r'translate\((-?[\d.]+) (-?[\d.]+)\) scale\(([\d.]+)\)', svg)
            if not m:
                continue
            sx, sy, sc = (float(x) for x in m.groups())
            x0, x1 = sx - 130 * sc, sx + 34 * sc
            y0, y1 = sy - 22 * sc, sy + 10 * sc
            overlap = not (x1 < box[0] or x0 > box[2] or y1 < box[1] or y0 > box[3])
            self.assertFalse(overlap, "santa over branding on frame %d" % i)


class CheckStampTests(unittest.TestCase):
    def test_check_honours_the_theme_stamp(self):
        """--check used to rebuild as classic, so a christmas file was always stale."""
        import subprocess
        import tempfile
        script = os.path.join(ROOT, "scripts", "generate_scene.py")
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "xmas.svg")
            subprocess.run([sys.executable, script, "--theme", "christmas",
                            "--out", out], check=True, capture_output=True)
            r = subprocess.run([sys.executable, script, "--check", "--out", out],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("christmas", r.stdout)


class CropTests(unittest.TestCase):
    def test_mobile_crop_keeps_the_design_space(self):
        wide = gs.build(0.0, 10, "winter", 1440, 560)
        narrow = gs.build(0.0, 10, "winter", 880, 560, 460, 880)
        ET.fromstring(narrow)
        self.assertIn('viewBox="460 0 880 560"', narrow)
        self.assertIn('width="880"', narrow)
        self.assertNotEqual(wide, narrow)


class CliTests(unittest.TestCase):
    def test_bare_out_filename_does_not_crash(self):
        """`--out scene.svg` has an empty dirname; os.makedirs('') raises."""
        import subprocess
        import tempfile
        script = os.path.join(ROOT, "scripts", "generate_scene.py")
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run([sys.executable, script, "--out", "bare.svg"],
                               cwd=tmp, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr[-400:])
            written = os.path.join(tmp, "bare.svg")
            self.assertTrue(os.path.exists(written), "no file written")
            ET.parse(written)

    def test_init_is_not_imported_by_the_frozen_module(self):
        """scene_v1 is a library: its CLI would be a second copy of the same bug."""
        self.assertFalse(hasattr(scene_v1, "main"),
                         "scene_v1 should have no main(); use generate_scene.py")

    def test_output_is_stamped_with_what_made_it(self):
        for stage, season in ((10, "winter"), (10, "autumn"), (6, "winter")):
            svg = gs.build(0.0, stage, season)
            self.assertIn('data-iteration="%d"' % stage, svg)
            self.assertIn('data-season="%s"' % (season if stage >= 9 else "winter"), svg)

    def test_check_honours_the_committed_stamp(self):
        """Shipping an autumn or mobile hero must not fail the check that guards it."""
        import subprocess
        import tempfile
        script = os.path.join(ROOT, "scripts", "generate_scene.py")
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "autumn.svg")
            subprocess.run([sys.executable, script, "--season", "autumn", "--out", out],
                           check=True, capture_output=True)
            r = subprocess.run([sys.executable, script, "--check", "--out", out],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("autumn", r.stdout)

            # any hand edit still fails, and so does a stamp that lies
            body = open(out, encoding="utf-8").read()
            open(out, "w", encoding="utf-8").write(body.replace("</svg>", "<!--x--></svg>"))
            r = subprocess.run([sys.executable, script, "--check", "--out", out],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 1, "hand edit not detected")

            open(out, "w", encoding="utf-8").write(
                body.replace('data-season="autumn"', 'data-season="winter"'))
            r = subprocess.run([sys.executable, script, "--check", "--out", out],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 1, "a stamp that lies was not detected")

            # a stamp the generator cannot produce must fail cleanly, not traceback
            for bogus, why in (('data-season="autumn"', 'data-season="banana"'),
                               ('data-iteration="10"', 'data-iteration="99"')):
                open(out, "w", encoding="utf-8").write(body.replace(bogus, why))
                r = subprocess.run([sys.executable, script, "--check", "--out", out],
                                   capture_output=True, text=True)
                self.assertEqual(r.returncode, 1, "corrupt stamp accepted: %s" % why)
                self.assertNotIn("Traceback", r.stderr, "corrupt stamp raised instead of reporting")
                self.assertIn("cannot produce", r.stdout)


if __name__ == "__main__":
    unittest.main()
