#!/usr/bin/env python3
"""Recolor GTK's built-in stylesheets into the Neotokyo palette.

WHY THIS EXISTS
---------------
The obvious approach — @import the built-in stylesheet, then redefine
Adwaita's @define-color names — does not work. GTK ships the *contained*
(fully-resolved) stylesheets: `gtk-contained-dark.css` has 0 references to
@theme_base_color and 22 literal `#2d2d2d`. Its rules carry baked hex
literals, so redefining the names afterwards re-tints nothing; it only
affects rules you write yourself. That leaves large unstyled areas — Thunar's
file view stayed Adwaita grey, which is how this was caught.

So instead we extract the built-in stylesheet and rewrite every colour
literal in it. That keeps GTK's complete widget coverage while actually
applying the palette.

The remap is hue-aware: near-neutral colours are mapped through a luminance
ramp onto the warm surface scale, and chromatic ones are re-hued to the
matching semantic family (Adwaita's blue accent -> amber, etc.) while keeping
their original lightness so the light/dark structure of the original survives.
"""

import colorsys
import pathlib
import re
import subprocess
import sys

from _palette import UI, rgb

HERE = pathlib.Path(__file__).parent

GTK3_LIB = "/usr/lib/x86_64-linux-gnu/libgtk-3.so.0"
GTK4_LIB = "/usr/lib/x86_64-linux-gnu/libgtk-4.so.1"
GTK3_RES = "/org/gtk/libgtk/theme/Adwaita/gtk-contained-dark.css"
GTK4_RES = "/org/gtk/libgtk/theme/Default/Default-dark.css"

# Adwaita luminance -> Neotokyo colour. Monotonic, so the original's
# light/dark relationships are preserved rather than flattened.
NEUTRAL_RAMP = [
    (0,   "#0a0908"),
    (27,  "#100e0c"),
    (45,  UI["surface_0"]),   # Adwaita base (#2d2d2d) -> view background
    (53,  UI["surface_1"]),   # Adwaita bg   (#353535) -> window background
    (70,  UI["surface_2"]),   # raised / buttons
    (91,  UI["border"]),      # borders, insensitive
    (120, "#7a6d5e"),
    (145, UI["text_dim"]),    # dim text
    (190, "#cdc3b8"),
    (238, UI["text"]),        # primary text
    (255, "#fffaf3"),
]

# hue ranges in degrees -> target family
FAMILIES = [
    ((185, 275), UI["accent"]),      # Adwaita's blue accent -> burnt amber
    ((60, 185),  "#8a9a5b"),         # green / success
    ((20, 60),   "#ff9f1c"),         # orange-yellow / warning
    ((275, 340), "#c25e7a"),         # purple-magenta
]
RED_FAMILY = UI["destructive"]       # wraps 340..360 and 0..20

SAT_NEUTRAL = 0.10                   # below this, treat as grey

# Adwaita's *semantic* colours, pinned to exact Neotokyo equivalents.
# The generic algorithm below preserves lightness, which for Adwaita's fairly
# dark accent blue (#15539e) produced a muddy #8f5924 rather than the real
# accent — visible on notebook tab underlines and slider fills. Pinning the
# handful of colours that carry meaning fixes that at the source, so the
# accent is correct everywhere instead of only where an override rule wins.
EXACT = {
    "#15539e": UI["accent"],          # selected background / primary accent
    "#1b6acb": UI["accent_hover"],    # lighter accent, hover
    "#0f3b71": "#8a5a28",             # darker accent, pressed/backdrop
    "#030c17": UI["surface_0"],       # very dark accent tint
    "#3584e4": UI["accent"],          # GTK4 accent
    "#78aeed": UI["accent_hover"],    # GTK4 lighter accent
    "#1b6acb ": UI["accent_hover"],
    "#ffffff": "#fffaf3",
    "#000000": "#000000",
    "#cc0000": UI["destructive"],     # error
    "#e01b24": UI["destructive"],
    "#4e9a06": "#8a9a5b",             # success
    "#33d17a": "#a8b573",
    "#f57900": "#ff9f1c",             # warning
    "#f6d32d": "#ffbe5c",
}
EXACT = {k.strip(): v for k, v in EXACT.items()}


def luminance255(r, g, b):
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def lerp(a, b, t):
    return a + (b - a) * t


def map_neutral(lum):
    pts = NEUTRAL_RAMP
    if lum <= pts[0][0]:
        return rgb(pts[0][1])
    if lum >= pts[-1][0]:
        return rgb(pts[-1][1])
    for (l0, c0), (l1, c1) in zip(pts, pts[1:]):
        if l0 <= lum <= l1:
            t = 0 if l1 == l0 else (lum - l0) / (l1 - l0)
            a, b = rgb(c0), rgb(c1)
            return tuple(int(round(lerp(a[i], b[i], t))) for i in range(3))
    return rgb(pts[-1][1])


def family_for_hue(hue_deg):
    for (lo, hi), col in FAMILIES:
        if lo <= hue_deg < hi:
            return col
    return RED_FAMILY


def remap(r, g, b):
    pinned = EXACT.get("#%02x%02x%02x" % (r, g, b))
    if pinned:
        return rgb(pinned)

    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    if s < SAT_NEUTRAL:
        return map_neutral(luminance255(r, g, b))

    target = family_for_hue(h * 360.0)
    th, tl, ts = colorsys.rgb_to_hls(*(c / 255 for c in rgb(target)))
    # Keep the original lightness so the source's structure survives;
    # take hue from the target family and damp saturation slightly so the
    # result reads as part of a warm palette rather than as a hue swap.
    nr, ng, nb = colorsys.hls_to_rgb(th, l, min(s * 0.85, ts))
    return (int(round(nr * 255)), int(round(ng * 255)), int(round(nb * 255)))


HEX_RE = re.compile(r"#([0-9a-fA-F]{6})\b")
HEX3_RE = re.compile(r"#([0-9a-fA-F]{3})\b")
RGB_RE = re.compile(r"\brgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*([,)])")


def convert(css):
    stats = {"hex": 0, "hex3": 0, "rgb": 0}

    def sub_hex(m):
        stats["hex"] += 1
        h = m.group(1)
        r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
        return "#%02x%02x%02x" % remap(r, g, b)

    def sub_hex3(m):
        stats["hex3"] += 1
        h = m.group(1)
        r, g, b = (int(c * 2, 16) for c in h)
        return "#%02x%02x%02x" % remap(r, g, b)

    def sub_rgb(m):
        stats["rgb"] += 1
        r, g, b = (int(m.group(i)) for i in (1, 2, 3))
        nr, ng, nb = remap(r, g, b)
        prefix = "rgba(" if m.group(4) == "," else "rgb("
        return f"{prefix}{nr},{ng},{nb}{m.group(4)}"

    css = HEX_RE.sub(sub_hex, css)
    css = HEX3_RE.sub(sub_hex3, css)
    css = RGB_RE.sub(sub_rgb, css)
    return css, stats


def extract(lib, res):
    r = subprocess.run(["gresource", "extract", lib, res],
                       capture_output=True, text=True)
    if r.returncode != 0 or not r.stdout.strip():
        print(f"FAIL — could not extract {res} from {lib}", file=sys.stderr)
        print(r.stderr, file=sys.stderr)
        sys.exit(1)
    return r.stdout


def main():
    for label, lib, res, out in [
        ("gtk3", GTK3_LIB, GTK3_RES, "base3.css"),
        ("gtk4", GTK4_LIB, GTK4_RES, "base4.css"),
    ]:
        css = extract(lib, res)
        converted, stats = convert(css)
        header = (
            f"/* Neotokyo base — GTK's built-in stylesheet ({res})\n"
            f" * with every colour literal remapped into the palette.\n"
            f" * Generated by gen_base.py; do not edit by hand. */\n"
        )
        (HERE / out).write_text(header + converted)
        total = sum(stats.values())
        print(f"{label}: {out} — remapped {total} colours "
              f"({stats['hex']} hex, {stats['hex3']} short, {stats['rgb']} rgb)")


if __name__ == "__main__":
    main()
