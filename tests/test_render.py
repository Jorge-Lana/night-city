"""Regression tests for data mapping, personalization and isometric traffic."""

import math
import re
import unittest
import xml.etree.ElementTree as ET

from night_city.render import render_svg, tower
from night_city.validate import validate


NS = "{http://www.w3.org/2000/svg}"
THEMES = ("midnight", "aurora", "sunset")
LOGIN = "Skyline-42"


def numbers(value):
    return [float(n) for n in re.findall(r"-?(?:\d+\.?\d*|\.\d+)", value)]


class RenderTests(unittest.TestCase):
    def test_themes_change_paint_but_preserve_geometry_and_activity(self):
        def without_palette(svg):
            neutral = re.sub(r'data-theme="[^"]+"', "", svg)
            return re.sub(r"#[a-fA-F0-9]{6}", "#color", neutral)

        heights = [0, 11, 70, 140] * 13
        default = render_svg(heights, 730, LOGIN)
        self.assertEqual(default, render_svg(heights, 730, LOGIN, "midnight"))
        geometry = without_palette(default)
        palettes = set()
        for theme in THEMES:
            with self.subTest(theme=theme):
                svg = render_svg(heights, 730, LOGIN, theme)
                root = ET.fromstring(svg)
                self.assertEqual(root.get("data-theme"), theme)
                # Only paint and the palette name should change across themes.
                palettes.add(tuple(node.get("stop-color") for node in root.iter(NS + "stop")))
                self.assertTrue(without_palette(svg) == geometry, "Theme altered more than paint")
        self.assertEqual(len(palettes), len(THEMES))

    def test_minimum_and_maximum_login_are_preserved_in_all_themes(self):
        for login in ("A", "A-" + "b" * 36 + "9"):
            for theme in THEMES:
                with self.subTest(login=login, theme=theme):
                    svg = render_svg([140] * 52, 10**9, login, theme)
                    validate(svg, login)
                    self.assertLess(len(svg.encode("utf-8")), 1024 * 1024)
                    root = ET.fromstring(svg)
                    self.assertEqual(root.findtext(NS + "title"), f"Night City — {login}")
                    self.assertTrue(root.get("aria-label").startswith(f"Night City for {login}."))
                    labels = [n.text for n in root.iter(NS + "text") if n.text.startswith("@")]
                    self.assertEqual(labels, [f"@{login}"])

    def test_rejects_unsafe_usernames_and_unknown_themes(self):
        for value in ("", "a" * 40, 'x" onload="bad', "</text><script/>", "x&#60;", "a\nb", "a--b"):
            with self.subTest(login=value), self.assertRaises(ValueError):
                render_svg([0] * 52, 0, value)
        for value in ("", "unknown", 'midnight" onload="alert(1)', "url(//example.invalid)"):
            with self.subTest(theme=value), self.assertRaises(ValueError):
                render_svg([0] * 52, 0, LOGIN, value)

    def test_render_rejects_invalid_data_shapes_and_ranges(self):
        for heights in ([0] * 51, [0] * 53):
            with self.assertRaises(ValueError):
                render_svg(heights, 102, LOGIN)
        for value in (-1, *range(1, 11), 141, True, "70", 70.5):
            with self.subTest(peak=value), self.assertRaises(ValueError):
                render_svg([0] * 51 + [value], 102, LOGIN)
        for value in (-1, 10**9 + 1, True, "102", 1.5):
            with self.subTest(total=value), self.assertRaises(ValueError):
                render_svg([0] * 52, value, LOGIN)

    def test_total_active_count_and_trailing_streak_are_independent(self):
        for heights, active, streak in (
            ([0] * 52, 0, 0),
            ([140] * 52, 52, 52),
            ([70] * 51 + [0], 51, 0),
            ([11] * 49 + [0, 70, 140], 51, 2),
            ([0] * 51 + [11], 1, 1),
        ):
            with self.subTest(active=active, streak=streak):
                root = ET.fromstring(render_svg(heights, 731, LOGIN))
                texts = [node.text for node in root.iter(NS + "text")]
                self.assertEqual(texts[texts.index("CONTRIBUTIONS") - 1], "731")
                self.assertEqual(texts[texts.index("ACTIVE WEEKS") - 1], f"{active} / 52")
                self.assertEqual(texts[texts.index("WEEK STREAK") - 1], str(streak))

    def test_timeline_preserves_calendar_order_and_relative_heights(self):
        # Check weeks on both sides of a row boundary and repeated peaks.
        peaks = {0: 140, 12: 11, 13: 70, 25: 140, 51: 11}
        heights = [peaks.get(i, 0) for i in range(52)]
        root = ET.fromstring(render_svg(heights, 100, LOGIN))
        lots = root.findall(".//*[@class='lot']")
        self.assertEqual(len(lots), 52)
        actual = {int(lot.get("data-week")): int(lot.get("data-intensity")) for lot in lots}
        self.assertEqual(actual, dict(enumerate(heights)))
        bars = root.findall(".//*[@id='timeline']/*[@class='week']")
        self.assertEqual(len(bars), 52)
        xs = [float(bar.get("x")) for bar in bars]
        self.assertTrue(all(a < b for a, b in zip(xs, xs[1:])))
        sizes = [float(bar.get("height")) for bar in bars]
        baseline = min(sizes)
        self.assertEqual({i for i, h in enumerate(sizes) if h > baseline}, set(peaks))
        self.assertLess(sizes[12], sizes[13])
        self.assertLess(sizes[13], sizes[0])
        self.assertEqual(sizes[0], sizes[25])
        self.assertEqual(sizes[12], sizes[51])

    def test_latest_marker_stays_on_final_lot_even_when_it_is_a_park(self):
        for intensity in (0, 11, 140):
            with self.subTest(intensity=intensity):
                root = ET.fromstring(render_svg([70] * 51 + [intensity], 180, LOGIN))
                markers = root.findall(".//*[@class='latest']")
                self.assertEqual(len(markers), 1)
                latest = root.find(".//*[@data-week='51']")
                self.assertIn(markers[0], latest)
                self.assertEqual(latest.get("data-intensity"), str(intensity))
                has_windows = any("window" in item.get("class", "").split() for item in latest.iter())
                self.assertEqual(has_windows, bool(intensity))

    def test_four_tower_shapes_at_the_same_position_and_height(self):
        shapes = set()
        for week in range(4):
            root = ET.fromstring(f'<svg>{tower(0, 0, 120, week, "#ffffff")}</svg>')
            shapes.add(tuple(face.get("points") for face in root.iter("polygon")))
        self.assertEqual(len(shapes), 4)

    def test_both_cars_stay_upright_on_opposing_outer_lanes(self):
        root = ET.fromstring(render_svg([0] * 52, 0, LOGIN))
        streets = root.findall(".//*[@class='street']")
        cars = root.findall(".//*[@class='moving traffic']")
        self.assertEqual(len(cars), 2)
        for car, street, direction in zip(cars, (streets[0], streets[-1]), (1, -1)):
            # Project both ends of the motion into the coordinates of the drawn lane.
            a, b, c, d = numbers(street.get("d"))
            x, y, degrees = numbers(car.get("transform"))
            angle = math.radians(degrees)
            motion = car.find(".//" + NS + "animateMotion")
            distance = float(motion.get("path").split("H")[1])
            self.assertGreater(distance * math.cos(angle) * direction, 0)
            for offset in (0, distance):
                px, py = x + offset * math.cos(angle), y + offset * math.sin(angle)
                self.assertLess(a, px)
                self.assertLess(px, c)
                self.assertAlmostEqual(py, b + (px-a) * (d-b) / (c-a), delta=.15)

            body = car.find(".//*[@class='supercar']")
            sx, sy = numbers(body.get("transform"))
            self.assertGreater(sx, 0)
            wheels = body.findall(NS + "g")
            self.assertEqual(len(wheels), 2)
            for wheel in wheels:
                _, wheel_y = numbers(wheel.get("transform"))
                # In screen space positive y points down, even on the return lane.
                self.assertGreater(wheel_y * sy * math.cos(angle), 0)

    def test_animations_stay_self_contained_and_respect_reduced_motion(self):
        svg = render_svg([70] * 52, 102, LOGIN)
        root = ET.fromstring(svg)
        self.assertIn("@keyframes", svg)
        self.assertRegex(svg, r"prefers-reduced-motion: reduce.*display:none.*animation:none")
        self.assertEqual(len(list(root.iter(NS + "animateMotion"))), 3)
        self.assertIsNotNone(root.find(".//*[@class='moving train']"))
        self.assertNotRegex(svg, r"https?://(?!www\.w3\.org/)|javascript:|@import")
        for target in re.findall(r"url\(([^)]*)\)", svg):
            self.assertTrue(target.startswith("#"))


if __name__ == "__main__":
    unittest.main()
