#!/usr/bin/env python3
"""Procedural fallback wallpaper for Neotokyo — 1920x1080, no character.

This exists so the desktop looks finished immediately while the AI-generated
anime piece is being iterated on. Deliberately abstract.

Composition is tuned to this actual desktop: the top ~40% is kept dark and
low-contrast because that is where the top panel sits and where XFCE places
desktop icons. All the visual energy is in the lower half.
"""

import math
import pathlib
import random

import cairo

from _palette import WALLPAPER, UI, rgb01

W, H = 1920, 1080
HORIZON = int(H * 0.80)
OUT = pathlib.Path.home() / "Pictures" / "wallpapers" / "neotokyo-fallback.png"

random.seed(1988)  # deterministic — same wallpaper on every regeneration


def sky(ctx):
    """Vertical sunset gradient, dark at top so icons stay legible."""
    g = cairo.LinearGradient(0, 0, 0, HORIZON)
    g.add_color_stop_rgb(0.00, *rgb01(UI["surface_0"]))
    g.add_color_stop_rgb(0.34, *rgb01(WALLPAPER["dark_umber"]))
    g.add_color_stop_rgb(0.68, *rgb01(WALLPAPER["rust"]))
    g.add_color_stop_rgb(0.92, *rgb01(WALLPAPER["amber"]))
    g.add_color_stop_rgb(1.00, 1.0, 0.78, 0.42)
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, HORIZON)
    ctx.fill()

    # Ground below the horizon: deep, so the skyline reads as silhouette.
    gg = cairo.LinearGradient(0, HORIZON, 0, H)
    gg.add_color_stop_rgb(0.0, *rgb01(WALLPAPER["dark_umber"]))
    gg.add_color_stop_rgb(1.0, *rgb01(UI["surface_0"]))
    ctx.set_source(gg)
    ctx.rectangle(0, HORIZON, W, H - HORIZON)
    ctx.fill()


def stars(ctx):
    """A sparse scatter, fading out as the sky brightens."""
    for _ in range(220):
        x = random.uniform(0, W)
        y = random.uniform(0, HORIZON * 0.55)
        fade = 1.0 - (y / (HORIZON * 0.55))
        a = random.uniform(0.05, 0.5) * fade
        r = random.uniform(0.5, 1.4)
        ctx.set_source_rgba(1, 0.94, 0.86, a)
        ctx.arc(x, y, r, 0, 2 * math.pi)
        ctx.fill()


def sun(ctx):
    """Sun disc with the classic horizontal band cuts, right of centre."""
    cx, cy, rad = W * 0.63, HORIZON - 165, 200

    # Outer glow.
    glow = cairo.RadialGradient(cx, cy, rad * 0.55, cx, cy, rad * 2.6)
    glow.add_color_stop_rgba(0, *rgb01(WALLPAPER["amber"]), 0.42)
    glow.add_color_stop_rgba(1, *rgb01(WALLPAPER["amber"]), 0.0)
    ctx.set_source(glow)
    ctx.rectangle(0, 0, W, HORIZON)
    ctx.fill()

    # Disc, clipped to above the horizon so it appears to set.
    ctx.save()
    ctx.rectangle(0, 0, W, HORIZON)
    ctx.clip()

    disc = cairo.LinearGradient(0, cy - rad, 0, cy + rad)
    disc.add_color_stop_rgb(0.0, 1.0, 0.93, 0.62)
    disc.add_color_stop_rgb(0.5, *rgb01(WALLPAPER["amber"]))
    disc.add_color_stop_rgb(1.0, *rgb01(WALLPAPER["signal_red"]))
    ctx.set_source(disc)
    ctx.arc(cx, cy, rad, 0, 2 * math.pi)
    ctx.fill()

    # Band cuts: thicker and closer together toward the bottom.
    # `gap` must have a floor — decaying it geometrically without one makes
    # the total travel converge to a finite sum, so the loop can never reach
    # the bottom of the disc and spins forever.
    ctx.set_operator(cairo.OPERATOR_CLEAR)
    y = cy - rad * 0.55
    gap, thick = 30.0, 2.5
    for _ in range(64):                     # hard cap as a second backstop
        if y >= cy + rad:
            break
        ctx.rectangle(cx - rad - 4, y, rad * 2 + 8, thick)
        ctx.fill()
        y += gap
        gap = max(6.0, gap * 0.90)
        thick = min(14.0, thick * 1.13)
    ctx.set_operator(cairo.OPERATOR_OVER)
    ctx.restore()


def skyline(ctx):
    """Flat silhouette. Two depth layers so it doesn't read as a flat cutout."""
    for layer, (tint, alpha, base_h, jitter) in enumerate([
        # Far layer must stay dark — a light tint over the bright sky just
        # reads as beige boxes rather than as atmospheric haze.
        (UI["surface_1"], 0.88, 66, 70),            # far
        (UI["surface_0"], 1.0, 104, 120),           # near, solid
    ]):
        ctx.set_source_rgba(*rgb01(tint), alpha)
        x = -60
        y_base = HORIZON + (14 if layer == 0 else 40)
        while x < W + 60:
            # Wide width variance — a narrow range reads as a picket fence.
            bw = random.uniform(38, 205)
            bh = base_h + random.uniform(-jitter * 0.5, jitter)
            ctx.rectangle(x, y_base - bh, bw, bh + (H - y_base))
            ctx.fill()

            # Occasional rooftop mast.
            if random.random() < 0.22:
                ctx.rectangle(x + bw * 0.5 - 1.5, y_base - bh - 26, 3, 26)
                ctx.fill()
            x += bw + random.uniform(2, 11)

        # Lit windows on the near layer only.
        if layer == 1:
            for _ in range(700):
                wx = random.uniform(0, W)
                wy = random.uniform(y_base - base_h - 30, H)
                if random.random() < 0.30:
                    ctx.set_source_rgba(*rgb01(WALLPAPER["amber"]),
                                        random.uniform(0.15, 0.7))
                    ctx.rectangle(wx, wy, 2.5, 3.5)
                    ctx.fill()


def scanlines(ctx):
    """Subtle CRT texture — the 80s cue that costs almost no contrast."""
    ctx.set_source_rgba(0, 0, 0, 0.055)
    for y in range(0, H, 3):
        ctx.rectangle(0, y, W, 1)
    ctx.fill()


def vignette(ctx):
    g = cairo.RadialGradient(W / 2, H * 0.55, H * 0.32,
                             W / 2, H * 0.55, H * 1.02)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.0)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.42)
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()


def icon_safe_scrim(ctx):
    """Darken the upper-left so white desktop-icon labels stay readable.
       Feathered, so it reads as atmosphere rather than a rectangle."""
    g = cairo.LinearGradient(0, 0, W * 0.55, H * 0.42)
    g.add_color_stop_rgba(0.0, *rgb01(UI["surface_0"]), 0.55)
    g.add_color_stop_rgba(1.0, *rgb01(UI["surface_0"]), 0.0)
    ctx.set_source(g)
    # Fill the whole canvas, not a sub-rect: the gradient already reaches
    # alpha 0, whereas clipping it mid-fade leaves a visible horizontal seam.
    ctx.rectangle(0, 0, W, H)
    ctx.fill()


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)

    sky(ctx)
    stars(ctx)
    sun(ctx)
    skyline(ctx)
    icon_safe_scrim(ctx)
    vignette(ctx)
    scanlines(ctx)

    surf.write_to_png(str(OUT))
    print(f"wrote {OUT} ({W}x{H})")


if __name__ == "__main__":
    main()
