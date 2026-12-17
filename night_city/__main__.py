"""Generate a validated SVG locally or with GitHub Actions."""

import argparse
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from .github import fetch_activity, validate_username
from .render import render_svg
from .themes import THEMES
from .validate import validate


def generate(username: str, theme: str, output: Path, *, demo: bool = False) -> None:
    validate_username(username)
    if theme not in THEMES:
        raise ValueError("Unknown Night City theme")
    if demo:
        # A deterministic offline scene. No token, network access or real data.
        heights = [0 if i % 7 in (1, 4) else 28 + (i * 37) % 113 for i in range(52)]
        total = 520
    else:
        heights, total = fetch_activity(username, os.environ.get("GH_TOKEN", ""))
    svg = render_svg(heights, total, username, theme)
    validate(svg, username)
    output.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=output.parent, delete=False) as handle:
        temp = Path(handle.name)
        try:
            handle.write(svg.encode("utf-8"))
            handle.close()
            temp.replace(output)
        finally:
            temp.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--username", required=True)
    parser.add_argument("--theme", choices=THEMES, default="midnight")
    parser.add_argument("--output", type=Path, default=Path("night-city.svg"))
    parser.add_argument("--demo", action="store_true", help="Render synthetic data offline")
    args = parser.parse_args()
    try:
        generate(args.username, args.theme, args.output, demo=args.demo)
    except (OSError, RuntimeError, ValueError) as error:
        raise SystemExit(f"Night City generation failed: {error}") from None


if __name__ == "__main__":
    main()
