#!/usr/bin/env python3
"""Build 2048×2048 RGB Solid PO Rachman 7X liveries matched to bases/jb5_v1.png & jb5_v2.png:
  1. Medium Bus         (MED-01 'Warmness on the Soul' — jb5_v2 Deep Burgundy)
  2. JB5 Single Glass   (JB5SG-01 'The Fight'          — jb5_v1 British Racing Green)

Uses exact fleet colors and real RGBA decals extracted directly from bases/jb5_v1.png:
  - 7X wing emblem, RACHMAN 7X TRANSPORTATION wordmark, LUXURY IN MOTION,
    #7xGank, JETBUS 5 badge, and AC/WiFi/Toilet facility icons.
  - Clean understated champagne-gold double beltline (no sweeping thick ribbons).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

BASE_DIR = Path(__file__).resolve().parent
BP_DIR = BASE_DIR / "blueprints"
SRC_JB5_V1 = BASE_DIR / "bases" / "jb5_v1.png"

OUT_MED = BASE_DIR / "output" / "05_Medium_Bus" / "MED-01_Rachman7X_Warmness_on_the_Soul_AKAP_Solid.png"
OUT_JB5SG = BASE_DIR / "output" / "06_Jetbus5_SingleGlass" / "JB5SG-01_Rachman7X_The_Fight_AKAP_Solid.png"

# Exact PO Rachman 7X fleet colors sampled from bases/
JB5_V1_GREEN = (5, 47, 28)
JB5_V2_BURGUNDY = (79, 8, 22)
GLASS_DARK = (18, 17, 22)

# Champagne gold matching bases/jb5_v1.png beltline & lettering
GOLD = (224, 200, 134)
GOLD_LIGHT = (242, 224, 166)
CREAM = (244, 242, 236)


def _font(style: str, size: int) -> ImageFont.FreeTypeFont:
    options = {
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
        "bi": [
            "/usr/share/fonts/msttcore/arialbi.ttf",
            "/usr/share/fonts/liberation-sans/LiberationSans-BoldItalic.ttf",
            "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-BoldOblique.ttf",
        ],
    }
    for p in options[style]:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def _extract_on_dark(src: Image.Image, box: tuple[int, int, int, int], lo: float = 40.0, hi: float = 115.0) -> Image.Image:
    """Extract bright white/gold decals from dark tinted glass with clean unpremultiplied alpha."""
    arr = np.array(src.crop(box), dtype=np.float32)
    bg = np.percentile(arr.reshape(-1, 3), 25, axis=0)
    dist = np.linalg.norm(arr - bg[None, None, :], axis=2)
    # Also require brightness above dark glass so faint pane seams disappear
    lum = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]
    alpha_f = np.clip((np.maximum(dist, lum) - lo) / max(1.0, hi - lo), 0.0, 1.0)
    alpha_f[lum < 38.0] = 0.0
    # Unpremultiply lightly against bg to avoid dark halos
    safe_a = np.maximum(alpha_f[..., None], 0.15)
    rgb = np.clip((arr - bg[None, None, :] * (1.0 - alpha_f[..., None])) / safe_a, 0, 255)
    rgba = np.dstack([rgb.astype(np.uint8), (alpha_f * 255.0).astype(np.uint8)])
    im = Image.fromarray(rgba, "RGBA")
    bbox = im.getbbox()
    return im.crop(bbox) if bbox else im


def _extract_on_green_body(src: Image.Image, box: tuple[int, int, int, int]) -> Image.Image:
    """Extract metallic gold RACHMAN 7X logo & wing from jb5_v1.png green body without green spill."""
    arr = np.array(src.crop(box), dtype=np.float32)
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    # On jb5_v1 green body (5,47,28), gold lettering has high R and R >> G-threshold vs dark green bg
    gold_signal = r * 1.15 - np.maximum(g - r, 0.0) * 1.4
    alpha_f = np.clip((gold_signal - 48.0) / 72.0, 0.0, 1.0)
    alpha_f[r < 55.0] = 0.0
    # Clean green background color out of semi-transparent edge pixels
    bg = np.array([5.0, 47.0, 28.0], dtype=np.float32)
    safe_a = np.maximum(alpha_f[..., None], 0.18)
    rgb = np.clip((arr - bg[None, None, :] * (1.0 - alpha_f[..., None])) / safe_a, 0, 255)
    # Suppress tiny green cast on edges
    rgb[..., 1] = np.minimum(rgb[..., 1], rgb[..., 0] * 1.02 + 8.0)
    rgba = np.dstack([rgb.astype(np.uint8), (alpha_f * 255.0).astype(np.uint8)])
    im = Image.fromarray(rgba, "RGBA")
    bbox = im.getbbox()
    return im.crop(bbox) if bbox else im


def _load_fleet_decals() -> dict[str, Image.Image]:
    src = Image.open(SRC_JB5_V1).convert("RGB")
    return {
        "wing": _extract_on_dark(src, (90, 822, 226, 898), lo=42.0, hi=105.0),
        "jb5_badge": _extract_on_dark(src, (450, 808, 646, 858), lo=46.0, hi=110.0),
        "gank": _extract_on_dark(src, (458, 902, 632, 952), lo=58.0, hi=130.0),
        "luxury": _extract_on_dark(src, (824, 806, 1348, 862), lo=52.0, hi=120.0),
        "icons": _extract_on_dark(src, (1508, 896, 1712, 944), lo=48.0, hi=115.0),
        "rachman_logo": _extract_on_green_body(src, (1055, 995, 1600, 1080)),
    }


def _paste_fit(canvas: Image.Image, im: Image.Image, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    tw, th = max(1, x1 - x0), max(1, y1 - y0)
    scale = min(tw / im.width, th / im.height)
    nw, nh = max(1, int(round(im.width * scale))), max(1, int(round(im.height * scale)))
    r = im.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas.paste(r, (x0 + (tw - nw) // 2, y0 + (th - nh) // 2), r)


def _paint_alcoa_wheel(img: Image.Image, cx: int, cy: int, radius: int) -> None:
    """Brushed-chrome Alcoa rim replacing raw wireframe wheel hub."""
    d = ImageDraw.Draw(img)
    d.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=(22, 24, 28))
    r_rim = int(radius * 0.88)
    d.ellipse([cx - r_rim, cy - r_rim, cx + r_rim, cy + r_rim], fill=(176, 182, 190))
    r_dish = int(radius * 0.72)
    d.ellipse([cx - r_dish, cy - r_dish, cx + r_dish, cy + r_dish], fill=(138, 144, 154), outline=(228, 232, 238), width=3)
    for i in range(10):
        ang = np.deg2rad(i * 36)
        hx = cx + int(radius * 0.56 * np.cos(ang))
        hy = cy + int(radius * 0.56 * np.sin(ang))
        d.ellipse([hx - 7, hy - 7, hx + 7, hy + 7], fill=(26, 28, 32))
    r_hub = int(radius * 0.28)
    d.ellipse([cx - r_hub, cy - r_hub, cx + r_hub, cy + r_hub], fill=(208, 214, 222), outline=(86, 92, 102), width=3)
    for i in range(10):
        ang = np.deg2rad(i * 36 + 18)
        bx = cx + int(radius * 0.34 * np.cos(ang))
        by = cy + int(radius * 0.34 * np.sin(ang))
        d.ellipse([bx - 3, by - 3, bx + 3, by + 3], fill=(235, 240, 246))


def _paint_from_wireframe(
    bp_path: Path,
    body_rgb: tuple[int, int, int],
    side_bands: tuple[tuple[int, int], tuple[int, int]],
    glass_bands: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
    wheel_box: tuple[int, int, int, int] | None = None,
) -> tuple[Image.Image, np.ndarray, np.ndarray]:
    """Convert raw wireframe UV template into smooth, dot-free glossy painted base."""
    im = Image.open(bp_path).convert("RGB").resize((2048, 2048), Image.Resampling.LANCZOS)
    arr = np.array(im, dtype=np.float32)
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b

    glass_raw = ((b - r > 32.0) & (b > 135.0)).astype(np.float32)
    glass_smooth = ndimage.gaussian_filter(glass_raw, sigma=1.6)
    glass_mask = ndimage.binary_fill_holes(glass_smooth > 0.42)

    gray_body = (lum > 118.0) & (np.abs(b - r) < 30.0) & (~glass_mask)
    body_closed = ndimage.binary_closing(gray_body, iterations=5) & (~glass_mask)
    inv = ~body_closed & (~glass_mask)
    lbl, n_lbl = ndimage.label(inv)
    sizes = np.bincount(lbl.ravel())
    small_holes = (sizes < 260) & (np.arange(n_lbl + 1) > 0)
    body_mask = (body_closed | small_holes[lbl]) & (~glass_mask)
    if wheel_box is not None:
        wx0, wy0, wx1, wy1 = wheel_box
        body_mask[wy0:wy1, wx0:wx1] = False

    # Realistic subtle studio gloss matching jb5_v1.png / jb5_v2.png depth
    shade = np.ones((2048, 2048), dtype=np.float32)
    for y0, y1 in side_bands:
        t = np.linspace(0.0, 1.0, y1 - y0, dtype=np.float32)[:, None]
        profile = 1.06 + 0.14 * np.exp(-((t - 0.14) / 0.16) ** 2) - 0.28 * (t ** 1.7)
        shade[y0:y1, :] = profile
    shade[0:580, :] = np.linspace(1.08, 0.84, 580, dtype=np.float32)[:, None]

    out = np.zeros((2048, 2048, 3), dtype=np.uint8)
    bc = np.array(body_rgb, dtype=np.float32)
    out[body_mask] = np.clip(bc[None, :] * shade[body_mask, None], 0, 255).astype(np.uint8)

    # Smooth tinted dark glass with subtle sky sheen
    g_shade = np.ones((2048, 2048), dtype=np.float32)
    for y0, y1 in glass_bands:
        t = np.linspace(0.0, 1.0, y1 - y0, dtype=np.float32)[:, None]
        g_shade[y0:y1, :] = 1.48 * (1.0 - t) + 0.85 * t + 0.16 * np.exp(-((t - 0.36) / 0.10) ** 2)
    gc = np.array(GLASS_DARK, dtype=np.float32)
    out[glass_mask] = np.clip(gc[None, :] * g_shade[glass_mask, None], 0, 255).astype(np.uint8)

    # Crisp dark rubber window seals
    seal = ndimage.binary_dilation(glass_mask, iterations=3) & (~glass_mask)
    out[seal] = (10, 12, 14)

    return Image.fromarray(out, "RGB"), body_mask, glass_mask


def _apply_beltlines(base: Image.Image, body_mask: np.ndarray, lines: list[tuple[int, int, int, int]]) -> None:
    """Apply clean understated PO Rachman 7X champagne-gold beltlines masked strictly to body."""
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for x0, x1, y, h in lines:
        d.rectangle([x0, y, x1, y + h], fill=(*GOLD, 245))
        d.rectangle([x0, y + h + 4, x1, y + h + 6], fill=(*GOLD_LIGHT, 175))
    arr = np.array(layer, dtype=np.uint8)
    arr[~body_mask, 3] = 0
    base.paste(Image.fromarray(arr, "RGBA"), (0, 0), Image.fromarray(arr[..., 3], "L"))


def build_medium_bus(decals: dict[str, Image.Image]) -> Path:
    """MED-01 — Warmness on the Soul (jb5_v2 Deep Burgundy × Champagne Gold)."""
    base, body_mask, _ = _paint_from_wireframe(
        BP_DIR / "Medium_Bus_UV.jpg",
        body_rgb=JB5_V2_BURGUNDY,
        side_bands=((995, 1284), (1728, 2012)),
        glass_bands=((72, 372), (818, 995), (1548, 1728)),
    )

    # Clean understated double beltline right under the windows (matching jb5_v1/v2)
    _apply_beltlines(base, body_mask, [
        (18, 1680, 1002, 7),
        (335, 1995, 1736, 7),
    ])

    # Subtle LED DRL & red tail bars
    ld = ImageDraw.Draw(base)
    ld.line([(68, 424), (168, 472)], fill=(238, 244, 252), width=5)
    ld.line([(408, 424), (308, 472)], fill=(238, 244, 252), width=5)
    ld.line([(496, 386), (496, 466)], fill=(214, 34, 42), width=8)
    ld.line([(888, 386), (888, 466)], fill=(214, 34, 42), width=8)

    ov = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # Front windshield
    d.text((238, 108), "MEDIUM BUS", font=_font("bold", 26), fill=CREAM, anchor="mm")
    d.line([(92, 130), (384, 130)], fill=GOLD, width=2)
    d.text((238, 198), "WARMNESS", font=_font("serif", 42), fill=GOLD_LIGHT, anchor="mm")
    d.text((238, 242), "ON THE SOUL", font=_font("serif", 32), fill=GOLD_LIGHT, anchor="mm")
    d.text((238, 342), "PO RACHMAN 7X TRANSPORTATION", font=_font("bold", 15), fill=CREAM, anchor="mm")

    # Rear glass lyric quote (A7X)
    d.text((692, 158), '"Your hazel green tint eyes', font=_font("serif_it", 19), fill=CREAM, anchor="mm")
    d.text((692, 184), 'watching every move I make." — A7X', font=_font("serif_it", 17), fill=GOLD_LIGHT, anchor="mm")

    # Rear body real fleet logo + 7X wing
    _paste_fit(ov, decals["rachman_logo"], (560, 386, 824, 450))
    d.text((692, 468), "MED-01  •  0812-7707-0401", font=_font("bold", 15), fill=GOLD_LIGHT, anchor="mm")

    # Upper side (right flank — front on right) — exact jb5_v1 layout
    _paste_fit(ov, decals["wing"], (78, 845, 200, 910))
    _paste_fit(ov, decals["gank"], (545, 922, 725, 968))
    _paste_fit(ov, decals["luxury"], (810, 838, 1320, 892))
    _paste_fit(ov, decals["icons"], (1485, 916, 1690, 964))
    _paste_fit(ov, decals["rachman_logo"], (855, 1022, 1395, 1104))
    d.text((1125, 1122), "MED-01  •  0812-7707-0401", font=_font("bold", 15), fill=GOLD, anchor="mm")

    # Lower side (left flank — front on left) — mirrored layout matching jb5_v1
    _paste_fit(ov, decals["wing"], (1810, 1575, 1932, 1640))
    _paste_fit(ov, decals["gank"], (1290, 1652, 1470, 1698))
    _paste_fit(ov, decals["luxury"], (695, 1568, 1205, 1622))
    _paste_fit(ov, decals["icons"], (320, 1646, 525, 1694))
    _paste_fit(ov, decals["rachman_logo"], (620, 1756, 1160, 1838))
    d.text((890, 1856), "MED-01  •  0812-7707-0401", font=_font("bold", 15), fill=GOLD, anchor="mm")

    base.paste(ov, (0, 0), ov)
    OUT_MED.parent.mkdir(parents=True, exist_ok=True)
    base.save(OUT_MED, "PNG")
    return OUT_MED


def _draw_jb5_badge(draw: ImageDraw.ImageDraw, cx: int, cy: int, scale: float = 1.0) -> None:
    """Clean crisp vector 'JETBUS 5' wordmark (no garbled subtext!)."""
    f_jb = _font("bi", int(34 * scale))
    f_5 = _font("bi", int(46 * scale))
    jb_txt = "JETBUS"
    b = f_jb.getbbox(jb_txt)
    jb_w = b[2] - b[0]
    b5 = f_5.getbbox("5")
    w5 = b5[2] - b5[0]
    total_w = jb_w + int(8 * scale) + w5
    x0 = cx - total_w // 2
    draw.text((x0 + jb_w // 2, cy + int(2 * scale)), jb_txt, font=f_jb, fill=CREAM, anchor="mm")
    draw.text((x0 + jb_w + int(8 * scale) + w5 // 2, cy), "5", font=f_5, fill=GOLD_LIGHT, anchor="mm")


def _cleanup_front_rear_jb5sg(base: Image.Image) -> None:
    """Fill jagged wireframe holes on JB5SG-01 front bumper & rear trunk with smooth green & clean OEM trim."""
    arr = np.array(base, dtype=np.uint8)
    # 1. Close tiny/medium black wireframe holes inside FRONT bumper (y=402..565, x=22..454)
    #    and REAR body panel (y=58..525, x=502..884) using local body mask closing
    for (y0, y1, x0, x1), iter_close in (
        ((402, 568, 20, 456), 9),   # front bumper below windshield
        ((200, 526, 502, 886), 11),  # rear trunk & cowl below rear glass
        ((58, 100, 502, 886), 7),    # rear header above rear glass
    ):
        patch = arr[y0:y1, x0:x1]
        is_green = (patch[..., 1] > patch[..., 0] + 8) & (patch[..., 1] > 18)
        closed = ndimage.binary_closing(is_green, iterations=iter_close)
        fill_holes = closed & (~is_green)
        # Use smooth local green matching the vertical sheen
        shade_y = np.linspace(1.04, 0.80, y1 - y0, dtype=np.float32)[:, None]
        bg = np.clip(np.array(JB5_V1_GREEN, dtype=np.float32)[None, None, :] * shade_y[..., None], 0, 255).astype(np.uint8)
        bg = np.broadcast_to(bg, patch.shape)
        patch[fill_holes] = bg[fill_holes]
        arr[y0:y1, x0:x1] = patch

    base.paste(Image.fromarray(arr, "RGB"), (0, 0))
    d = ImageDraw.Draw(base)

    # 2. Clean Jetbus 5 FRONT fascia: dark grille, chrome upper smile bar, sleek headlight housings & DRLs
    # Upper dark visor / headlight mask
    d.polygon([(34, 434), (168, 456), (308, 456), (442, 434), (442, 444), (308, 466), (168, 466), (34, 444)], fill=(16, 18, 22))
    # Chrome Jetbus 5 smile garnish bar
    d.line([(40, 448), (168, 470), (308, 470), (436, 448)], fill=(208, 214, 222), width=3)
    # Left & Right headlight housings with crisp DRL eyebrow seated INSIDE
    for pts, drl in (
        ([(34, 458), (144, 480), (140, 514), (42, 496)], [(44, 468), (136, 486)]),
        ([(442, 458), (332, 480), (336, 514), (434, 496)], [(432, 468), (340, 486)]),
    ):
        d.polygon(pts, fill=(14, 16, 20), outline=(92, 98, 108))
        d.line(drl, fill=(238, 244, 252), width=4)
    # Clean lower dark bumper intake trapezoid
    d.polygon([(142, 502), (334, 502), (350, 540), (126, 540)], fill=(14, 16, 20))
    d.line([(134, 506), (342, 506)], fill=(66, 72, 80), width=2)
    # Round fog lamps in lower corners
    for cx, cy in ((78, 526), (398, 526)):
        d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(16, 18, 22), outline=(140, 146, 154), width=2)
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(224, 228, 236))

    # 3. Clean Jetbus 5 REAR fascia: sleek horizontal louver grille, silver garnish, inset vertical LED taillights
    # Subtle silver upper beltline bar below rear window
    d.line([(534, 226), (850, 226)], fill=(208, 214, 222), width=3)
    # Clean dark recessed rear engine louver grille (centered, crisp slats)
    gx0, gy0, gx1, gy1 = 568, 248, 816, 336
    d.rounded_rectangle([gx0, gy0, gx1, gy1], radius=10, fill=(16, 20, 22), outline=(44, 52, 48), width=2)
    for sy in range(gy0 + 11, gy1 - 6, 11):
        d.line([(gx0 + 12, sy), (gx1 - 12, sy)], fill=(34, 42, 38), width=3)
    # Recessed license plate pocket below logo
    d.rounded_rectangle([656, 466, 728, 492], radius=5, fill=(16, 18, 22), outline=(80, 86, 94), width=2)
    # Inset vertical rounded red LED taillights inside clean dark bezels
    for tx0, tx1 in ((510, 540), (844, 874)):
        d.rounded_rectangle([tx0, 342, tx1, 456], radius=12, fill=(14, 16, 20), outline=(60, 66, 74), width=2)
        cx_t = (tx0 + tx1) // 2
        d.rounded_rectangle([cx_t - 5, 354, cx_t + 5, 444], radius=5, fill=(214, 30, 38))
        d.line([(cx_t, 360), (cx_t, 438)], fill=(255, 110, 110), width=2)


def build_jb5_single_glass(decals: dict[str, Image.Image]) -> Path:
    """JB5SG-01 — The Fight (jb5_v1 British Racing Green × Champagne Gold)."""
    base, body_mask, _ = _paint_from_wireframe(
        BP_DIR / "JB5_SingleGlass_UV.jpg",
        body_rgb=JB5_V1_GREEN,
        side_bands=((962, 1268), (1712, 2018)),
        glass_bands=((72, 402), (812, 962), (1558, 1712)),
        wheel_box=(930, 32, 1176, 276),
    )

    _paint_alcoa_wheel(base, 1053, 154, 112)

    # Clean understated double beltline right below windows (exact jb5_v1 aesthetic)
    _apply_beltlines(base, body_mask, [
        (58, 1580, 974, 7),
        (430, 1965, 1722, 7),
    ])

    # Rebuild crisp clean front bumper/headlights & rear trunk/louvers/taillights
    _cleanup_front_rear_jb5sg(base)

    # Crisp chrome baggage handles on side flanks
    ld = ImageDraw.Draw(base)
    for hx, hy in ((848, 1188), (1094, 1188), (1340, 1188), (674, 1938), (920, 1938)):
        ld.rounded_rectangle([hx - 18, hy - 8, hx + 18, hy + 8], radius=6, fill=(210, 216, 224), outline=(42, 46, 52), width=2)
        ld.line([(hx - 11, hy), (hx + 11, hy)], fill=(96, 102, 112), width=2)

    ov = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # Front single windshield — crisp vector 'JETBUS 5' (no garbled subtext!)
    _draw_jb5_badge(d, 238, 116, scale=1.08)
    d.text((238, 154), "SINGLE GLASS", font=_font("bold", 15), fill=GOLD, anchor="mm")
    d.line([(84, 170), (392, 170)], fill=GOLD, width=2)
    d.text((238, 232), "THE FIGHT", font=_font("serif", 48), fill=GOLD_LIGHT, anchor="mm")
    d.text((238, 368), "PO RACHMAN 7X TRANSPORTATION", font=_font("bold", 15), fill=CREAM, anchor="mm")

    # Rear glass lyric quote (A7X)
    d.text((692, 128), '"Try to run away,', font=_font("serif_it", 19), fill=CREAM, anchor="mm")
    d.text((692, 154), 'I\'m not gonna stop." — A7X', font=_font("serif_it", 18), fill=GOLD_LIGHT, anchor="mm")

    # Rear body real fleet logo (centered neatly between inset taillights & above license pocket!)
    _paste_fit(ov, decals["rachman_logo"], (562, 366, 822, 424))
    d.text((692, 444), "JB5SG-01  •  0812-7707-0601", font=_font("bold", 15), fill=GOLD_LIGHT, anchor="mm")

    # Upper side (right flank — front on right) — exact jb5_v1 layout
    _paste_fit(ov, decals["wing"], (108, 832, 232, 898))
    _draw_jb5_badge(d, 588, 845, scale=0.82)
    _paste_fit(ov, decals["gank"], (505, 896, 680, 942))
    _paste_fit(ov, decals["luxury"], (845, 822, 1345, 876))
    _paste_fit(ov, decals["icons"], (1505, 894, 1705, 942))
    _paste_fit(ov, decals["rachman_logo"], (1020, 996, 1570, 1080))
    d.text((1295, 1098), "JB5SG-01  •  0812-7707-0601", font=_font("bold", 15), fill=GOLD, anchor="mm")
    d.text((1040, 1236), "SINGLE GLASS", font=_font("bi", 24), fill=GOLD_LIGHT, anchor="mm")

    # Lower side (left flank — front on left) — mirrored layout matching jb5_v1
    _paste_fit(ov, decals["wing"], (1780, 1580, 1904, 1646))
    _draw_jb5_badge(d, 1428, 1593, scale=0.82)
    _paste_fit(ov, decals["gank"], (1340, 1644, 1515, 1690))
    _paste_fit(ov, decals["luxury"], (675, 1570, 1175, 1624))
    _paste_fit(ov, decals["icons"], (315, 1642, 515, 1690))
    _paste_fit(ov, decals["rachman_logo"], (450, 1744, 1000, 1828))
    d.text((725, 1846), "JB5SG-01  •  0812-7707-0601", font=_font("bold", 15), fill=GOLD, anchor="mm")
    d.text((980, 1984), "SINGLE GLASS", font=_font("bi", 24), fill=GOLD_LIGHT, anchor="mm")

    base.paste(ov, (0, 0), ov)
    OUT_JB5SG.parent.mkdir(parents=True, exist_ok=True)
    base.save(OUT_JB5SG, "PNG")
    return OUT_JB5SG


def main() -> None:
    decals = _load_fleet_decals()
    p1 = build_medium_bus(decals)
    p2 = build_jb5_single_glass(decals)
    print(f"[OK] {p1}")
    print(f"[OK] {p2}")


if __name__ == "__main__":
    main()
