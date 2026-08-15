# Neotokyo wallpaper — image prompts

Target: **1920×1080 (16:9)**, to match your display and the Neotokyo theme.

Scene: a Black man with locs on a rooftop at golden hour, overlooking a city
skyline. 80s anime, hand-painted cel style.

---

## Two things these prompts are engineered around

**1. Getting the character right.**
Generic prompts reliably wash out Black features — image models trained on
standard anime datasets drift toward lighter skin, softened features, and hair
that doesn't resemble locs. Hair is the single most common failure point: locs
have structure, weight and individual separation, and models will happily
render "generic dark anime hair" instead unless you force the issue.

The fix is **explicit, specific feature language** — never rely on a bare
descriptor and hope. Every prompt below names skin tone, loc structure, and
facial features separately. If a result drifts, *add more specificity*, don't
rephrase.

**2. Getting the era right.**
Period-authentic 80s anime is a *rendering technique*, not just a subject.
It needs: hand-painted cel shading with hard-edged highlights, bold thick
outlines, a muted faded-film palette, and visible grain. Negative prompts do
as much work as positive ones here — without them, models default hard to a
clean modern digital look.

---

## Palette to match the theme

Feed these in if your tool accepts color guidance:

| Role | Hex |
|---|---|
| Signal red | `#ff3b30` |
| Amber | `#ff9f1c` |
| Rust | `#c1440e` |
| Dark umber | `#2b1a12` |

The desktop chrome uses a muted burnt amber (`#d08a45`) pulled from this
palette, so anything in this family will sit correctly against the UI.

---

## Composition — tuned to your actual desktop

This matters more than it sounds. Your panel sits along the top, and XFCE
places desktop icons starting at the **top-left**.

- Put the figure **right of centre**, three-quarter view from behind or in
  profile, leaning on a rooftop railing.
- Keep the **upper-left third open sky** — gradient, low detail, low contrast.
  That's where your icons and panel live.
- Horizon and skyline in the **lower third**.
- No text, no logos, no signage in the upper-left quadrant.

---

## Variant 1 — Midjourney

```
1980s anime cel animation still, a Black man with long thick shoulder-length
locs standing on a rooftop at golden hour, seen from behind in three-quarter
view, leaning on a metal railing, overlooking a vast city skyline at sunset,
deep warm umber brown skin, locs individually defined with weight and
separation, prominent cheekbones, strong brow, broad nose, full lips, bomber
jacket, hand-painted cel shading, hard-edged specular highlights, bold thick
ink outlines, muted faded film stock palette, burnt amber and rust and deep
umber, low sun flare, film grain, slight VHS softness, retro city pop,
in the style of Hiroshi Nagai and Katsuhiro Otomo, figure positioned right of
centre, open gradient sky upper left, wide cinematic composition
--ar 16:9 --style raw --stylize 250
--no modern anime, digital art, 3d render, cgi, clean vector lines, smooth
gradients, hdr, 4k sharpness, contemporary fashion, smartphones, text,
watermark, oversaturated neon, glossy skin, lightened skin, straight hair
```

Tuning: raise `--stylize` toward 400 for more painterly drift, drop toward 100
if it stops looking like the brief. `--style raw` keeps Midjourney's default
prettification from sanding off the period look.

---

## Variant 2 — Flux / SDXL / Stable Diffusion (weighted)

**Positive:**
```
(1980s anime cel animation still:1.4), (hand-painted cel shading:1.3),
(bold thick ink outlines:1.2), retro anime film frame,
a Black man with (long thick locs:1.4), (locs individually rendered with
visible separation and weight:1.3), (deep warm umber brown skin:1.4),
(prominent cheekbones, broad nose, full lips, strong brow:1.3),
standing on a rooftop at golden hour, three-quarter view from behind,
leaning on a metal railing, overlooking a sprawling city skyline,
(muted faded film palette:1.2), burnt amber, rust orange, deep umber,
low sun, warm rim light on the figure, (35mm film grain:1.2),
(slight VHS softness:1.1), city pop aesthetic,
figure right of centre, open sky upper left, wide cinematic framing
```

**Negative:**
```
modern anime, digital art, 3d, cgi, octane render, vector art, clean lines,
smooth gradients, hdr, ultra sharp, 4k, 8k, contemporary fashion, smartphone,
text, watermark, signature, logo, oversaturated, neon pink, glossy skin,
(lightened skin:1.5), (pale skin:1.5), (straight hair:1.5),
(smooth hair:1.4), (afro:1.2), dreadlock texture loss, blurry face,
extra limbs, deformed hands
```

**Settings:** 1920×1080 (or 1344×768 then upscale ×1.5), CFG 5–7,
30–40 steps, DPM++ 2M Karras.

Note the weights on the negatives — `(lightened skin:1.5)` and
`(straight hair:1.5)` are doing real work. Those are the two failure modes
that show up most, and weighting them down is more effective than weighting
the positive descriptors up.

---

## Variant 3 — Natural language (ChatGPT / Gemini / Claude / Firefly)

> Create a 1920×1080 widescreen wallpaper in the style of a **1980s anime cel
> painting** — hand-painted, with visible brushwork, hard-edged shading, bold
> ink outlines, and the slightly faded look of aged film stock. Not modern
> digital anime.
>
> The scene: a **Black man with long, thick locs** stands on a rooftop at
> golden hour, seen from behind at a three-quarter angle, leaning on a metal
> railing and looking out over a huge city skyline. His **skin is a deep, warm
> umber brown**, and his **locs are rendered individually — you can see the
> separation and weight of each one** as they fall to his shoulders. Give him
> prominent cheekbones, a strong brow, a broad nose and full lips. He's
> wearing a bomber jacket.
>
> The sun is low and large on the horizon, washing everything in burnt amber,
> rust orange and deep umber. Warm rim light catches the edge of his figure
> and his locs. Add fine film grain.
>
> **Composition is important:** place him to the **right of centre**, and keep
> the **upper-left third of the frame as open, uncluttered gradient sky** —
> that area needs to stay visually quiet. The skyline sits in the lower third.
> No text or logos anywhere.

---

## If the result drifts — what to change

| Problem | Fix |
|---|---|
| Skin came out too light | Add `(deep umber brown skin:1.5)`, and put `pale skin, lightened skin` in negatives at 1.5 |
| Hair looks like generic anime hair, not locs | Add "each loc rendered as a distinct rope-like strand with visible texture"; negative-weight `smooth hair, straight hair` |
| Locs became an afro | Add `afro` to negatives — the two get conflated constantly |
| Looks like modern anime | Raise the cel/film-grain weights; make sure `digital art, clean lines, hdr` are all in negatives |
| Too neon / too saturated | Add "muted, desaturated, faded film stock"; negative `oversaturated, neon` |
| Face is distorted | Move the figure further from camera, or generate from behind so the face is minimal |
| Icons unreadable on the desktop | Regenerate asking for "darker, lower-contrast sky in the upper-left third" |

---

## Installing your generated image

Once you have a version you like:

```bash
# put it anywhere, then:
xfconf-query -c xfce4-desktop \
  -p /backdrop/screen0/monitorHDMI-1/workspace0/last-image \
  -s /path/to/your-image.png
```

Repeat for `workspace1`, `workspace2`, `workspace3` — you have four.
Or just right-click the desktop → **Desktop Settings**, which is easier.

The current procedural fallback lives at
`~/Pictures/wallpapers/neotokyo-fallback.png` and can be regenerated with
`python3 ~/.local/src/neotokyo-theme/gen_wallpaper.py`.
