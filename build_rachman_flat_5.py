#!/usr/bin/env python3
"""Build 5 clean Flat Solid RGBA PO Rachman 7X liveries from BAHAN NEW UV templates:
  1. JB3 Selendang Lama  (British Racing Green × Gold + oversized 7X crest)
  2. JB3 Voyager         (Matte Obsidian × Gold/Crimson cyber lines)
  3. JB5 Double Glass    (Deep Royal Navy × Gold/Electric Blue geometric flow)
  4. Skylander R25       (British Racing Green × Scania Griffin + #ScaniaTransJawa)
  5. Laksana SR2 XHD     (Deep Burgundy × Gold/Cream wave + oversized 7X crest)

Follows the crisp Flat Solid + Semi-Transparent Glass RGBA community formula:
  - Preserves each template's exact glass alpha transparency
  - Preserves top-right game badge (BUS SIMULATOR X / IDBS STUDIO) & yellow plate
  - Wipes 100% of previous PO graphics, text, and logos cleanly
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent
BAHAN_DIR = BASE_DIR.parent / "BAHAN NEW"
OUT_DIR = BASE_DIR / "output" / "07_Rachman7X_FlatSolid_5"

SRC_R25_MASTER = BASE_DIR / "output_master" / "04_Skylander_R25_Tronton" / "R25-01_Rachman7X_Dear_God_Reborn_AKAP_Solid.png"
GRIFFIN_R = BASE_DIR / "sponsors" / "scania" / "scania_griffin_right.png"
GRIFFIN_L = BASE_DIR / "sponsors" / "scania" / "scania_griffin_left.png"

GOLD = (228, 182, 76)
GOLD_LIGHT = (244, 214, 130)
CREAM = (246, 244, 238)
CRIMSON = (206, 26, 38)
EBLUE = (0, 128, 255)


def _font(style: str, size: int) -> ImageFont.FreeTypeFont:
    options = {
        "bold": [
            "/usr/share/fonts/google-noto/NotoSans-Bold.ttf",
            "/usr/share/fonts/msttcore/arialbd.ttf",
            "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf",
        ],
        "med": [
            "/usr/share/fonts/google-noto/NotoSans-Medium.ttf",
            "/usr/share/fonts/google-noto/NotoSans-Regular.ttf",
            "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf",
        ],
        "bi": [
            "/usr/share/fonts/msttcore/arialbi.ttf",
            "/usr/share/fonts/liberation-sans/LiberationSans-BoldItalic.ttf",
            "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-BoldOblique.ttf",
        ],
        "serif": [
            "/usr/share/fonts/urw-base35/P052-Bold.otf",
            "/usr/share/fonts/urw-base35/P052-Roman.otf",
            "/usr/share/fonts/msttcore/georgiab.ttf",
        ],
    }
    for p in options[style]:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def _extract_7x_wing() -> Image.Image:
    src = Image.open(SRC_R25_MASTER).convert("RGB")
    crop = np.array(src.crop((75, 825, 215, 915)), dtype=np.float32)
    r, _, b = crop[..., 0], crop[..., 1], crop[..., 2]
    warm = (r - b > 18.0) & (r > 70.0)
    alpha = np.clip((r - b - 12.0) * 6.0, 0, 255).astype(np.uint8)
    alpha[~warm] = 0
    im = Image.fromarray(np.dstack([np.clip(crop, 0, 255).astype(np.uint8), alpha]), "RGBA")
    bbox = im.getbbox()
    return im.crop(bbox) if bbox else im


def _paste_fit(canvas: Image.Image, im: Image.Image, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    tw, th = max(1, x1 - x0), max(1, y1 - y0)
    scale = min(tw / im.width, th / im.height)
    nw, nh = max(1, int(round(im.width * scale))), max(1, int(round(im.height * scale)))
    r = im.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas.paste(r, (x0 + (tw - nw) // 2, y0 + (th - nh) // 2), r)


def _cubic_bezier(p0, p1, p2, p3, n: int = 80) -> list[tuple[float, float]]:
    t = np.linspace(0.0, 1.0, n)
    return [
        (
            (1 - u) ** 3 * p0[0] + 3 * (1 - u) ** 2 * u * p1[0] + 3 * (1 - u) * u**2 * p2[0] + u**3 * p3[0],
            (1 - u) ** 3 * p0[1] + 3 * (1 - u) ** 2 * u * p1[1] + 3 * (1 - u) * u**2 * p2[1] + u**3 * p3[1],
        )
        for u in t
    ]


def _draw_tapered(draw: ImageDraw.ImageDraw, pts: list[tuple[float, float]], w0: float, w1: float, w2: float, fill) -> None:
    n = len(pts)
    up, lo = [], []
    for i in range(n):
        u = i / max(1, n - 1)
        hw = 0.5 * ((1 - u) ** 2 * w0 + 2 * (1 - u) * u * w1 + u**2 * w2)
        p0, p1 = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        d = float(np.hypot(dx, dy)) or 1.0
        nx, ny = -dy / d, dx / d
        up.append((pts[i][0] + nx * hw, pts[i][1] + ny * hw))
        lo.append((pts[i][0] - nx * hw, pts[i][1] - ny * hw))
    draw.polygon(up + list(reversed(lo)), fill=fill)


def _flat_clean_base(
    src_path: Path,
    body_rgb: tuple[int, int, int],
    preserve_boxes: list[tuple[int, int, int, int]],
    glass_wipe_boxes: list[tuple[int, int, int, int]] | None = None,
    glass_rgb: tuple[int, int, int] = (18, 22, 26),
    glass_alpha: int = 185,
    body_lum_thresh: int = 16,
    is_dark_body: bool = False,
) -> tuple[Image.Image, np.ndarray, np.ndarray]:
    """Produce a crisp Flat Solid RGBA canvas with zero leftover old stickers or logos."""
    src = Image.open(src_path).convert("RGBA")
    arr = np.array(src, dtype=np.uint8)
    r, g, b, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
    lum = 0.299 * r + 0.587 * g + 0.114 * b

    keep_mask = np.zeros(a.shape, dtype=bool)
    for x0, y0, x1, y1 in preserve_boxes:
        keep_mask[y0:y1, x0:x1] = True

    # Identify semi-transparent glass panes from original alpha
    glass_mask = (a > 0) & (a < 238) & (~keep_mask)

    # Also treat opaque old stickers sitting INSIDE glass_wipe_boxes as glass (except pure black borders)
    forced_glass = np.zeros(a.shape, dtype=bool)
    if glass_wipe_boxes:
        for x0, y0, x1, y1 in glass_wipe_boxes:
            forced_glass[y0:y1, x0:x1] = True
    # Only overwrite pixels inside glass_wipe_boxes that are either semi-transparent OR brighter than dark rubber seal (lum > 35)
    sticker_on_glass = forced_glass & (~keep_mask) & ((a < 238) | (lum > 32))
    glass_mask = glass_mask | sticker_on_glass

    if is_dark_body:
        body_mask = (a >= 238) & (lum >= 10) & (~keep_mask) & (~glass_mask)
    else:
        body_mask = (a >= 238) & (lum >= body_lum_thresh) & (~keep_mask) & (~glass_mask)

    out = arr.copy()
    # Wipe old body graphics/logos into pure crisp flat PO color
    out[body_mask, 0] = body_rgb[0]
    out[body_mask, 1] = body_rgb[1]
    out[body_mask, 2] = body_rgb[2]
    out[body_mask, 3] = 255

    # Wipe old glass stickers cleanly into uniform semi-transparent tinted glass
    out[glass_mask, 0] = glass_rgb[0]
    out[glass_mask, 1] = glass_rgb[1]
    out[glass_mask, 2] = glass_rgb[2]
    out[glass_mask, 3] = np.where(a[glass_mask] < 238, a[glass_mask], glass_alpha).astype(np.uint8)

    return Image.fromarray(out, "RGBA"), body_mask, glass_mask


def _composite_masked(base: Image.Image, ov: Image.Image, mask: np.ndarray) -> Image.Image:
    o_arr = np.array(ov, dtype=np.uint8)
    o_arr[~mask, 3] = 0
    return Image.alpha_composite(base, Image.fromarray(o_arr, "RGBA"))


def _draw_brand_block(d: ImageDraw.ImageDraw, cx: int, cy: int, wing_img: Image.Image, ov: Image.Image, unit: str, main_color=GOLD_LIGHT, sub_color=CREAM) -> None:
    d.text((cx, cy - 12), "RACHMAN 7X", font=_font("bold", 48), fill=(*main_color, 255), anchor="mm")
    d.text((cx, cy + 26), "TRANSPORTATION", font=_font("bold", 21), fill=(*sub_color, 255), anchor="mm")
    d.text((cx, cy + 54), unit, font=_font("bold", 16), fill=(*GOLD, 255), anchor="mm")


def build_jb3_sl(wing: Image.Image) -> Path:
    """JB 3 SELENDANG LAMA — Flat British Racing Green × Gold + oversized 7X crest."""
    base, body_mask, _ = _flat_clean_base(
        BAHAN_DIR / "JB 3 SELENDANG LAMA.png",
        body_rgb=(12, 54, 38),
        preserve_boxes=[(1620, 0, 2048, 560)],  # Keep BUS SIMULATOR X + yellow plate
        glass_wipe_boxes=[(40, 45, 420, 250), (520, 62, 815, 225), (30, 795, 1990, 955), (50, 1540, 2010, 1700)],
        glass_alpha=175,
    )
    gfx = Image.new("RGBA", base.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(gfx)

    # Smooth flat sweeping Gold + Cream + subtle Emerald ribbons
    for y_off, flip in ((0, False), (745, True)):
        def _pt(x, y):
            return (2040 - x, y + y_off) if flip else (x, y + y_off)
        c1 = [_pt(*p) for p in _cubic_bezier((60, 1070), (540, 1185), (1220, 1015), (1890, 1255))]
        c2 = [_pt(*p) for p in _cubic_bezier((110, 1120), (620, 1215), (1250, 1060), (1820, 1265))]
        c3 = [_pt(*p) for p in _cubic_bezier((40, 1030), (490, 1140), (1180, 990), (1740, 1200))]
        _draw_tapered(gd, c1, 18, 30, 3, (*GOLD, 255))
        _draw_tapered(gd, c2, 8, 16, 2, (*CREAM, 255))
        _draw_tapered(gd, c3, 4, 8, 1, (*CRIMSON, 255))
    # Clean rear cowl ribbon
    rc = _cubic_bezier((510, 480), (650, 350), (800, 260), (845, 70))
    _draw_tapered(gd, rc, 6, 18, 4, (*GOLD, 255))
    _draw_tapered(gd, [(x + 20, y) for x, y in rc], 3, 9, 2, (*CREAM, 255))

    base = _composite_masked(base, gfx, body_mask)

    ov = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # Oversized hero 7X wing crests at rear quarters
    _paste_fit(ov, wing, (150, 905, 585, 1180))
    _paste_fit(ov, wing, (1465, 1650, 1900, 1925))
    # Crisp brand blocks
    _draw_brand_block(d, 1410, 1045, wing, ov, "JB3-SL-01  •  0812-7707-0201")
    _draw_brand_block(d, 635, 1790, wing, ov, "JB3-SL-01  •  0812-7707-0201")
    # Glass decals
    d.text((1020, 868), "LUXURY IN MOTION", font=_font("bold", 34), fill=(*CREAM, 255), anchor="mm")
    d.text((1460, 928), "#7xGank", font=_font("bi", 28), fill=(*GOLD_LIGHT, 255), anchor="mm")
    d.text((1020, 1612), "LUXURY IN MOTION", font=_font("bold", 34), fill=(*CREAM, 255), anchor="mm")
    d.text((580, 1672), "#7xGank", font=_font("bi", 28), fill=(*GOLD_LIGHT, 255), anchor="mm")
    # Front windshield + Rear cowl
    d.text((235, 130), "RACHMAN 7X", font=_font("bold", 30), fill=(*GOLD_LIGHT, 255), anchor="mm")
    d.text((235, 220), "JETBUS 3+", font=_font("bi", 28), fill=(*CREAM, 255), anchor="mm")
    d.text((685, 392), "RACHMAN 7X", font=_font("bold", 34), fill=(*GOLD_LIGHT, 255), anchor="mm")
    _paste_fit(ov, wing, (625, 412, 745, 480))

    base = Image.alpha_composite(base, ov)
    out = OUT_DIR / "JB3_SelendangLama_Rachman7X_FlatSolid.png"
    base.save(out, "PNG")
    return out


def build_jb3_voyager(wing: Image.Image) -> Path:
    """JB 3 VOYAGER — Matte Obsidian × sharp Gold/Crimson cyber lines."""
    base, body_mask, _ = _flat_clean_base(
        BAHAN_DIR / "JB 3 VOYAGER.png",
        body_rgb=(20, 22, 26),
        preserve_boxes=[(1620, 0, 2048, 560)],
        glass_wipe_boxes=[(40, 45, 420, 250), (520, 62, 815, 225), (30, 795, 1990, 955), (50, 1540, 2010, 1700)],
        glass_alpha=175,
        is_dark_body=True,
    )
    gfx = Image.new("RGBA", base.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(gfx)

    for flip, dy in ((False, 0), (True, 745)):
        def _p(x, y):
            return (2040 - x, y + dy) if flip else (x, y + dy)
        # Sharp aggressive cyber racing bars
        gd.polygon([_p(90, 975), _p(580, 975), _p(780, 1175), _p(1960, 1175), _p(1960, 1192), _p(768, 1192), _p(568, 992), _p(90, 992)], fill=(*GOLD, 255))
        gd.polygon([_p(120, 1010), _p(520, 1010), _p(700, 1152), _p(1740, 1152), _p(1720, 1164), _p(690, 1164), _p(510, 1022), _p(120, 1022)], fill=(*CRIMSON, 255))
        gd.polygon([_p(60, 1218), _p(1890, 1218), _p(1890, 1248), _p(60, 1248)], fill=(*GOLD, 255))
        gd.polygon([_p(60, 1204), _p(1440, 1204), _p(1465, 1214), _p(60, 1214)], fill=(*CREAM, 255))

    base = _composite_masked(base, gfx, body_mask)

    ov = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    _paste_fit(ov, wing, (140, 1010, 440, 1195))
    _paste_fit(ov, wing, (1600, 1755, 1900, 1940))
    _draw_brand_block(d, 1410, 1068, wing, ov, "JB3-VY-01  •  0812-7707-0202")
    _draw_brand_block(d, 635, 1812, wing, ov, "JB3-VY-01  •  0812-7707-0202")
    d.text((1020, 868), "#7xGank  •  VOYAGER", font=_font("bi", 32), fill=(*CREAM, 255), anchor="mm")
    d.text((1020, 1612), "#7xGank  •  VOYAGER", font=_font("bi", 32), fill=(*CREAM, 255), anchor="mm")
    d.text((235, 130), "RACHMAN 7X", font=_font("bold", 30), fill=(*GOLD_LIGHT, 255), anchor="mm")
    d.text((685, 392), "RACHMAN 7X", font=_font("bold", 34), fill=(*GOLD_LIGHT, 255), anchor="mm")
    _paste_fit(ov, wing, (625, 412, 745, 480))

    base = Image.alpha_composite(base, ov)
    out = OUT_DIR / "JB3_Voyager_Rachman7X_FlatSolid.png"
    base.save(out, "PNG")
    return out


def build_jb5_dg(wing: Image.Image) -> Path:
    """JB 5 DG — Deep Royal Navy × Gold/Electric Blue geometric flow."""
    base, body_mask, _ = _flat_clean_base(
        BAHAN_DIR / "JB 5 DG.png",
        body_rgb=(14, 34, 68),
        preserve_boxes=[(1195, 30, 1610, 445), (1620, 0, 2048, 560)],  # Keep metallic wheel hub + BSX badge
        glass_wipe_boxes=[(30, 48, 430, 280), (520, 62, 825, 220), (30, 790, 1990, 965), (50, 1540, 2010, 1710)],
        glass_alpha=200,
        is_dark_body=True,
    )
    gfx = Image.new("RGBA", base.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(gfx)

    for flip, dy in ((False, 0), (True, 745)):
        def _p(x, y):
            return (2040 - x, y + dy) if flip else (x, y + dy)
        # Geometric diagonal chevrons + speed bar
        gd.polygon([_p(220, 960), _p(820, 960), _p(1160, 1260), _p(1090, 1260), _p(780, 982), _p(220, 982)], fill=(*GOLD, 255))
        gd.polygon([_p(340, 1012), _p(770, 1012), _p(1060, 1260), _p(1015, 1260), _p(745, 1030), _p(340, 1030)], fill=(*EBLUE, 255))
        for i in range(6):
            ox = 1140 + i * 72
            gd.polygon([_p(ox, 1188), _p(ox + 38, 1188), _p(ox + 56, 1212), _p(ox + 18, 1212)], fill=(*GOLD, 255))
        gd.polygon([_p(40, 1050), _p(580, 1260), _p(40, 1260)], fill=(0, 88, 210, 90))

    base = _composite_masked(base, gfx, body_mask)

    ov = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    _paste_fit(ov, wing, (150, 995, 450, 1185))
    _paste_fit(ov, wing, (1590, 1740, 1890, 1930))
    _draw_brand_block(d, 1410, 1068, wing, ov, "JB5-DG-01  •  0812-7707-0199")
    _draw_brand_block(d, 635, 1812, wing, ov, "JB5-DG-01  •  0812-7707-0199")
    d.text((1040, 922), "ULTIMATE  7X  RIDE", font=_font("bold", 34), fill=(*CREAM, 255), anchor="mm")
    d.text((1000, 1666), "ULTIMATE  7X  RIDE", font=_font("bold", 34), fill=(*CREAM, 255), anchor="mm")
    d.text((235, 132), "JETBUS 5  •  7X", font=_font("bi", 26), fill=(*GOLD_LIGHT, 255), anchor="mm")
    d.text((685, 360), "RACHMAN 7X", font=_font("bold", 34), fill=(*GOLD_LIGHT, 255), anchor="mm")
    _paste_fit(ov, wing, (625, 382, 745, 450))

    base = Image.alpha_composite(base, ov)
    out = OUT_DIR / "JB5_DG_Rachman7X_FlatSolid.png"
    base.save(out, "PNG")
    return out


def build_r25_flat(wing: Image.Image) -> Path:
    """R25 .png — Flat British Racing Green × oversized Scania Griffin + #ScaniaTransJawa."""
    base, body_mask, _ = _flat_clean_base(
        BAHAN_DIR / "R25 .png",
        body_rgb=(12, 54, 38),
        preserve_boxes=[(1620, 0, 2048, 560)],  # Keep IDBS STUDIO + yellow plate
        glass_wipe_boxes=[(25, 58, 450, 220), (515, 52, 870, 155), (60, 820, 1960, 965), (80, 1565, 1985, 1715)],
        glass_alpha=210,
    )
    gfx = Image.new("RGBA", base.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(gfx)

    for flip, dy in ((False, 0), (True, 748)):
        def _p(x, y):
            return (2030 - x, y + dy) if flip else (x, y + dy)
        c_g = [_p(*p) for p in _cubic_bezier((250, 1110), (620, 1082), (1080, 1168), (1890, 1215))]
        c_w = [_p(*p) for p in _cubic_bezier((275, 1138), (645, 1110), (1105, 1196), (1860, 1236))]
        _draw_tapered(gd, c_g, 20, 26, 3, (*GOLD, 255))
        _draw_tapered(gd, c_w, 10, 14, 2, (*CREAM, 255))

    base = _composite_masked(base, gfx, body_mask)

    ov = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # Oversized Scania Griffin on both rear pillars
    _paste_fit(ov, Image.open(GRIFFIN_R).convert("RGBA"), (42, 830, 390, 1245))
    _paste_fit(ov, Image.open(GRIFFIN_L).convert("RGBA"), (1640, 1578, 1988, 1992))
    # Brand blocks + glass decals
    _draw_brand_block(d, 1390, 1068, wing, ov, "R25-FL-01  •  SCANIA K450 CB")
    _draw_brand_block(d, 640, 1816, wing, ov, "R25-FL-01  •  SCANIA K450 CB")
    d.text((880, 888), "#ScaniaTransJawa", font=_font("bi", 32), fill=(*CREAM, 255), anchor="mm")
    d.text((1150, 1636), "#ScaniaTransJawa", font=_font("bi", 32), fill=(*CREAM, 255), anchor="mm")
    d.text((235, 132), "SKYLANDER R25", font=_font("bold", 24), fill=(*CREAM, 255), anchor="mm")
    d.text((695, 360), "RACHMAN 7X", font=_font("bold", 34), fill=(*GOLD_LIGHT, 255), anchor="mm")
    _paste_fit(ov, wing, (635, 382, 755, 450))

    base = Image.alpha_composite(base, ov)
    out = OUT_DIR / "R25_Rachman7X_Scania_FlatSolid.png"
    base.save(out, "PNG")
    return out


def build_sr2_flat(wing: Image.Image) -> Path:
    """SR 2 — Deep Burgundy × Gold/Cream heartbeat wave + oversized 7X crest."""
    base, body_mask, _ = _flat_clean_base(
        BAHAN_DIR / "SR 2.png",
        body_rgb=(78, 18, 32),
        preserve_boxes=[(1620, 0, 2048, 560)],
        glass_wipe_boxes=[(30, 45, 440, 225), (525, 62, 860, 200), (60, 815, 1920, 975), (120, 1560, 1985, 1720)],
        glass_alpha=190,
        body_lum_thresh=42,  # Exclude SR 2 charcoal background (lum ~24)
    )
    gfx = Image.new("RGBA", base.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(gfx)

    for flip, dy in ((False, 0), (True, 742)):
        def _p(x, y):
            return (2035 - x, y + dy) if flip else (x, y + dy)
        # Sleek flat wave + gold pinstripe running across SR2 flank
        c1 = [_p(*p) for p in _cubic_bezier((480, 1085), (840, 995), (1220, 1185), (1680, 1110))]
        _draw_tapered(gd, c1, 14, 18, 3, (*GOLD, 255))
        c2 = [_p(*p) for p in _cubic_bezier((520, 1116), (860, 1030), (1240, 1212), (1640, 1138))]
        _draw_tapered(gd, c2, 7, 9, 2, (*CREAM, 255))

    base = _composite_masked(base, gfx, body_mask)

    ov = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # Oversized hero 7X wing crest at rear pillar (like SR2 Mercedes star composition!)
    _paste_fit(ov, wing, (70, 880, 480, 1225))
    _paste_fit(ov, wing, (1555, 1622, 1965, 1968))
    _draw_brand_block(d, 1400, 1045, wing, ov, "SR2-FL-01  •  0812-7707-0701")
    _draw_brand_block(d, 635, 1788, wing, ov, "SR2-FL-01  •  0812-7707-0701")
    d.text((1020, 868), "LIMITED EDITION  •  #7xGank", font=_font("bold", 28), fill=(*GOLD_LIGHT, 255), anchor="mm")
    d.text((1020, 1610), "LIMITED EDITION  •  #7xGank", font=_font("bold", 28), fill=(*GOLD_LIGHT, 255), anchor="mm")
    d.text((235, 130), "RACHMAN 7X", font=_font("bold", 30), fill=(*GOLD_LIGHT, 255), anchor="mm")
    d.text((685, 385), "RACHMAN 7X", font=_font("bold", 34), fill=(*GOLD_LIGHT, 255), anchor="mm")
    _paste_fit(ov, wing, (625, 405, 745, 475))

    base = Image.alpha_composite(base, ov)
    out = OUT_DIR / "SR2_Rachman7X_FlatSolid.png"
    base.save(out, "PNG")
    return out


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    wing = _extract_7x_wing()
    for fn in (build_jb3_sl, build_jb3_voyager, build_jb5_dg, build_r25_flat, build_sr2_flat):
        p = fn(wing)
        print(f"[OK] {p}")


if __name__ == "__main__":
    main()
