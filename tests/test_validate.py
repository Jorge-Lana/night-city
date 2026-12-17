"""Exercise the standalone publication boundary with the actual V3 renderer."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from night_city.render import render_svg
from night_city.validate import validate, validate_file


class ValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.svg = render_svg([70] * 52, 200, "octocat", "midnight")

    def reject_change(self, before, after):
        with self.subTest(before=before, after=after):
            self.assertIn(before, self.svg)
            with self.assertRaises(ValueError):
                validate(self.svg.replace(before, after, 1), "octocat")

    def test_all_themes_and_intensity_boundaries(self):
        for theme in ("midnight", "aurora", "sunset"):
            with self.subTest(theme=theme):
                svg = render_svg([0, 11, 70, 140] * 13, 800, "A-b2", theme)
                self.assertIsNone(validate(svg, "A-b2"))
        validate(render_svg([0] * 52, 0, "octocat"), "octocat")
        validate(render_svg([140] * 52, 10000, "octocat"), "octocat")

    def test_identity_version_and_dimensions(self):
        for before, after in (
            ("night-city-v3", "night-city-v2"), ("midnight", "unknown"),
            ("0 0 1200 720", "0 0 960 1440"), ('width="1200"', 'width="900"'),
            ('height="720"', 'height="260"'), ("Night City — octocat", "Night City — other"),
            ("Night City for octocat", "Night City for other"), ("@octocat", "@other"),
        ):
            self.reject_change(before, after)
        with self.assertRaises(ValueError):
            validate(self.svg, "another-user")

    def test_calendar_requires_exactly_52_distinct_lots(self):
        for value in ("-1", "1", "52", "00", "1.5"):
            self.reject_change('data-week="0"', f'data-week="{value}"')
        self.reject_change('class="lot"', 'class="other"')
        self.reject_change("</svg>", '<g class="lot" data-week="0" data-intensity="0"/></svg>')
        for value in ("-1", "1", "10", "070", "1.5", "141", ""):
            self.reject_change('data-intensity="70"', f'data-intensity="{value}"')

    def test_timeline_requires_52_ordered_bars(self):
        self.reject_change('id="timeline"', 'id="other"')
        self.reject_change('class="week"', 'class="other"')
        self.reject_change('class="week" x="52"', 'class="week" x="1000"')
        self.reject_change("</svg>", '<rect class="week" x="1199"/></svg>')

    def test_required_animations_and_accessibility(self):
        self.reject_change('<animateMotion ', '<path ')
        self.reject_change('repeatCount="indefinite"', 'repeatCount="1"')
        self.reject_change("@media (prefers-reduced-motion: reduce)", "@media print")
        self.reject_change("<style>", "<style><g/>")
        with self.assertRaises(ValueError):
            validate(self.svg.replace("@keyframes", "frames"), "octocat")

    def test_bounded_xml_without_dtd_or_processing_instructions(self):
        for invalid in (
            "", "é" * 524289, self.svg[:-8], "\x00" + self.svg,
            '<!DOCTYPE svg [<!ENTITY x "test">]>' + self.svg,
            '<?xml-stylesheet href="//example.invalid/x"?>' + self.svg,
        ):
            with self.assertRaises(ValueError):
                validate(invalid, "octocat")

    def test_elements_attributes_and_namespaces(self):
        for tag in ("script", "foreignObject", "image", "animate", "set", "svg", "use"):
            self.reject_change("</svg>", f"<{tag}/></svg>")
        for attribute in ("onload", "onclick", "ONLOAD", "href", "xml:base"):
            self.reject_change("<svg ", f'<svg {attribute}="x" ')
        self.reject_change("<svg ", '<svg xmlns:e="urn:unreviewed" e:fill="red" ')
        self.reject_change("<style>", '<style xmlns="urn:unreviewed">')

    def test_only_resolved_local_paint_and_filter_references(self):
        for target in ("https://example.invalid/x", "//example.invalid/x", "data:image/svg+xml,x",
                       "file:x", "relative.svg", "#missing", "#glow", "#timeline", ""):
            self.reject_change("url(#sky)", f"url({target})")
        self.reject_change("url(#glow)", "url(#sky)")
        self.reject_change('id="water"', 'id="sky"')
        self.reject_change("url(#sky)", "u&#114;l(&#47;&#47;example.invalid/x)")
        self.reject_change("url(#sky)", "url(#sky")
        self.reject_change("animation-delay:", "fill:u&#114;l(relative.svg);animation-delay:")

    def test_css_injection_after_xml_decoding(self):
        for payload in (
            '@im&#112;ort "//example.invalid/x";',
            ".star {fill:u&#114;l(//example.invalid/x)}",
            ".star {fill:u&#114;l(relative.svg)}",
            r".star {fill:u\72l(relative.svg)}",
            ".star {fill:u/**/rl(relative.svg)}",
            ".star {fill:image-set(relative.svg)}",
            ".star {fill:expression(alert(1))}",
            "@media (prefers-color-scheme: dark) {.star {opacity:0}}",
            "@media (prefers-reduced-motion: reduce) {.star {fill:url(relative.svg)}}",
        ):
            self.reject_change("<style>", "<style>" + payload)

    def test_publisher_cli_runs_in_isolation_without_rewriting(self):
        script = Path(__file__).resolve().parents[1] / "night_city" / "validate.py"
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.svg"
            source.write_bytes(self.svg.encode("utf-8"))
            for username, status in (("octocat", 0), ("other", 1)):
                run = subprocess.run([sys.executable, "-I", str(script), str(source), username],
                                     capture_output=True, cwd=directory, timeout=10)
                self.assertEqual(run.returncode, status, run.stderr)
            self.assertEqual(source.read_bytes(), self.svg.encode("utf-8"))
            link = Path(directory) / "link.svg"
            link.symlink_to(source)
            with self.assertRaises(ValueError):
                validate_file(link, "octocat")


if __name__ == "__main__":
    unittest.main()
