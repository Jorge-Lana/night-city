"""Apply a color palette to the renderer's own SVG paint attributes."""

import re

# One pass avoids cascading replacements when two themes share a color.
# Neutral inks and the gold locator are shared across all three palettes.
THEMES = ("midnight", "aurora", "sunset")
#                   Midnight     Aurora       Sunset
COLORS = (
    ("#080d23", "#031421", "#160d28"),  # sky
    ("#222855", "#093a4d", "#56275c"),
    ("#8c699f", "#4fd5ae", "#fb896d"),
    ("#0b142d", "#051f2a", "#281332"),
    ("#080f25", "#051523", "#130f28"),
    ("#36376d", "#115463", "#793459"),  # water
    ("#141e42", "#093042", "#391c43"),
    ("#373765", "#186174", "#663560"),  # skyline
    ("#1b2048", "#0b3046", "#331c40"),
    ("#535baf", "#2f858e", "#a24b82"),  # glass
    ("#253660", "#163e59", "#462853"),
    ("#293b75", "#115466", "#563269"),
    ("#101d39", "#092539", "#23162e"),
    ("#65f7dc", "#a1ffd1", "#ff977d"),  # activity, high to low
    ("#70caff", "#44dfed", "#ff7db6"),
    ("#ab9bff", "#8da7ff", "#ba99ff"),
    ("#675ddd", "#21c7ac", "#ef63ab"),  # island rim
    ("#65bedb", "#91eed4", "#ffa686"),
    ("#4db9a1", "#6bcc9c", "#67b3a6"),
    ("#f6f0ff", "#dcfff4", "#fff0cb"),
)
_PAINT = re.compile(r'((?:fill|stroke|stop-color)=")(#[0-9a-f]{6})(?=")')


def apply_theme(svg: str, name: str) -> str:
    if name not in THEMES:
        raise ValueError("Unknown Night City theme")
    if name == THEMES[0]:
        return svg
    index = THEMES.index(name)
    palette = {row[0]: row[index] for row in COLORS}
    return _PAINT.sub(lambda m: m[1] + palette.get(m[2], m[2]), svg)
