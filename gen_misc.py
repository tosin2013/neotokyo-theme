#!/usr/bin/env python3
"""Generate the terminal colorscheme, terminalrc and theme index files."""

import pathlib

from _palette import ANSI, UI, THEME_NAME, FONT_MONO, FONT_TITLE

HERE = pathlib.Path(__file__).parent
OUT = HERE / "misc"

PALETTE = ";".join(ANSI)

# Selectable from xfce4-terminal's own preferences UI.
COLORSCHEME = f"""[Scheme]
Name={THEME_NAME}
ColorForeground={UI['text']}
ColorBackground={UI['surface_0']}
ColorCursor={UI['accent']}
ColorCursorForeground={UI['on_accent']}
ColorSelection={UI['on_accent']}
ColorSelectionBackground={UI['accent']}
ColorBold={UI['text']}
ColorPalette={PALETTE}
"""

TERMINALRC = f"""[Configuration]
FontName={FONT_MONO}
FontUseSystem=FALSE

ColorForeground={UI['text']}
ColorBackground={UI['surface_0']}
ColorCursor={UI['accent']}
ColorCursorForeground={UI['on_accent']}
ColorCursorUseDefault=FALSE
ColorSelection={UI['on_accent']}
ColorSelectionBackground={UI['accent']}
ColorSelectionUseDefault=FALSE
ColorBold={UI['text']}
ColorBoldUseDefault=FALSE
ColorPalette={PALETTE}

MiscCursorShape=TERMINAL_CURSOR_SHAPE_BLOCK
MiscCursorBlinks=FALSE
MiscMenubarDefault=FALSE
MiscToolbarDefault=FALSE
MiscAlwaysShowTabs=FALSE
MiscBordersDefault=TRUE
MiscShowUnsafePasteDialog=TRUE
MiscScrollAlternateScreen=TRUE
ScrollingUnlimited=TRUE
"""

INDEX_THEME = f"""[Desktop Entry]
Type=X-GNOME-Metatheme
Name={THEME_NAME}
Comment=Minimal warm-dark theme with a single burnt-amber accent
Encoding=UTF-8

[X-GNOME-Metatheme]
GtkTheme={THEME_NAME}
MetacityTheme={THEME_NAME}
IconTheme=elementary-xfce
CursorTheme=default
ButtonLayout=menu:minimize,maximize,close
"""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{THEME_NAME}.theme").write_text(COLORSCHEME)
    (OUT / "terminalrc").write_text(TERMINALRC)
    (OUT / "index.theme").write_text(INDEX_THEME)
    print(f"wrote colorscheme, terminalrc, index.theme in {OUT}")
    print(f"  palette: {len(ANSI)} ANSI colors")
    print(f"  titlebar font: {FONT_TITLE}")


if __name__ == "__main__":
    main()
