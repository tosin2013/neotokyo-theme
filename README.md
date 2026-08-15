# Neotokyo

A warm-dark XFCE desktop theme. Near-black layered surfaces, one muted burnt-amber
accent, and nothing else chromatic — designed so a loud wallpaper can sit behind
quiet chrome without the desktop turning into noise.

![Neotokyo desktop](screenshots/desktop.png)

*Floating polybar, transparent left dock, workspace island, and vim with the
matching airline statusline — all driven by the same palette file. Captured
with [privacy mode](#privacy-mode) on.*

Everything is **generated from a single palette file** (`_palette.py`). The GTK
stylesheets, the window-manager decorations, the terminal colours, the bar, the
launcher and the dock all read from the same source, so nothing can drift out of
sync. Change one hex value, re-run the generators, and the whole desktop follows.

---

## Palette

| Token | Hex | Role |
|---|---|---|
| `surface-0` | `#14110f` | window / base background |
| `surface-1` | `#1c1815` | headerbars, sidebars, panels |
| `surface-2` | `#262019` | raised: buttons, entries, cards |
| `surface-3` | `#322a21` | hover |
| `border` | `#3a3128` | separators, frame edges |
| `text` | `#ece5dc` | primary text |
| `text-dim` | `#a89a8c` | secondary |
| **`accent`** | **`#d08a45`** | selection, focus, active indicator |

No pure black and no full-brightness white — both are fatiguing at this contrast.
All foreground/background pairs are checked against **WCAG AA (4.5:1)** by a gate
that runs before anything is installed.

## What it themes

| Component | How |
|---|---|
| **GTK3 / GTK4** | GTK's own built-in stylesheet, recoloured (see below) |
| **xfwm4** | Window decorations generated as PNGs with Pillow — rounded top corners via alpha masking |
| **Terminal** | 16-colour ANSI scheme, warm-biased |
| **Polybar** | Wide floating top bar + a small workspace island at the bottom |
| **Rofi** | Matching launcher theme |
| **Plank** | Transparent dock, amber running-indicators |
| **picom** | Blur, rounded corners, shadows |
| **vim / bash** | vim-airline statusline + powerline bash prompt |
| **Wallpaper** | Procedural generator (pycairo) + AI prompt guide |

### The GTK approach, and why it isn't the obvious one

The usual trick — `@import` GTK's stylesheet then redefine Adwaita's
`@define-color` names — **does not work**. GTK ships the *contained* (fully
resolved) stylesheets: `gtk-contained-dark.css` contains zero references to
`@theme_base_color` and 22 literal `#2d2d2d`. Its rules carry baked hex values,
so redefining the names afterwards re-tints nothing.

So `gen_base.py` extracts GTK's built-in stylesheet from its GResource and
rewrites **every colour literal** in it — 1244 colours for GTK3, 755 for GTK4.
The remap is hue-aware: near-neutral colours are mapped through a luminance ramp
onto the warm surface scale, and chromatic ones are re-hued to the matching
semantic family while keeping their original lightness. This keeps GTK's complete
widget coverage instead of leaving unstyled gaps in less-common widgets.

## Requirements

Tested on **Ubuntu 26.04 / XFCE 4.20 / X11**. Wayland is not supported — the
xfwm4 decorations and several tools here are X11-only.

```bash
# core theme
sudo apt install -y python3-pil python3-cairo

# desktop shell (optional — only if you want the polybar setup)
sudo apt install -y polybar picom rofi plank playerctl \
                    fonts-font-awesome fonts-jetbrains-mono \
                    fonts-materialdesignicons-webfont

# recommended: completes the icon theme's declared fallback chain
sudo apt install -y breeze-icon-theme
```

Icons pair well with [Colloid-Orange-Dark](https://github.com/vinceliuice/Colloid-icon-theme).

## Install

```bash
git clone https://github.com/tosin2013/neotokyo-theme
cd neotokyo-theme

./install.sh          # GTK + xfwm4 + terminal + fonts + wallpaper
./rice/install-rice.sh # optional: polybar + picom + rofi + plank
```

Both are **user-level only** — no `sudo`, nothing written outside `$HOME`. Each
records the current settings to a baseline file *before* changing anything.

```bash
./uninstall.sh              # restore previous GTK/xfwm4/terminal/fonts
./rice/uninstall-rice.sh    # restore the XFCE panel and xfwm4 compositing
```

## Layout

```
_palette.py          single source of truth for every colour
gen_base.py          recolours GTK's built-in stylesheets
gen_css.py           GTK3/GTK4/panel stylesheets
gen_xfwm4.py         window decoration PNGs + themerc
gen_wallpaper.py     procedural wallpaper (pycairo)
gen_rice.py          polybar / picom / rofi configs
gen_misc.py          terminal scheme + theme metadata
gen_shell.py         vim-airline theme, .vimrc, bash prompt
check_css.py         validates CSS through GTK's real parser
rice/                polybar, picom, rofi, install/uninstall
plugins/             xfce4-panel plugin helpers (pre-polybar setup)
plank/               transparent dock theme
shell/               vimrc, airline theme, bash prompt
wallpapers/          wallpaper + AI prompt guide
```

Generated files (`gtk3.css`, `xfwm4/`, …) are **not** committed — they are built
at install time so the palette stays authoritative.

## Verification built into the build

Theming fails *silently* in several places, so the generators gate on it:

- **Contrast gate** — every pair checked against WCAG AA before install.
- **CSS parse gate** (`check_css.py`) — runs each stylesheet through GTK's real
  parser. GTK fails soft: one unknown property silently drops the rest of the
  rule block. This is the check that catches "the theme looks half-applied".
- **Asset completeness gate** — a single missing xfwm4 PNG silently reverts the
  entire decoration to the default theme, so the full matrix is asserted.
- **Font resolution** — naming a font that isn't installed doesn't error;
  fontconfig substitutes silently. `gen_rice.py` resolves families at generation
  time and picks the best one actually present.

### Powerline glyphs

No Nerd Font download is needed. Upstream **JetBrains Mono ships the powerline
separators** (`U+E0B0`–`U+E0B3`) natively, so `fonts-jetbrains-mono` is enough
for both the bar and the vim statusline. It lacks only the Nerd Font *extras*
(devicons, file-type glyphs). Set your terminal font to JetBrains Mono or the
separators render as boxes.

## Privacy mode

The bar shows your **SSID** and the **title of whatever window is focused** —
both end up in any screenshot you publish. Rebuild with privacy mode to mask
them:

```bash
NEOTOKYO_PRIVACY=1 python3 gen_rice.py   # SSID -> icon only, title -> "Neotokyo"
./rice/launch.sh
```

Off by default, so the bar stays informative day to day. Re-run without the
variable to restore.

## Wallpaper

Two options ship here:

- `wallpapers/neotokyo-fallback.png` — procedurally generated by
  `gen_wallpaper.py` (1920×1080). Fully original and reproducible from code.
- `wallpapers/neotokyo-rooftop.jpeg` — **AI-generated** (Google Gemini), included
  as the reference look. If you plan to redistribute, check your generator's
  terms; `wallpapers/PROMPTS.md` has tuned prompts to make your own instead.

`PROMPTS.md` is worth reading on its own — it documents the two failure modes
these prompts are engineered around, including why generic prompts wash out Black
features and how to prevent it.

## Known limitations

- **X11 only.** No Wayland support.
- **libadwaita apps ignore user themes** by design. The `~/.config/gtk-4.0/gtk.css`
  override reaches plain GTK4 apps and some libadwaita widgets; coverage varies
  per app. `GTK_THEME=Neotokyo` in a `.desktop` Exec line is the per-app escape hatch.
- **`gen_wallpaper.py` is hardcoded to 1920×1080.** The polybar geometry uses
  percentages and adapts; the wallpaper does not.
- **Icon theme is not included** — drawing 16,000 icons isn't realistic. Use
  Colloid-Orange-Dark.

## Credits

- Bar layout (wide floating top bar + bottom island) adapted from
  [aadityasinha-dotcom/dotfile](https://github.com/aadityasinha-dotcom/dotfile).
  Rewritten for XFCE — the original targets bspwm.
- Icons: [Colloid](https://github.com/vinceliuice/Colloid-icon-theme) by vinceliuice.

## Licence

MIT — see [LICENSE](LICENSE). The AI-generated wallpaper is excluded from this
grant; see the note above.
