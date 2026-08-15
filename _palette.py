"""Single source of truth for the Neotokyo theme.

Every consumer (GTK CSS, xfwm4 themerc, terminal scheme, wallpaper) reads its
colors from here so nothing can drift out of sync.
"""

THEME_NAME = "Neotokyo"

# --- UI chrome: quiet. Near-black layered surfaces, one muted accent. ---
UI = {
    "surface_0":    "#14110f",  # window / base background
    "surface_1":    "#1c1815",  # headerbars, sidebars, panels
    "surface_2":    "#262019",  # raised: buttons, entries, cards
    "surface_3":    "#322a21",  # hover
    "border":       "#3a3128",  # separators, frame edges
    "text":         "#ece5dc",  # primary text
    "text_dim":     "#a89a8c",  # secondary / insensitive
    "text_faint":   "#6f6355",  # inactive titlebar glyphs (3.2:1 — de-emphasised
                                # but still legible; anything darker vanishes)
    "accent":       "#d08a45",  # selection, focus, active indicator
    "accent_hover": "#e09a55",
    "on_accent":    "#14110f",  # text on accent fill
    "destructive":  "#e5484d",  # close-button prelight only
}

# --- Wallpaper: loud. Full-neon Akira palette. ---
WALLPAPER = {
    "signal_red": "#ff3b30",
    "amber":      "#ff9f1c",
    "rust":       "#c1440e",
    "dark_umber": "#2b1a12",
}

# --- Terminal: 16 ANSI colors, warm-biased. ---
# green/blue/magenta/cyan have no source in the Akira palette, so they are
# desaturated and warm-shifted to sit alongside it rather than fight it.
ANSI = [
    "#14110f", "#e5484d", "#8a9a5b", "#ff9f1c",  # black red green yellow
    "#5b8fa8", "#c25e7a", "#4a9c8c", "#ece5dc",  # blue magenta cyan white
    "#3a3128", "#ff6b6b", "#a8b573", "#ffbe5c",  # bright variants
    "#7fb3c9", "#e08aa0", "#6fbfae", "#fffaf3",
]

# --- Fonts (all verified present on this machine) ---
FONT_UI = "Ubuntu Sans 10"
FONT_MONO = "Ubuntu Sans Mono 11"
FONT_TITLE = "Ubuntu Sans Medium 10"

# --- Geometry ---
RADIUS = 8          # buttons, entries, popovers, titlebar corners
RADIUS_PANEL = 12   # floating dock
TITLEBAR_H = 32
BUTTON_SIZE = 20    # clickable button box
GLYPH_SIZE = 14     # drawn glyph inside it


def rgb(hex_str):
    """'#rrggbb' -> (r, g, b) ints 0-255."""
    h = hex_str.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb01(hex_str):
    """'#rrggbb' -> (r, g, b) floats 0-1, for cairo."""
    return tuple(c / 255.0 for c in rgb(hex_str))


def _channel(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def luminance(hex_str):
    r, g, b = (_channel(c) for c in rgb(hex_str))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(fg, bg):
    """WCAG contrast ratio between two hex colors."""
    a, b = luminance(fg), luminance(bg)
    lo, hi = sorted((a, b))
    return (hi + 0.05) / (lo + 0.05)
