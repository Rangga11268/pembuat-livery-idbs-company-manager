#!/usr/bin/env python3
"""Generate 4 distinct Special Edition Skylander R25 Tronton livery concepts (R25-01).

Concepts:
  1. Pearl White × Cobalt Aero      (Full body Pearl White + sweeping Cobalt/Gold swoosh + SRB)
  2. Stealth Carbon × Electric Cyan (Carbon-weave Gunmetal + sharp Cyan/Blue swoosh + SRB)
  3. Emerald Royal Heritage         (British Green + honeycomb + Royal Blue/Gold curve + SRB)
  4. A7X Dark Chrome Tribute        (Matte Obsidian-Emerald + oversized 7X watermark + Gold Chrome)
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE_DIR = Path(__file__).resolve().parents[2]
SRB_DIR = Path(__file__).resolve().parent
SRC_R25 = BASE_DIR / "output_master" / "04_Skylander_R25_Tronton" / "R25-01_Rachman7X_Dear_God_Reborn_AKAP_Solid.png"
OUT_DIR = BASE_DIR / "output" / "04_Skylander_R25_Tronton_Special_Concepts"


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


def _paste_rgba_fit(canvas: Image.Image, asset_path: Path, box: tuple[int, int, int, int], mirror: bool = False) -> None:
    x0, y0, x1, y1 = box
    im = Image.open(asset_path).convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    if mirror:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    tw, th = max(1, x1 - x0), max(1, y1 - y0)
    scale = min(tw / im.width, th / im.height)
    nw, nh = max(1, int(round(im.width * scale))), max(1, int(round(im.height * scale)))
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas.paste(im, (x0 + (tw - nw) // 2, y0 + (th - nh) // 2), im)


def _body_mask_and_lum(arr: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Return (green_body_mask, luminance) keeping glass, tires, chrome & gold text untouched."""
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    # British Racing Green base has g noticeably higher than both r and b
    green_dom = (g - r > 6.0) & (g - b > 4.0) & (lum > 10.0) & (lum < 145.0)
    return green_dom, lum


def _recolor_body(
    arr: np.ndarray,
    body_mask: np.ndarray,
    lum: np.ndarray,
    target_rgb: tuple[float, float, float],
    contrast: float = 1.0,
    min_shade: float = 0.35,
    max_shade: float = 1.18,
) -> np.ndarray:
    """Recolor green body panels preserving 3D lighting, louvers, and panel seams."""
    out = arr.copy()
    if not body_mask.any():
        return out
    ref = max(24.0, float(np.median(lum[body_mask])))
    shade = np.clip(((lum / ref) - 1.0) * contrast + 1.0, min_shade, max_shade)
    tgt = np.array(target_rgb, dtype=np.float32)
    out[body_mask] = np.clip(shade[body_mask, None] * tgt[None, :], 0, 255)
    return out


def _draw_bezier_ribbon(
    draw: ImageDraw.ImageDraw,
    pts_top: list[tuple[float, float]],
    pts_bot: list[tuple[float, float]],
    fill: tuple[int, int, int, int],
) -> None:
    draw.polygon(pts_top + list(reversed(pts_bot)), fill=fill)


def _eval_quad_bezier(p0, p1, p2, n: int = 40) -> list[tuple[float, float]]:
    t = np.linspace(0.0, 1.0, n)
    return [
        (
            (1 - ti) ** 2 * p0[0] + 2 * (1 - ti) * ti * p1[0] + ti**2 * p2[0],
            (1 - ti) ** 2 * p0[1] + 2 * (1 - ti) * ti * p1[1] + ti**2 * p2[1],
        )
        for ti in t
    ]


def _carbon_weave_overlay(h: int, w: int, cell: int = 6) -> np.ndarray:
    """Return subtle multiplicative diagonal carbon-fiber weave factor (0.86..1.08)."""
    yy, xx = np.mgrid[0:h, 0:w]
    d1 = ((xx + yy) % cell) < (cell // 2)
    d2 = ((xx - yy) % cell) < (cell // 2)
    weave = np.where(d1 ^ d2, 1.09, 0.86).astype(np.float32)
    return weave


def _honeycomb_layer(size: tuple[int, int], box: tuple[int, int, int, int], color: tuple[int, int, int, int], radius: int = 16) -> Image.Image:
    x0, y0, x1, y1 = box
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    dx = int(radius * 1.75)
    dy = int(radius * 1.52)
    row = 0
    for cy in range(y0, y1 + dy, dy):
        off = dx // 2 if row % 2 else 0
        for cx in range(x0 + off, x1 + dx, dx):
            pts = [
                (cx + radius * np.cos(np.deg2rad(a)), cy + radius * np.sin(np.deg2rad(a)))
                for a in (30, 90, 150, 210, 270, 330)
            ]
            d.polygon(pts, outline=color, width=1)
        row += 1
    return layer


def _extract_7x_wing_rgba(src_img: Image.Image) -> Image.Image:
    """Extract the gold 7X wing emblem cleanly from upper-side rear glass pane."""
    # Upper-side rear pane emblem sits at x=75..215, y=825..915
    crop = np.array(src_img.crop((75, 825, 215, 915)).convert("RGB"), dtype=np.float32)
    r, g, b = crop[..., 0], crop[..., 1], crop[..., 2]
    # Gold emblem pixels are significantly warmer/brighter than the dark neutral glass behind it
    warm = (r - b > 18.0) & (r > 70.0)
    alpha = np.clip((r - b - 12.0) * 6.0, 0, 255).astype(np.uint8)
    alpha[~warm] = 0
    rgba = np.dstack([np.clip(crop, 0, 255).astype(np.uint8), alpha])
    im = Image.fromarray(rgba, "RGBA")
    bbox = im.getbbox()
    return im.crop(bbox) if bbox else im


def _apply_masked_overlay(base_rgb: Image.Image, overlay_rgba: Image.Image, body_mask: np.ndarray, lum: np.ndarray, min_shade: float = 0.72) -> None:
    """Composite overlay strictly onto solid body pixels with gentle 3D lighting preserved."""
    o_arr = np.array(overlay_rgba, dtype=np.float32)
    ref = max(24.0, float(np.median(lum[body_mask])))
    shade = np.clip(lum / ref, min_shade, 1.15)
    o_arr[..., :3] = np.clip(o_arr[..., :3] * shade[..., None], 0, 255)
    o_arr[~body_mask, 3] = 0
    alpha_img = Image.fromarray(o_arr[..., 3].astype(np.uint8), "L")
    base_rgb.paste(Image.fromarray(o_arr.astype(np.uint8), "RGBA"), (0, 0), alpha_img)


def _draw_side_pill(draw: ImageDraw.ImageDraw, cx: int, cy: int, text: str, font, fill, text_fill, pad_x=14, pad_y=6) -> None:
    tb = draw.textbbox((0, 0), text, font=font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    rx0, ry0 = cx - tw // 2 - pad_x, cy - th // 2 - pad_y
    rx1, ry1 = cx + tw // 2 + pad_x, cy + th // 2 + pad_y
    draw.rounded_rectangle([rx0, ry0, rx1, ry1], radius=(ry1 - ry0) // 2, fill=fill)
    draw.text((cx, cy), text, font=font, fill=text_fill, anchor="mm")


def build_concept_1_pearl_white(src: Image.Image, body_mask: np.ndarray, lum: np.ndarray, f_bold: str, f_med: str) -> Image.Image:
    arr = np.array(src, dtype=np.float32)
    # Full-body Pearl White / Ice Silver paint
    recolored = _recolor_body(arr, body_mask, lum, (232, 238, 246), contrast=0.55, min_shade=0.72, max_shade=1.08)
    base = Image.fromarray(recolored.astype(np.uint8), "RGB")

    # Sweeping aerodynamic Cobalt + Electric Blue + Gold swoosh across BOTH sides
    swoosh = Image.new("RGBA", base.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(swoosh)

    # Upper side (rear left, front right)
    top_u = _eval_quad_bezier((34, 922), (620, 1085), (1680, 1218))
    mid_u = _eval_quad_bezier((34, 1018), (620, 1142), (1680, 1266))
    bot_u = _eval_quad_bezier((34, 1272), (620, 1272), (1680, 1272))
    g_top_u = _eval_quad_bezier((34, 916), (620, 1077), (1680, 1210))
    g_bot_u = _eval_quad_bezier((34, 926), (620, 1089), (1680, 1222))

    _draw_bezier_ribbon(sd, mid_u, bot_u, (12, 42, 106, 255))        # Deep Navy lower flow
    _draw_bezier_ribbon(sd, top_u, mid_u, (0, 108, 242, 255))        # Electric Cobalt ribbon
    _draw_bezier_ribbon(sd, g_top_u, g_bot_u, (214, 172, 68, 255))   # Gold accent line

    # Lower side (front left, rear right)
    top_l = _eval_quad_bezier((1995, 1662), (1410, 1822), (350, 1956))
    mid_l = _eval_quad_bezier((1995, 1758), (1410, 1882), (350, 2004))
    bot_l = _eval_quad_bezier((1995, 2010), (1410, 2010), (350, 2010))
    g_top_l = _eval_quad_bezier((1995, 1656), (1410, 1814), (350, 1948))
    g_bot_l = _eval_quad_bezier((1995, 1666), (1410, 1826), (350, 1960))

    _draw_bezier_ribbon(sd, mid_l, bot_l, (12, 42, 106, 255))
    _draw_bezier_ribbon(sd, top_l, mid_l, (0, 108, 242, 255))
    _draw_bezier_ribbon(sd, g_top_l, g_bot_l, (214, 172, 68, 255))

    # Front & rear bumper Cobalt accent lip (top-left of UV)
    sd.rectangle([20, 410, 445, 560], fill=(12, 42, 106, 170))
    sd.rectangle([20, 404, 445, 412], fill=(214, 172, 68, 255))
    sd.rectangle([500, 408, 900, 520], fill=(12, 42, 106, 185))
    sd.rectangle([500, 400, 900, 408], fill=(0, 108, 242, 255))

    _apply_masked_overlay(base, swoosh, body_mask, lum, min_shade=0.78)

    # Crisp decals on the Pearl White & Cobalt body (zero glass overlap!)
    ov = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    f_h = ImageFont.truetype(f_bold, 15)
    f_s = ImageFont.truetype(f_med, 11)
    f_p = ImageFont.truetype(f_bold, 12)

    # Upper side
    _paste_rgba_fit(ov, SRB_DIR / "logos" / "srb_logo_trans.png", (218, 992, 360, 1126))
    _paste_rgba_fit(ov, SRB_DIR / "motors" / "honda-beat.webp", (378, 990, 598, 1134), mirror=False)
    _draw_side_pill(d, 760, 1014, "SPECIAL EDITION • R25 TRONTON", f_p, (12, 42, 106, 255), (255, 255, 255, 255), 14, 4)
    d.text((760, 1038), "RACHMAN 7X × SRB MOTORS", font=f_h, fill=(12, 42, 106, 255), anchor="mm")
    d.text((760, 1057), "WA 0897-8638-849  •  DP 500RB COD", font=f_s, fill=(40, 62, 108, 255), anchor="mm")

    # Lower side
    _paste_rgba_fit(ov, SRB_DIR / "motors" / "honda-beat.webp", (1430, 1730, 1650, 1874), mirror=True)
    _paste_rgba_fit(ov, SRB_DIR / "logos" / "srb_logo_trans.png", (1668, 1732, 1810, 1866))
    _draw_side_pill(d, 1270, 1754, "SPECIAL EDITION • R25 TRONTON", f_p, (12, 42, 106, 255), (255, 255, 255, 255), 14, 4)
    d.text((1270, 1778), "RACHMAN 7X × SRB MOTORS", font=f_h, fill=(12, 42, 106, 255), anchor="mm")
    d.text((1270, 1797), "WA 0897-8638-849  •  DP 500RB COD", font=f_s, fill=(40, 62, 108, 255), anchor="mm")

    base.paste(ov, (0, 0), ov)
    return base


def build_concept_2_stealth_carbon(src: Image.Image, body_mask: np.ndarray, lum: np.ndarray, f_bold: str, f_med: str) -> Image.Image:
    arr = np.array(src, dtype=np.float32)
    # Satin Gunmetal / Obsidian dark base with subtle carbon-fiber weave
    recolored = _recolor_body(arr, body_mask, lum, (32, 37, 45), contrast=0.95, min_shade=0.55, max_shade=1.22)
    weave = _carbon_weave_overlay(arr.shape[0], arr.shape[1], cell=6)
    recolored[body_mask] = np.clip(recolored[body_mask] * weave[body_mask, None], 0, 255)
    base = Image.fromarray(recolored.astype(np.uint8), "RGB")

    # Electric Blue -> Cyan racing speed swoosh (sharp tapered blades)
    swoosh = Image.new("RGBA", base.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(swoosh)

    # Upper side
    c_top_u = _eval_quad_bezier((34, 926), (560, 1110), (1560, 1218))
    c_mid_u = _eval_quad_bezier((34, 988), (560, 1142), (1560, 1236))
    c_bot_u = _eval_quad_bezier((34, 1042), (560, 1168), (1560, 1244))
    w_top_u = _eval_quad_bezier((34, 920), (560, 1104), (1560, 1212))
    w_bot_u = _eval_quad_bezier((34, 926), (560, 1110), (1560, 1218))
    _draw_bezier_ribbon(sd, c_mid_u, c_bot_u, (0, 112, 255, 255))
    _draw_bezier_ribbon(sd, c_top_u, c_mid_u, (0, 212, 255, 255))
    _draw_bezier_ribbon(sd, w_top_u, w_bot_u, (240, 248, 255, 255))
    # Secondary thin speed streak
    s1_t = _eval_quad_bezier((160, 1255), (700, 1212), (1320, 1170))
    s1_b = _eval_quad_bezier((160, 1264), (700, 1220), (1320, 1174))
    _draw_bezier_ribbon(sd, s1_t, s1_b, (0, 212, 255, 220))

    # Lower side
    c_top_l = _eval_quad_bezier((1995, 1666), (1470, 1850), (470, 1956))
    c_mid_l = _eval_quad_bezier((1995, 1728), (1470, 1882), (470, 1974))
    c_bot_l = _eval_quad_bezier((1995, 1782), (1470, 1908), (470, 1982))
    w_top_l = _eval_quad_bezier((1995, 1660), (1470, 1844), (470, 1950))
    w_bot_l = _eval_quad_bezier((1995, 1666), (1470, 1850), (470, 1956))
    _draw_bezier_ribbon(sd, c_mid_l, c_bot_l, (0, 112, 255, 255))
    _draw_bezier_ribbon(sd, c_top_l, c_mid_l, (0, 212, 255, 255))
    _draw_bezier_ribbon(sd, w_top_l, w_bot_l, (240, 248, 255, 255))
    s2_t = _eval_quad_bezier((1870, 1995), (1330, 1952), (710, 1910))
    s2_b = _eval_quad_bezier((1870, 2004), (1330, 1960), (710, 1914))
    _draw_bezier_ribbon(sd, s2_t, s2_b, (0, 212, 255, 220))

    # Subtle cyan chin accent front/rear
    sd.rectangle([20, 488, 445, 498], fill=(0, 212, 255, 255))
    sd.rectangle([500, 466, 900, 476], fill=(0, 212, 255, 255))

    _apply_masked_overlay(base, swoosh, body_mask, lum, min_shade=0.80)

    # Minimalist decals floating cleanly over carbon weave (zero glass overlap)
    ov = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    f_h = ImageFont.truetype(f_bold, 15)
    f_s = ImageFont.truetype(f_med, 11)

    _paste_rgba_fit(ov, SRB_DIR / "logos" / "srb_logo_trans.png", (215, 995, 355, 1130))
    _paste_rgba_fit(ov, SRB_DIR / "motors" / "honda-beat.webp", (386, 988, 608, 1134), mirror=False)
    d.text((755, 1028), "SRB MOTORS × 7X", font=f_h, fill=(0, 218, 255, 255), anchor="mm")
    d.text((755, 1050), "STEALTH CARBON EDITION", font=f_s, fill=(225, 236, 248, 255), anchor="mm")
    d.text((755, 1068), "WA 0897-8638-849", font=f_s, fill=(160, 200, 230, 255), anchor="mm")

    _paste_rgba_fit(ov, SRB_DIR / "motors" / "honda-beat.webp", (1422, 1728, 1644, 1874), mirror=True)
    _paste_rgba_fit(ov, SRB_DIR / "logos" / "srb_logo_trans.png", (1672, 1734, 1812, 1868))
    d.text((1302, 1768), "SRB MOTORS × 7X", font=f_h, fill=(0, 218, 255, 255), anchor="mm")
    d.text((1302, 1790), "STEALTH CARBON EDITION", font=f_s, fill=(225, 236, 248, 255), anchor="mm")
    d.text((1302, 1808), "WA 0897-8638-849", font=f_s, fill=(160, 200, 230, 255), anchor="mm")

    base.paste(ov, (0, 0), ov)
    return base


def build_concept_3_emerald_heritage(src: Image.Image, body_mask: np.ndarray, lum: np.ndarray, f_bold: str, f_med: str) -> Image.Image:
    # Keep flagship British Racing Green intact!
    base = src.copy()

    # Subtle tone-on-tone honeycomb pattern on the rear half of both sides
    hc_u = _honeycomb_layer(base.size, (34, 930, 1060, 1272), (214, 172, 68, 34), radius=15)
    hc_l = _honeycomb_layer(base.size, (1080, 1668, 1995, 2010), (214, 172, 68, 34), radius=15)
    _apply_masked_overlay(base, hc_u, body_mask, lum, min_shade=0.95)
    _apply_masked_overlay(base, hc_l, body_mask, lum, min_shade=0.95)

    # Flowing Royal Blue wing ribbon with double Gold pinstripes following the R25 body curve
    ribbon = Image.new("RGBA", base.size, (0, 0, 0, 0))
    rd = ImageDraw.Draw(ribbon)

    # Upper side
    t_u = _eval_quad_bezier((34, 932), (480, 1018), (1120, 1272))
    b_u = _eval_quad_bezier((34, 1052), (480, 1118), (985, 1272))
    _draw_bezier_ribbon(rd, t_u, b_u, (14, 58, 152, 235))
    # Double gold pinstripes
    for dy, alpha in ((-8, 255), (-18, 210)):
        gt = [(x, y + dy) for x, y in t_u]
        gb = [(x, y + dy + 4) for x, y in t_u]
        _draw_bezier_ribbon(rd, gt, gb, (214, 172, 68, alpha))

    # Lower side
    t_l = _eval_quad_bezier((1995, 1672), (1550, 1758), (910, 2010))
    b_l = _eval_quad_bezier((1995, 1792), (1550, 1858), (1045, 2010))
    _draw_bezier_ribbon(rd, t_l, b_l, (14, 58, 152, 235))
    for dy, alpha in ((-8, 255), (-18, 210)):
        gt = [(x, y + dy) for x, y in t_l]
        gb = [(x, y + dy + 4) for x, y in t_l]
        _draw_bezier_ribbon(rd, gt, gb, (214, 172, 68, alpha))

    _apply_masked_overlay(base, ribbon, body_mask, lum, min_shade=0.78)

    # VIP Heritage crest & refined SRB integration
    ov = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    f_h = ImageFont.truetype(f_bold, 14)
    f_s = ImageFont.truetype(f_med, 10)
    f_p = ImageFont.truetype(f_bold, 12)

    _paste_rgba_fit(ov, SRB_DIR / "logos" / "srb_logo_trans.png", (215, 995, 345, 1120))
    _draw_side_pill(d, 725, 1018, "SPECIAL EDITION • R25 TRONTON", f_p, (214, 172, 68, 255), (14, 24, 18, 255), 14, 5)
    d.text((725, 1044), "EMERALD ROYAL HERITAGE × SRB MOTORS", font=f_h, fill=(246, 236, 205, 255), anchor="mm")
    d.text((725, 1064), "DP MULAI 500RB • COD  •  WA 0897-8638-849", font=f_s, fill=(214, 226, 242, 255), anchor="mm")

    _paste_rgba_fit(ov, SRB_DIR / "logos" / "srb_logo_trans.png", (1685, 1735, 1815, 1860))
    _draw_side_pill(d, 1320, 1758, "SPECIAL EDITION • R25 TRONTON", f_p, (214, 172, 68, 255), (14, 24, 18, 255), 14, 5)
    d.text((1320, 1784), "EMERALD ROYAL HERITAGE × SRB MOTORS", font=f_h, fill=(246, 236, 205, 255), anchor="mm")
    d.text((1320, 1804), "DP MULAI 500RB • COD  •  WA 0897-8638-849", font=f_s, fill=(214, 226, 242, 255), anchor="mm")

    base.paste(ov, (0, 0), ov)
    return base


def build_concept_4_a7x_tribute(src: Image.Image, body_mask: np.ndarray, lum: np.ndarray, f_bold: str, f_med: str) -> Image.Image:
    arr = np.array(src, dtype=np.float32)
    # Matte Stealth Obsidian-Emerald (pure dark Rachman 7X signature)
    recolored = _recolor_body(arr, body_mask, lum, (15, 23, 20), contrast=0.85, min_shade=0.50, max_shade=1.20)
    base = Image.fromarray(recolored.astype(np.uint8), "RGB")

    # Oversized 7X wing emblem watermark sweeping across rear tronton body
    wing = _extract_7x_wing_rgba(src)
    wm = Image.new("RGBA", base.size, (0, 0, 0, 0))
    wd = ImageDraw.Draw(wm)

    # Gold Chrome sharp body-line accents
    for pts_top, pts_bot in (
        ([(34, 922), (220, 984), (1590, 984), (1740, 1085)], [(34, 928), (220, 990), (1590, 990), (1740, 1091)]),
        ([(34, 1252), (820, 1252)], [(34, 1258), (820, 1258)]),
        ([(1085, 1252), (1490, 1188)], [(1085, 1258), (1490, 1192)]),
        ([(1995, 1662), (1815, 1724), (445, 1724), (295, 1825)], [(1995, 1668), (1815, 1730), (445, 1730), (295, 1831)]),
        ([(1995, 1992), (1210, 1992)], [(1995, 1998), (1210, 1998)]),
        ([(940, 1992), (540, 1928)], [(940, 1998), (540, 1932)]),
    ):
        wd.polygon(pts_top + list(reversed(pts_bot)), fill=(224, 182, 76, 255))

    # Diagonal Gold Chrome blade accent
    wd.polygon([(940, 990), (960, 990), (1120, 1252), (1100, 1252)], fill=(224, 182, 76, 230))
    wd.polygon([(1130, 1730), (1150, 1730), (990, 1992), (970, 1992)], fill=(224, 182, 76, 230))

    # Oversized semi-transparent gold 7X wing watermark on rear quarter panels
    for box in ((230, 990, 810, 1220), (1220, 1728, 1800, 1958)):
        w_res = wing.copy()
        w_scale = min((box[2] - box[0]) / w_res.width, (box[3] - box[1]) / w_res.height)
        nw, nh = max(1, int(round(w_res.width * w_scale))), max(1, int(round(w_res.height * w_scale)))
        w_res = w_res.resize((nw, nh), Image.Resampling.LANCZOS)
        w_arr = np.array(w_res, dtype=np.float32)
        w_arr[..., 3] *= 0.24  # classy subtle watermark
        wm.paste(
            Image.fromarray(w_arr.astype(np.uint8), "RGBA"),
            (box[0] + ((box[2] - box[0]) - nw) // 2, box[1] + ((box[3] - box[1]) - nh) // 2),
            Image.fromarray(w_arr[..., 3].astype(np.uint8), "L"),
        )

    _apply_masked_overlay(base, wm, body_mask, lum, min_shade=0.85)

    # Editorial A7X Tribute typography
    ov = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    f_t = ImageFont.truetype(f_bold, 22)
    f_sub = ImageFont.truetype(f_med, 11)
    f_q = ImageFont.truetype(f_med, 12)

    for cx, y0 in ((535, 1020), (1510, 1760)):
        d.text((cx, y0), "DEAR GOD", font=f_t, fill=(224, 182, 76, 255), anchor="mm")
        d.text((cx, y0 + 26), "A7X DARK CHROME TRIBUTE  •  #7xGank", font=f_sub, fill=(235, 232, 220, 255), anchor="mm")
        d.text((cx, y0 + 48), "\"A lonely road, crossing another cold state line\"", font=f_q, fill=(182, 178, 164, 255), anchor="mm")

    base.paste(ov, (0, 0), ov)
    return base


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    src = Image.open(SRC_R25).convert("RGB")
    arr = np.array(src, dtype=np.float32)
    body_mask, lum = _body_mask_and_lum(arr)
    f_bold = _find_font(bold=True)
    f_med = _find_font(bold=False)

    builders = [
        ("R25-01_Concept1_PearlWhite_CobaltAero.png", build_concept_1_pearl_white),
        ("R25-01_Concept2_StealthCarbon_ElectricCyan.png", build_concept_2_stealth_carbon),
        ("R25-01_Concept3_Emerald_Royal_Heritage.png", build_concept_3_emerald_heritage),
        ("R25-01_Concept4_A7X_DarkChrome_Tribute.png", build_concept_4_a7x_tribute),
    ]
    for fname, fn in builders:
        out_img = fn(src, body_mask, lum, f_bold, f_med)
        out_path = OUT_DIR / fname
        out_img.save(out_path, "PNG")
        print(f"[OK] {out_path}")


if __name__ == "__main__":
    main()
