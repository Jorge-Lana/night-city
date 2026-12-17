"""Original wedge-shaped supercars, drawn in the local frame of each lane."""


def supercar(reverse: bool) -> str:
    # The oncoming lane is rotated by 180 degrees. Flip the cross-axis so
    # the wheels stay on the lower edge and the roof stays visible.
    body, shade, light = (
        ("#ffac19", "#c55406", "#ffdf53") if reverse
        else ("#a4f331", "#509813", "#dbff82")
    )
    wheels = []
    for x in (-48, 47):
        wheels.append(f'''<g transform="translate({x} 14)">
<circle r="13" fill="#070b1c" stroke="#18203b" stroke-width="2"/>
<circle r="9" fill="#111c33" stroke="#9dacbf" stroke-width="1.7"/>
<path d="M0-8V8M-7-4L7 4M-7 4L7-4" stroke="#95a6bb" stroke-width="2"/>
<circle r="3" fill="{body}"/></g>''')
    return f'''<g class="supercar" transform="scale(.27 {-.27 if reverse else .27})">
<ellipse cx="0" cy="18" rx="79" ry="8" fill="#020715" opacity=".78"/>
<path d="M-80-9L-62-17L-35-21L-20-29L8-29L41-14L64-9L79 2L80 12L66 17L-68 17L-80 8Z" fill="{body}"/>
<path d="M-77-8L-47-16L-31-16L-18-26L6-26L36-12L59-8L71-2L29-5L-26-2Z" fill="{light}"/>
<path d="M-62-14L-32-19L-23-13L-51-7Z" fill="#171c29"/>
<path d="M-54-12L-32-16M-49-9L-28-13" stroke="{body}" stroke-width="1.7"/>
<path d="M-33-10L-18-26L6-26L34-10L25-6L-26-6Z" fill="#061329"/>
<path d="M-28-10L-14-21L3-21L19-10Z" fill="#294768"/>
<path d="M4-24L22-8L31-10Z" fill="#6d9cbb"/>
<path d="M-22-23L-16-29H8L13-26L-14-25L-30-10Z" fill="{body}"/>
<path d="M-78 0L-39 1L-17 12L23 5L32-1L24 14H-30L-67 12Z" fill="{shade}"/>
<path d="M-32-3L-9-2L-21 11L-28 8Z" fill="#12162a"/>
<path d="M-27 14H21L30 10L28 18H-33Z" fill="#111727"/>
<path d="M-77-8V-19H-69L-64-8M-80-19L-83-24H-57L-56-20Z" fill="#10172b"/>
<path d="M-80-5L-61-4L-67 1H-80Z" fill="#ff4052"/>
<path d="M-80-5H-67" stroke="#ffb6a5" stroke-width="2"/>
<path d="M54-5L70-2L79 5L65 4Z" fill="#172139"/>
<path d="M60-3L67 1L75 2M67 1L68-2" stroke="#eaffff" fill="none" stroke-width="2.7" stroke-linecap="round"/>
<path d="M62 10L80 8L76 14L83 16H58Z" fill="#0d1225"/>
{''.join(wheels)}
</g>'''
