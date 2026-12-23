#!/usr/bin/env python3
"""Generate 5 distinct Special Edition Skylander R25 Tronton liveries (pure Rachman 7X).

Each unit uses a unique dark palette distinct from the factory base models
(r25_v1 British Racing Green & r25_v2 Deep Burgundy) and carries a crisp
SPECIAL EDITION badge on both sides.

Units:
  1. R25-01 Dear God          — Matte Obsidian Black × Gold Chrome
  2. R25-02 So Far Away       — Midnight Plum × Platinum Silver
  3. R25-03 Shepherd of Fire  — Smoked Charcoal × Molten Copper-Ember
  4. R25-05 Save Me           — Deep Arctic Slate-Blue × Ice Cyan-Silver
  5. R25-09 Requiem           — Dark Espresso Bronze × Antique Gold-Bronze
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent
MASTER_R25_DIR = BASE_DIR / "output_master" / "04_Skylander_R25_Tronton"
OUT_DIR = BASE_DIR / "output" / "04_Skylander_R25_Tronton_Dark_Special"


def _find_font(bold: bool = True) -> str:
    candidates = (
        [
            "/usr/share/fonts/google-noto/NotoSans-Bold.ttf",
            "/usr/share/fonts/liberation-sans/LiberationSans-Bold.ttf",
            "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/google-noto/NotoSans-Medium.ttf",
            "/usr/share/fonts/google-noto/NotoSans-Regular.ttf",
            "/usr/share/fonts/liberation-sans/LiberationSans-Regular.ttf",
            "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf",
        ]
    )
    for c in candidates:
        if Path(c).exists():
            return c
    return "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf"


def _body_mask(arr: np.ndarray, variant: str) -> tuple[np.ndarray, np.ndarray]:
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    if variant == "v1":
        # British Racing Green base
        mask = (g - r > 6.0) & (g - b > 4.0) & (lum > 10.0) & (lum < 145.0)
    else:
        # Deep Burgundy base (exclude bright red tail lights & gold/white trim)
        mask = (r - g > 10.0) & (r - b > 6.0) & (g < 75.0) & (b < 65.0) & (lum > 10.0) & (lum < 115.0)
    return mask, lum


def _recolor_body(
    arr: np.ndarray,
    mask: np.ndarray,
    lum: np.ndarray,
    target_rgb: tuple[float, float, float],
    contrast: float = 0.9,
    min_shade: float = 0.54,
    max_shade: float = 1.22,
) -> np.ndarray:
    out = arr.copy()
    if not mask.any():
        return out
    ref = max(22.0, float(np.median(lum[mask])))
    shade = np.clip(((lum / ref) - 1.0) * contrast + 1.0, min_shade, max_shade)
    out[mask] = np.clip(shade[mask, None] * np.array(target_rgb, dtype=np.float32)[None, :], 0, 255)
    return out


def _extract_7x_wing_rgba(src_img: Image.Image) -> Image.Image:
    crop = np.array(src_img.crop((75, 825, 215, 915)).convert("RGB"), dtype=np.float32)
    r, g, b = crop[..., 0], crop[..., 1], crop[..., 2]
    warm = (r - b > 18.0) & (r > 70.0)
    alpha = np.clip((r - b - 12.0) * 6.0, 0, 255).astype(np.uint8)
    alpha[~warm] = 0
    rgba = np.dstack([np.clip(crop, 0, 255).astype(np.uint8), alpha])
    im = Image.fromarray(rgba, "RGBA")
    bbox = im.getbbox()
    return im.crop(bbox) if bbox else im


def _apply_masked_overlay(base: Image.Image, ov: Image.Image, mask: np.ndarray, lum: np.ndarray, min_shade: float = 0.85) -> None:
    o_arr = np.array(ov, dtype=np.float32)
    ref = max(22.0, float(np.median(lum[mask])))
    shade = np.clip(lum / ref, min_shade, 1.15)
    o_arr[..., :3] = np.clip(o_arr[..., :3] * shade[..., None], 0, 255)
    o_arr[~mask, 3] = 0
    base.paste(Image.fromarray(o_arr.astype(np.uint8), "RGBA"), (0, 0), Image.fromarray(o_arr[..., 3].astype(np.uint8), "L"))


def _draw_pill(
    draw: ImageDraw.ImageDraw,
    cx: int,
    cy: int,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill_rgba: tuple[int, int, int, int],
    text_rgba: tuple[int, int, int, int],
    pad_x: int = 12,
    pad_y: int = 4,
) -> None:
    tb = draw.textbbox((0, 0), text, font=font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    rx0, ry0 = cx - tw // 2 - pad_x, cy - th // 2 - pad_y
    rx1, ry1 = cx + tw // 2 + pad_x, cy + th // 2 + pad_y
    draw.rounded_rectangle([rx0, ry0, rx1, ry1], radius=(ry1 - ry0) // 2, fill=fill_rgba)
    draw.text((cx, cy), text, font=font, fill=text_rgba, anchor="mm")


def _render_special(
    src_name: str,
    out_name: str,
    variant: str,
    body_rgb: tuple[float, float, float],
    accent_rgb: tuple[int, int, int],
    accent2_rgb: tuple[int, int, int],
    pill_text_rgb: tuple[int, int, int],
    title: str,
    subtitle: str,
    lyric: str,
    title_color: tuple[int, int, int],
    lyric_color: tuple[int, int, int],
    f_bold: str,
    f_med: str,
    wing_ref: Image.Image,
) -> Path:
    src = Image.open(MASTER_R25_DIR / src_name).convert("RGB")
    arr = np.array(src, dtype=np.float32)
    mask, lum = _body_mask(arr, variant)
    recolored = _recolor_body(arr, mask, lum, body_rgb, contrast=0.88, min_shade=0.54, max_shade=1.22)
    base = Image.fromarray(recolored.astype(np.uint8), "RGB")

    # Sharp accent blades + beltline pinstripe + oversized tinted 7X wing watermark
    wm = Image.new("RGBA", base.size, (0, 0, 0, 0))
    wd = ImageDraw.Draw(wm)
    a1 = (*accent_rgb, 255)
    a2 = (*accent2_rgb, 235)

    for pts_top, pts_bot, col in (
        ([(34, 922), (220, 984), (1590, 984), (1740, 1085)], [(34, 928), (220, 990), (1590, 990), (1740, 1091)], a1),
        ([(34, 1252), (820, 1252)], [(34, 1258), (820, 1258)], a1),
        ([(1085, 1252), (1490, 1188)], [(1085, 1258), (1490, 1192)], a2),
        ([(1995, 1662), (1815, 1724), (445, 1724), (295, 1825)], [(1995, 1668), (1815, 1730), (445, 1730), (295, 1831)], a1),
        ([(1995, 1992), (1210, 1992)], [(1995, 1998), (1210, 1998)], a1),
        ([(940, 1992), (540, 1928)], [(940, 1998), (540, 1932)], a2),
    ):
        wd.polygon(pts_top + list(reversed(pts_bot)), fill=col)

    # Diagonal twin speed blades
    wd.polygon([(940, 990), (960, 990), (1120, 1252), (1100, 1252)], fill=a1)
    wd.polygon([(924, 990), (931, 990), (1091, 1252), (1084, 1252)], fill=a2)
    wd.polygon([(1130, 1730), (1150, 1730), (990, 1992), (970, 1992)], fill=a1)
    wd.polygon([(1159, 1730), (1166, 1730), (1006, 1992), (999, 1992)], fill=a2)

    # Subtle front & rear bumper lip accents
    wd.rectangle([20, 488, 445, 495], fill=a1)
    wd.rectangle([500, 466, 900, 473], fill=a1)

    # Oversized tinted 7X wing watermark across rear tronton panel
    tint = np.array(accent_rgb, dtype=np.float32)
    for box in ((230, 990, 810, 1215), (1220, 1728, 1800, 1953)):
        w_res = wing_ref.copy()
        w_scale = min((box[2] - box[0]) / w_res.width, (box[3] - box[1]) / w_res.height)
        nw, nh = max(1, int(round(w_res.width * w_scale))), max(1, int(round(w_res.height * w_scale)))
        w_res = w_res.resize((nw, nh), Image.Resampling.LANCZOS)
        w_arr = np.array(w_res, dtype=np.float32)
        lum_w = (w_arr[..., 0] * 0.3 + w_arr[..., 1] * 0.59 + w_arr[..., 2] * 0.11) / 255.0
        w_arr[..., :3] = np.clip(lum_w[..., None] * tint[None, None, :] * 1.25, 0, 255)
        w_arr[..., 3] *= 0.28
        wm.paste(
            Image.fromarray(w_arr.astype(np.uint8), "RGBA"),
            (box[0] + ((box[2] - box[0]) - nw) // 2, box[1] + ((box[3] - box[1]) - nh) // 2),
            Image.fromarray(w_arr[..., 3].astype(np.uint8), "L"),
        )

    _apply_masked_overlay(base, wm, mask, lum, min_shade=0.86)

    # SPECIAL EDITION badge + editorial A7X typography (clean on solid rear quarter panel)
    ov = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    f_badge = ImageFont.truetype(f_bold, 10)
    f_t = ImageFont.truetype(f_bold, 21)
    f_sub = ImageFont.truetype(f_med, 10)
    f_q = ImageFont.truetype(f_med, 11)

    # v2 has built-in diagonal stripes on the rear quarter, so place text in the clean panel ahead of them
    coords = ((795, 1009), (1255, 1749)) if variant == "v2" else ((555, 1009), (1495, 1749))
    for cx, y0 in coords:
        _draw_pill(d, cx, y0, "SPECIAL EDITION", f_badge, (*accent_rgb, 255), (*pill_text_rgb, 255), pad_x=11, pad_y=3)
        d.text((cx, y0 + 25), title, font=f_t, fill=(*title_color, 255), anchor="mm")
        d.text((cx, y0 + 48), subtitle, font=f_sub, fill=(235, 236, 240, 255), anchor="mm")
        d.text((cx, y0 + 66), lyric, font=f_q, fill=(*lyric_color, 255), anchor="mm")

    base.paste(ov, (0, 0), ov)
    out_path = OUT_DIR / out_name
    base.save(out_path, "PNG")
    return out_path


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    f_bold = _find_font(bold=True)
    f_med = _find_font(bold=False)
    wing_ref = _extract_7x_wing_rgba(Image.open(MASTER_R25_DIR / "R25-01_Rachman7X_Dear_God_Reborn_AKAP_Solid.png").convert("RGB"))

    themes = [
        (
            "R25-01_Rachman7X_Dear_God_Reborn_AKAP_Solid.png",
            "R25-01_Dear_God_Special_Obsidian_Gold.png",
            "v1",
            (18, 20, 22),        # Matte Obsidian Black (vs green base)
            (224, 182, 76),      # Gold Chrome
            (184, 146, 52),      # Deep Gold
            (18, 20, 22),        # Dark pill text on gold
            "DEAR GOD",
            "R25-01 • OBSIDIAN GOLD • #7xGank",
            '"Dear God, the only thing I ask of you." — A7X',
            (236, 196, 92),
            (204, 198, 184),
        ),
        (
            "R25-02_Rachman7X_So_Far_Away_Reborn_AKAP_Solid.png",
            "R25-02_So_Far_Away_Special_MidnightPlum_Silver.png",
            "v2",
            (46, 20, 62),        # Midnight Plum / Aubergine (vs burgundy base)
            (214, 220, 232),     # Brushed Platinum Silver
            (182, 142, 220),     # Soft Amethyst
            (28, 14, 42),        # Dark plum pill text on silver
            "SO FAR AWAY",
            "R25-02 • MIDNIGHT PLUM • #7xGank",
            '"How do I live without the ones I love?" — A7X',
            (236, 240, 248),
            (208, 196, 220),
        ),
        (
            "R25-03_Rachman7X_Shepherd_of_Fire_Reborn_AKAP_Solid.png",
            "R25-03_Shepherd_of_Fire_Special_Charcoal_Ember.png",
            "v1",
            (40, 34, 32),        # Smoked Charcoal / Gunmetal (vs green base)
            (238, 114, 32),      # Molten Copper-Ember
            (248, 184, 72),      # Bright Amber
            (24, 12, 6),         # Dark text on ember
            "SHEPHERD OF FIRE",
            "R25-03 • CHARCOAL EMBER • #7xGank",
            '"Let\'s take a moment and break the ice." — A7X',
            (248, 152, 54),
            (218, 198, 180),
        ),
        (
            "R25-05_Rachman7X_Save_Me_Reborn_AKAP_Solid.png",
            "R25-05_Save_Me_Special_ArcticSlate_IceBlue.png",
            "v1",
            (18, 42, 68),        # Deep Arctic Slate-Blue (vs green base)
            (108, 196, 252),     # Ice Cyan-Blue
            (220, 232, 244),     # Silver Chrome
            (10, 24, 42),        # Dark navy text on ice blue
            "SAVE ME",
            "R25-05 • ARCTIC SLATE • #7xGank",
            '"Tonight we all die young." — A7X',
            (142, 212, 255),
            (196, 214, 230),
        ),
        (
            "R25-09_Rachman7X_Requiem_Reborn_AKAP_Solid.png",
            "R25-09_Requiem_Special_Espresso_Bronze.png",
            "v2",
            (54, 36, 22),        # Dark Espresso / Bronze (vs burgundy base)
            (214, 160, 68),      # Antique Bronze-Gold
            (156, 112, 46),      # Aged Brass
            (28, 18, 8),         # Dark espresso text on bronze
            "REQUIEM",
            "R25-09 • ESPRESSO BRONZE • #7xGank",
            '"Prodigia comploratus, silens oro." — A7X',
            (232, 184, 96),
            (214, 198, 174),
        ),
    ]

    for cfg in themes:
        p = _render_special(*cfg, f_bold=f_bold, f_med=f_med, wing_ref=wing_ref)
        print(f"[OK] {p}")


if __name__ == "__main__":
    main()
