#!/usr/bin/env python3
"""Build PO Rachman 7X — Jetbus 5 SDD Sleeper Special Edition (2048×2048 RGB Solid).

Updated per user feedback:
  - Uses our exact familiar PO Rachman 7X British Racing Green (bases/sdd_v1.png)
    with 100% preserved 3D shading, louvers, seams, chrome badges & wheel arches
  - Unused Avenged Sevenfold nickname: '4:00 AM' (fitting overnight AKAP Sleeper!)
  - Removed red 'SPECIAL EDITION' pill under front 'JETBUS 5 SDD'
  - Replaced 'JETBUS 5 SDD / LUXURY IN MOTION' on both side upper windows with large 'SLEEPER'
  - Retains giant crimson-red '7X' monogram blended through louvers, diagonal
    crimson/amber slashes, 'SLEEPER EDITION' side badge, and clean 'AKAP' skirt badge
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = Path(__file__).resolve().parent
SRC_BASE = ROOT_DIR / "bases" / "sdd_v1.png"
OUT_DIR = ROOT_DIR / "output" / "03_Jetbus5_SDD_DoubleDecker_Sleeper_Special"
OUT_FILE = OUT_DIR / "SDD-SPL-01_Rachman7X_4AM_Sleeper_Special_Edition_Solid.png"

CRIMSON = (204, 24, 38)
AMBER = (244, 180, 36)
CREAM = (242, 240, 236)
GOLD_LIGHT = (240, 214, 132)


def _font(style: str, size: int) -> ImageFont.FreeTypeFont:
    options = {
        "bi": [
            "/usr/share/fonts/msttcore/arialbi.ttf",
            "/usr/share/fonts/liberation-sans/LiberationSans-BoldItalic.ttf",
            "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-BoldOblique.ttf",
        ],
        "bold": [
            "/usr/share/fonts/google-noto/NotoSans-Bold.ttf",
            "/usr/share/fonts/msttcore/arialbd.ttf",
            "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf",
        ],
        "serif": [
            "/usr/share/fonts/urw-base35/P052-Bold.otf",
            "/usr/share/fonts/msttcore/georgiab.ttf",
            "/usr/share/fonts/dejavu-serif-fonts/DejaVuSerif-Bold.ttf",
        ],
        "serif_it": [
            "/usr/share/fonts/urw-base35/P052-Italic.otf",
            "/usr/share/fonts/msttcore/georgiai.ttf",
            "/usr/share/fonts/msttcore/ariali.ttf",
        ],
    }
    for p in options[style]:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def _draw_star(draw: ImageDraw.ImageDraw, cx: float, cy: float, r_out: float, fill) -> None:
    r_in = r_out * 0.42
    pts = []
    for i in range(10):
        ang = np.deg2rad(-90 + i * 36)
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + r * np.cos(ang), cy + r * np.sin(ang)))
    draw.polygon(pts, fill=fill)


def _get_green_body_mask(arr: np.ndarray) -> np.ndarray:
    f = arr.astype(np.float32)
    r, g = f[..., 0], f[..., 1]
    return (g - r > 5.0) & (g > 16.0) & (r < 92.0)


def _draw_side_graphics(
    canvas: Image.Image,
    body_mask: np.ndarray,
    orig_lum: np.ndarray,
    is_upper: bool,
    rear_on_left: bool,
) -> None:
    by0, by1 = (934, 1286) if is_upper else (1670, 2020)
    roof_y0 = 602 if is_upper else 1338

    gfx = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(gfx)

    def _mx(x: float) -> float:
        return x if rear_on_left else 2056.0 - x

    def _poly(pts: list[tuple[float, float]], fill) -> None:
        d.polygon([(_mx(x), y) for x, y in pts], fill=fill)

    # 1. Giant stylized Crimson-Red '7X' monogram across rear flank
    monogram_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    md = ImageDraw.Draw(monogram_layer)
    cx_m = _mx(340)
    cy_m = by0 + 185
    font_7x = _font("bi", 360)
    md.text((cx_m, cy_m), "7X", font=font_7x, fill=(14, 15, 18, 220), anchor="mm", stroke_width=14, stroke_fill=(18, 20, 24, 220))
    md.text((cx_m, cy_m), "7X", font=font_7x, fill=(*CRIMSON, 232), anchor="mm", stroke_width=7, stroke_fill=(206, 208, 214, 210))
    _draw_star(md, _mx(272), by0 + 118, 22, (*CREAM, 235))
    _draw_star(md, _mx(418), by0 + 188, 26, (*CREAM, 235))

    m_arr = np.array(monogram_layer, dtype=np.uint8)
    clip_mask = np.zeros(canvas.size[::-1], dtype=bool)
    x_lo, x_hi = (70, 745) if rear_on_left else (1311, 1986)
    clip_mask[by0:by1, x_lo:x_hi] = True
    m_arr[~clip_mask, 3] = 0
    gfx.alpha_composite(Image.fromarray(m_arr, "RGBA"))

    # 2. Sharp rear diagonal Crimson-Red & Amber-Gold slash ribbons
    _poly([(46, by0 + 38), (94, by0 + 38), (382, by1), (326, by1)], (*CRIMSON, 238))
    _poly([(100, by0 + 38), (118, by0 + 38), (406, by1), (388, by1)], (*AMBER, 245))
    _poly([(46, by0 + 38), (94, by0 + 38), (74, roof_y0 + 120), (46, roof_y0 + 120)], (*CRIMSON, 215))

    # 3. Double Amber-Gold diagonal slash ahead of rear tronton axles
    _poly([(818, by0 + 10), (854, by0 + 10), (968, by1), (932, by1)], (*AMBER, 245))
    _poly([(862, by0 + 10), (880, by0 + 10), (994, by1), (976, by1)], (*AMBER, 235))
    _poly([(888, by0 + 10), (902, by0 + 10), (1016, by1), (1002, by1)], (*CRIMSON, 235))

    # 4. Crisp thin amber-gold accent stripe along upper skirt below beltline
    _poly([(70, by0 + 2), (1985, by0 + 2), (1985, by0 + 7), (70, by0 + 7)], (*AMBER, 165))

    # Mask strictly to real green body panels and modulate by 3D luminance (louvers show right through!)
    g_arr = np.array(gfx, dtype=np.float32)
    ref_lum = max(24.0, float(np.median(orig_lum[965:1005, 450:800])))
    shade = np.clip(orig_lum / ref_lum, 0.32, 1.30)
    g_arr[..., :3] = np.clip(g_arr[..., :3] * (0.45 + 0.55 * shade[..., None]), 0.0, 255.0)
    g_arr[~body_mask, 3] = 0.0

    canvas.paste(
        Image.fromarray(g_arr.astype(np.uint8), "RGBA"),
        (0, 0),
        Image.fromarray(g_arr[..., 3].astype(np.uint8), "L"),
    )

    # 5. Crisp white 'AKAP' badge centered neatly inside recessed bumper skirt panel
    bd = ImageDraw.Draw(canvas)
    ax = 1480 if rear_on_left else 576
    bd.text((ax, by1 - 24), "AKAP", font=_font("bold", 20), fill=CREAM, anchor="mm")


def _replace_jb5_with_sleeper_on_glass(canvas: Image.Image, orig_arr: np.ndarray) -> None:
    """Erase 'JETBUS 5 SDD / LUXURY IN MOTION' on both upper side windows & paint big 'SLEEPER'."""
    arr = np.array(canvas, dtype=np.uint8)
    # Sample clean horizontal row-by-row glass tint from adjacent empty window pane
    for y0, y1, x0, x1, sx in (
        (782, 868, 845, 1085, 760),   # upper side pane (replace JB5 SDD + LUXURY IN MOTION)
        (1520, 1606, 975, 1215, 1265),  # lower side pane (mirrored)
    ):
        clean_col = np.median(orig_arr[y0:y1, sx - 25:sx + 25, :], axis=1, keepdims=True)
        arr[y0:y1, x0:x1, :] = np.clip(clean_col, 0, 255).astype(np.uint8)

    canvas.paste(Image.fromarray(arr, "RGB"), (0, 0))

    d = ImageDraw.Draw(canvas)
    f_sleeper = _font("bi", 48)
    # Big crisp metallic 'SLEEPER' centered cleanly in the upper window pane (both sides!)
    for cx, cy in ((962, 824), (1094, 1562)):
        d.text((cx + 2, cy + 2), "SLEEPER", font=f_sleeper, fill=(8, 10, 12), anchor="mm")
        d.text((cx, cy), "SLEEPER", font=f_sleeper, fill=GOLD_LIGHT, anchor="mm")


def _draw_rear_accents(canvas: Image.Image, body_mask: np.ndarray, orig_lum: np.ndarray, orig_arr: np.ndarray) -> None:
    """Subtle factory-grade crimson+amber tapered pillar accents (zero taillight or gold-trim overlap!)."""
    gfx = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(gfx)

    # Slim tapered upper pillar pinstripes (flush on outer edges, never covering gold crown trim)
    d.polygon([(504, 134), (518, 126), (518, 224), (504, 232)], fill=(*CRIMSON, 210))
    d.polygon([(518, 126), (524, 122), (524, 220), (518, 224)], fill=(*AMBER, 225))

    d.polygon([(884, 134), (870, 126), (870, 224), (884, 232)], fill=(*CRIMSON, 210))
    d.polygon([(870, 126), (864, 122), (864, 220), (870, 224)], fill=(*AMBER, 225))

    # Tapered lower edge accents flanking louver grille (flush to edge, strictly outside black bezels)
    d.polygon([(503, 240), (514, 234), (510, 344), (503, 348)], fill=(*CRIMSON, 185))
    d.polygon([(885, 240), (874, 234), (878, 344), (885, 348)], fill=(*CRIMSON, 185))

    # Restrict strictly to green body pixels & shade by real 3D luminance
    g_arr = np.array(gfx, dtype=np.float32)
    ref_lum = max(24.0, float(np.median(orig_lum[965:1005, 450:800])))
    shade = np.clip(orig_lum / ref_lum, 0.35, 1.32)
    g_arr[..., :3] = np.clip(g_arr[..., :3] * (0.48 + 0.52 * shade[..., None]), 0.0, 255.0)
    rear_only = np.zeros_like(body_mask)
    rear_only[6:570, 492:896] = True
    # Also exclude original gold trim line pixels so the gold bar stays continuous on top!
    patch_r = orig_arr[..., 0].astype(np.float32)
    patch_b = orig_arr[..., 2].astype(np.float32)
    is_gold = (patch_r - patch_b > 28.0) & (patch_r > 95.0)
    g_arr[~(body_mask & rear_only & (~is_gold)), 3] = 0.0

    canvas.paste(
        Image.fromarray(g_arr.astype(np.uint8), "RGBA"),
        (0, 0),
        Image.fromarray(g_arr[..., 3].astype(np.uint8), "L"),
    )


def _draw_sleeper_branding(canvas: Image.Image) -> None:
    """Clean front windshield (no pill below JETBUS 5), centered rear A7X lyric & side SLEEPER EDITION badge."""
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # Front upper windshield — clean: JETBUS 5 SDD -> 4:00 AM -> SLEEPER CLASS (no red pill!)
    d.text((238, 184), "4:00 AM", font=_font("serif", 52), fill=GOLD_LIGHT, anchor="mm")
    d.text((238, 224), "SLEEPER CLASS", font=_font("bold", 16), fill=AMBER, anchor="mm")

    # Rear glass lyric quote — centered cleanly inside the actual glass window pane
    d.text((693, 62), '"Come back to me,', font=_font("serif_it", 19), fill=CREAM, anchor="mm")
    d.text((693, 88), 'before the dawn at 4:00 AM."', font=_font("serif_it", 17), fill=GOLD_LIGHT, anchor="mm")
    d.text((693, 110), "— A7X  •  SLEEPER", font=_font("bold", 11), fill=AMBER, anchor="mm")

    # Clean unit code on smooth lower bumper lip BELOW the thin red light bar (zero overlap!)
    d.text((693, 532), "SDD-SPL-01  •  0812-7707-0511", font=_font("bold", 12), fill=GOLD_LIGHT, anchor="mm")

    # Upper & lower side 'SLEEPER EDITION' pill right beside RACHMAN 7X logo
    for px, py in ((1015, 1004), (1040, 1740)):
        d.rounded_rectangle([px - 102, py - 15, px + 102, py + 15], radius=15, fill=(*CRIMSON, 235), outline=(*AMBER, 240), width=2)
        d.text((px, py), "SLEEPER EDITION", font=_font("bold", 15), fill=CREAM, anchor="mm")

    canvas.paste(ov, (0, 0), ov)


def _restore_sdd_wordmark(canvas: Image.Image, orig_arr: np.ndarray) -> None:
    """Keep original crisp 'SUPER DOUBLE DECKER' gold text cleanly on top of diagonal slash."""
    arr = np.array(canvas, dtype=np.uint8)
    for y0, y1, x0, x1 in ((1242, 1282, 825, 1220), (1978, 2018, 845, 1240)):
        patch = orig_arr[y0:y1, x0:x1].astype(np.float32)
        gold_mask = (patch[..., 0] - patch[..., 2] > 28.0) & (patch[..., 0] > 95.0)
        dst = arr[y0:y1, x0:x1]
        dst[gold_mask] = np.clip(patch[gold_mask], 0, 255).astype(np.uint8)
        arr[y0:y1, x0:x1] = dst
    canvas.paste(Image.fromarray(arr, "RGB"), (0, 0))


def main() -> None:
    # Keep exact familiar PO Rachman 7X British Racing Green from bases/sdd_v1.png!
    src = Image.open(SRC_BASE).convert("RGB")
    orig_arr = np.array(src, dtype=np.uint8)
    orig_lum = (0.299 * orig_arr[..., 0].astype(np.float32)
                + 0.587 * orig_arr[..., 1].astype(np.float32)
                + 0.114 * orig_arr[..., 2].astype(np.float32))
    body_mask = _get_green_body_mask(orig_arr)

    canvas = src.copy()
    _draw_side_graphics(canvas, body_mask, orig_lum, is_upper=True, rear_on_left=True)
    _draw_side_graphics(canvas, body_mask, orig_lum, is_upper=False, rear_on_left=False)
    _draw_rear_accents(canvas, body_mask, orig_lum, orig_arr)
    _replace_jb5_with_sleeper_on_glass(canvas, orig_arr)
    _draw_sleeper_branding(canvas)
    _restore_sdd_wordmark(canvas, orig_arr)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT_FILE, "PNG")
    print(f"[OK] {OUT_FILE} ({canvas.size[0]}x{canvas.size[1]} {canvas.mode})")


if __name__ == "__main__":
    main()
