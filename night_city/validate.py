"""Validate a Night City V3 artifact independently of the generator.

This is a narrow contract for the renderer, not a general SVG sanitizer.
Keep this file standalone so the publishing job needs only the standard library.
"""

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


NS = "{http://www.w3.org/2000/svg}"
MAX_BYTES = 1024 * 1024
REDUCED_MOTION = "@media (prefers-reduced-motion: reduce)"
TAGS = {NS + tag for tag in (
    "svg", "title", "desc", "defs", "linearGradient", "stop", "filter",
    "feGaussianBlur", "feMerge", "feMergeNode", "rect", "circle", "ellipse",
    "g", "animateMotion", "polygon", "line", "path", "text", "style",
)}
ATTRIBUTES = {
    "aria-label", "class", "cx", "cy", "d", "data-intensity", "data-theme",
    "data-week", "dur", "fill", "filter", "font-family", "font-size", "font-weight",
    "height", "id", "in", "letter-spacing", "offset", "opacity", "path", "points",
    "r", "repeatCount", "result", "role", "rotate", "rx", "ry", "stdDeviation",
    "stop-color", "stroke", "stroke-dasharray", "stroke-linecap", "stroke-linejoin",
    "stroke-width", "style", "text-anchor", "transform", "viewBox", "width",
    "x", "x1", "x2", "y", "y1", "y2",
}


def _check_style(style: ET.Element) -> None:
    # The XML parser has already decoded numeric references. The stylesheet
    # needs no CSS escapes, comments, resource references or other at-rules.
    css = style.text or ""
    if len(style) or REDUCED_MOTION not in css or "@keyframes " not in css:
        raise ValueError("Missing animation or reduced-motion rules")
    css = re.sub(r"@keyframes\b", "", css.replace(REDUCED_MOTION, ""))
    if not re.fullmatch(r"[a-zA-Z0-9\s_.,:;{}%#()-]+", css):
        raise ValueError("Unsupported CSS syntax")
    for function in re.findall(r"(?<![\w-])([\w-]+)\s*\(", css):
        if function not in {"translate", "translateX", "translateY", "rotate", "scale"}:
            raise ValueError("Unsupported CSS function")


def _check_attributes(element: ET.Element, ids: dict[str, str]) -> None:
    for name, value in element.attrib.items():
        # Namespaced attributes (including xml:base), links and event handlers
        # are intentionally absent. Only paint and filter can refer to an ID.
        if name not in ATTRIBUTES:
            raise ValueError("Unexpected SVG attribute")
        if name == "style":
            if not re.fullmatch(r"animation-delay:-?[0-9]{1,2}s", value):
                raise ValueError("Unexpected inline style")
        elif name == "transform":
            if not re.fullmatch(r"(?:(?:translate|rotate|scale)\([-0-9., ]+\) *)+", value):
                raise ValueError("Unexpected transform")
        elif name == "aria-label":
            if not re.fullmatch(r"[a-zA-Z0-9 .,:-]+", value):
                raise ValueError("Unexpected accessible label")
        elif name in {"fill", "stroke", "filter"}:
            if name != "filter" and re.fullmatch(r"none|#[0-9a-fA-F]{6}", value):
                continue
            target = re.fullmatch(r"url\(#([a-zA-Z_][\w.-]*)\)", value)
            tag = "filter" if name == "filter" else "linearGradient"
            if not target or ids.get(target[1]) != NS + tag:
                raise ValueError("Expected an internal SVG resource")
        elif not re.fullmatch(r"[a-zA-Z0-9 .,%#_-]+", value):
            raise ValueError("Unsupported SVG attribute syntax")


def _check_calendar(root: ET.Element) -> None:
    # Lots are drawn in depth order, while timeline bars run left to right.
    lots = [node for node in root.iter() if node.get("class") == "lot"]
    if len(lots) != 52 or {node.get("data-week") for node in lots} != {str(i) for i in range(52)}:
        raise ValueError("Expected one lot for each of 52 weeks")
    for lot in lots:
        value = lot.get("data-intensity", "")
        if lot.tag != NS + "g" or not re.fullmatch(r"0|[1-9][0-9]{1,2}", value):
            raise ValueError("Invalid weekly lot")
        if value != "0" and not 11 <= int(value) <= 140:
            raise ValueError("Weekly intensity out of range")
    timeline = root.find(f".//{NS}g[@id='timeline']")
    bars = [node for node in root.iter() if node.get("class") == "week"]
    if timeline is None or len(bars) != 52 or bars != timeline.findall(f"{NS}rect[@class='week']"):
        raise ValueError("Expected 52 weekly timeline bars")
    last_x = -1
    for bar in bars:
        x = bar.get("x", "")
        if not re.fullmatch(r"[0-9]{1,4}", x) or not last_x < int(x) < 1200:
            raise ValueError("Expected timeline bars in chronological order")
        last_x = int(x)


def validate(svg: str, username: str) -> None:
    """Raise ValueError if the SVG is unsafe or violates the V3 contract."""
    if not isinstance(svg, str) or not 0 < len(svg.encode("utf-8")) <= MAX_BYTES:
        raise ValueError("Unexpected SVG size or encoding")
    if "<!" in svg or "<?" in svg or "\x00" in svg:
        raise ValueError("XML declarations, entities and instructions are unsupported")
    try:
        root = ET.fromstring(svg)
    except ET.ParseError as error:
        raise ValueError("Malformed SVG") from error
    if (root.tag != NS + "svg" or root.get("id") != "night-city-v3"
            or root.get("data-theme") not in {"midnight", "aurora", "sunset"}
            or root.get("viewBox") != "0 0 1200 720" or root.get("width") != "1200"
            or root.get("height") != "720" or root.get("role") != "img"):
        raise ValueError("Unexpected Night City version, theme or dimensions")
    if (not isinstance(username, str) or not 1 <= len(username) <= 39
            or not re.fullmatch(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*", username)
            or root.findtext(NS + "title") != f"Night City — {username}"
            or not root.get("aria-label", "").startswith(f"Night City for {username}. ")
            or not any(node.text == f"@{username}" for node in root.iter(NS + "text"))):
        raise ValueError("Unexpected city identity")

    ids = {}
    for node in root.iter():
        if node.tag not in TAGS or (node.tag == NS + "svg" and node is not root):
            raise ValueError("Unexpected SVG element")
        name = node.get("id")
        if name is not None:
            if name in ids or not re.fullmatch(r"[a-zA-Z_][\w.-]*", name):
                raise ValueError("Duplicate or malformed SVG ID")
            ids[name] = node.tag
    for node in root.iter():
        _check_attributes(node, ids)
    styles = list(root.iter(NS + "style"))
    if len(styles) != 1 or styles[0] not in root:
        raise ValueError("Expected a single embedded stylesheet")
    _check_style(styles[0])
    motions = list(root.iter(NS + "animateMotion"))
    if len(motions) != 3 or any(not m.get("path") or not m.get("dur")
                                or m.get("repeatCount") != "indefinite" for m in motions):
        raise ValueError("Expected three looping vehicles")
    _check_calendar(root)


def validate_file(source: Path, username: str) -> None:
    if source.is_symlink() or not source.is_file() or source.stat().st_size > MAX_BYTES:
        raise ValueError("Expected a regular SVG file up to 1 MiB")
    validate(source.read_bytes().decode("utf-8"), username)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: validate.py INPUT.svg USERNAME")
    try:
        validate_file(Path(sys.argv[1]), sys.argv[2])
    except (OSError, ValueError) as error:
        raise SystemExit(f"Night City validation failed: {error}") from error
