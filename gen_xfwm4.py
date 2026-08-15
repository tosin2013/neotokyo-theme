#!/usr/bin/env python3
"""Generate the Neotokyo xfwm4 window decorations with PIL.

Everything is drawn at SS x scale and downsampled with LANCZOS, because PIL's
drawing primitives are not antialiased — supersampling is what makes the
glyphs and the rounded corners come out clean rather than jagged.

Rounded titlebar corners are produced by alpha-masking the arc into the
top-left / top-right corner images. xfwm4 has no native rounded-corner support,
but this works because the session runs X11 with compositing enabled.
"""

import pathlib
import sys

from PIL import Image, ImageDraw

from _palette import UI, rgb

SS = 4                  # supersample factor
TITLE_H = 32            # titlebar height
BTN_W = 24              # button cell width
CORNER_W = 8            # width of the top-left/top-right corner images
RADIUS = 8              # top corner radius
TILE_W = 2              # width of the horizontally-tiled title segments
BORDER = 1              # side / bottom frame thickness

OUT = pathlib.Path(__file__).parent / "xfwm4"

# Per-state colors: (titlebar background, glyph color)
STATES = {
    "active":   (UI["surface_1"], UI["text_dim"]),
    "inactive": (UI["surface_0"], UI["text_faint"]),
    "prelight": (UI["surface_1"], UI["text"]),
    "pressed":  (UI["surface_1"], UI["accent"]),
}


def canvas(w, h):
    """Transparent RGBA canvas at supersampled size."""
    img = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def finish(img, w, h, name):
    img = img.resize((w, h), Image.LANCZOS)
    img.save(OUT / f"{name}.png")
    return name


def fill(hex_color, alpha=255):
    return rgb(hex_color) + (alpha,)


# --------------------------------------------------------------------------
# Frame pieces
# --------------------------------------------------------------------------
def gen_frame():
    made = []
    for state in ("active", "inactive"):
        bg = STATES[state][0]
        edge = UI["border"] if state == "active" else UI["surface_1"]

        # Tiled title segments (title-1..5): flat, no gradient.
        for i in range(1, 6):
            img, d = canvas(TILE_W, TITLE_H)
            d.rectangle([0, 0, TILE_W * SS, TITLE_H * SS], fill=fill(bg))
            made.append(finish(img, TILE_W, TITLE_H, f"title-{i}-{state}"))

        # Button base plate.
        base_name = "base" if state == "active" else "base-inactive"
        img, d = canvas(BTN_W, TITLE_H)
        d.rectangle([0, 0, BTN_W * SS, TITLE_H * SS], fill=fill(bg))
        made.append(finish(img, BTN_W, TITLE_H, base_name))

        # Top corners — the rounded arc, alpha-masked.
        for side in ("left", "right"):
            img, d = canvas(CORNER_W, TITLE_H)
            r = RADIUS * SS
            w, h = CORNER_W * SS, TITLE_H * SS
            # Extend the rect past the inner edge so only the outer corner
            # gets rounded; the inner edge must stay flush with title-1/5.
            if side == "left":
                box = [0, 0, w + r, h + r]
                corners = (True, False, False, False)
            else:
                box = [-r, 0, w - 1, h + r]
                corners = (False, True, False, False)
            d.rounded_rectangle(box, radius=r, fill=fill(bg), corners=corners)
            made.append(finish(img, CORNER_W, TITLE_H, f"top-{side}-{state}"))

        # Side borders: 1px hairline. The compositor shadow does the real
        # visual separation, so anything thicker just reads as dated.
        for side in ("left", "right"):
            img, d = canvas(BORDER, TITLE_H)
            d.rectangle([0, 0, BORDER * SS, TITLE_H * SS], fill=fill(edge))
            made.append(finish(img, BORDER, TITLE_H, f"{side}-{state}"))

        # Bottom edge + bottom corners (square — rounding the bottom reads
        # detached rather than modern).
        img, d = canvas(TILE_W, BORDER)
        d.rectangle([0, 0, TILE_W * SS, BORDER * SS], fill=fill(edge))
        made.append(finish(img, TILE_W, BORDER, f"bottom-{state}"))

        for side in ("left", "right"):
            img, d = canvas(CORNER_W, BORDER)
            d.rectangle([0, 0, CORNER_W * SS, BORDER * SS], fill=fill(edge))
            made.append(finish(img, CORNER_W, BORDER, f"bottom-{side}-{state}"))
    return made


# --------------------------------------------------------------------------
# Button glyphs — drawn centred in a BTN_W x TITLE_H cell
# --------------------------------------------------------------------------
def draw_glyph(d, kind, color, w, h):
    """Draw one glyph, supersampled coordinates."""
    cx, cy = w / 2, h / 2
    s = 5 * SS               # half-extent of the glyph box (10px glyph)
    lw = max(1, int(1.5 * SS))
    c = fill(color)

    if kind == "close":
        d.line([cx - s, cy - s, cx + s, cy + s], fill=c, width=lw)
        d.line([cx - s, cy + s, cx + s, cy - s], fill=c, width=lw)

    elif kind == "hide":                      # minimize: baseline rule
        d.line([cx - s, cy + s * 0.6, cx + s, cy + s * 0.6], fill=c, width=lw)

    elif kind == "maximize":                  # empty square
        d.rectangle([cx - s, cy - s, cx + s, cy + s], outline=c, width=lw)

    elif kind == "maximize-toggled":          # restore: two offset squares
        o = s * 0.35
        d.rectangle([cx - s, cy - s + o, cx + s - o, cy + s],
                    outline=c, width=lw)
        d.line([cx - s + o, cy - s + o * 0.2, cx + s, cy - s + o * 0.2],
               fill=c, width=lw)
        d.line([cx + s, cy - s + o * 0.2, cx + s, cy + s - o], fill=c, width=lw)

    elif kind == "shade":                     # chevron up
        d.line([cx - s, cy + s * 0.4, cx, cy - s * 0.5], fill=c, width=lw)
        d.line([cx, cy - s * 0.5, cx + s, cy + s * 0.4], fill=c, width=lw)

    elif kind == "shade-toggled":             # chevron down
        d.line([cx - s, cy - s * 0.4, cx, cy + s * 0.5], fill=c, width=lw)
        d.line([cx, cy + s * 0.5, cx + s, cy - s * 0.4], fill=c, width=lw)

    elif kind == "stick":                     # hollow dot
        r = s * 0.55
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=c, width=lw)

    elif kind == "stick-toggled":             # filled dot
        r = s * 0.55
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)

    elif kind == "menu":                      # three rules
        for k in (-1, 0, 1):
            y = cy + k * s * 0.62
            d.line([cx - s, y, cx + s, y], fill=c, width=lw)


def gen_buttons():
    made = []
    kinds = ["close", "hide", "maximize", "maximize-toggled", "shade",
             "shade-toggled", "stick", "stick-toggled", "menu"]

    for kind in kinds:
        for state, (bg, glyph) in STATES.items():
            # Close is the one place color signals a destructive action.
            if kind == "close" and state in ("prelight", "pressed"):
                glyph = UI["destructive"]

            img, d = canvas(BTN_W, TITLE_H)
            w, h = BTN_W * SS, TITLE_H * SS
            d.rectangle([0, 0, w, h], fill=fill(bg))

            # Hover/press get a soft rounded plate behind the glyph.
            if state in ("prelight", "pressed"):
                plate = UI["surface_3"] if state == "prelight" else UI["surface_2"]
                pad = 3 * SS
                d.rounded_rectangle(
                    [pad, pad, w - pad, h - pad],
                    radius=int(1.5 * SS), fill=fill(plate),
                )

            draw_glyph(d, kind, glyph, w, h)
            made.append(finish(img, BTN_W, TITLE_H, f"{kind}-{state}"))
    return made


# --------------------------------------------------------------------------
THEMERC = f"""# {UI and 'Neotokyo'} xfwm4 theme — generated by gen_xfwm4.py
# Edit _palette.py and regenerate; do not edit by hand.

active_text_color={UI['text']}
inactive_text_color={UI['text_dim']}

# Text shadows on titlebars read as dated; off in both states.
title_shadow_active=false
title_shadow_inactive=false

title_horizontal_offset=8
title_vertical_offset_active=0
title_vertical_offset_inactive=0
full_width_title=true

button_offset=6
button_spacing=4
button_layout=O|HMC

# Frame: no top border (the titlebar image is the top edge), hairline sides.
frame_border_top=0
frame_border_bottom={BORDER}
frame_border_left={BORDER}
frame_border_right={BORDER}

shadow_delta_height=0
shadow_delta_width=0
shadow_delta_x=0
shadow_delta_y=0
shadow_opacity=60
"""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    made = gen_frame() + gen_buttons()
    (OUT / "themerc").write_text(THEMERC)

    # Completeness gate: a single missing asset silently reverts the whole
    # decoration to xfwm4's Default theme, so assert the full matrix exists.
    required = set()
    for state in ("active", "inactive"):
        for i in range(1, 6):
            required.add(f"title-{i}-{state}")
        for piece in ("top-left", "top-right", "left", "right",
                      "bottom", "bottom-left", "bottom-right"):
            required.add(f"{piece}-{state}")
    required.add("base")
    required.add("base-inactive")
    for kind in ("close", "hide", "maximize", "shade", "stick", "menu",
                 "shade-toggled", "stick-toggled", "maximize-toggled"):
        for state in STATES:
            required.add(f"{kind}-{state}")

    on_disk = {p.stem for p in OUT.glob("*.png")}
    missing = sorted(required - on_disk)

    print(f"generated {len(made)} PNGs + themerc in {OUT}")
    if missing:
        print(f"FAIL — {len(missing)} required asset(s) missing:", file=sys.stderr)
        for m in missing:
            print(f"  {m}.png", file=sys.stderr)
        sys.exit(1)
    print(f"asset completeness gate: PASSED ({len(required)} required present)")


if __name__ == "__main__":
    main()
