#!/usr/bin/env python3
"""Generate pixel-aligned 2048×2048 RGBA transparent layer pack for ArtCraft (PhotoCraft).

Built non-destructively on top of BAHAN/Bus 8 r25 SG.jpeg so the user can import
all PNGs as separate stacked layers in ArtCraft and freely toggle/replace any
element (color, glass, stripes, PO logo, luxury glass stickers, julukan/lyrics,
or optional Scania Griffin + #ScaniaTransJawa).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

BASE_DIR = Path(__file__).resolve().parent
UV_SRC = BASE_DIR.parent / "BAHAN" / "Bus 8 r25 SG.jpeg"
OUT_DIR = BASE_DIR / "output" / "ArtCraft_Layers_R25"

SRC_R25_MASTER = BASE_DIR / "output_master" / "04_Skylander_R25_Tronton" / "R25-01_Rachman7X_Dear_God_Reborn_AKAP_Solid.png"
GRIFFIN_R = BASE_DIR / "sponsors" / "scania" / "scania_griffin_right.png"
GRIFFIN_L = BASE_DIR / "sponsors" / "scania" / "scania_griffin_left.png"

W, H = 2048, 2048
GOLD = (228, 182, 76)
GOLD_LIGHT = (244, 214, 130)
CREAM = (246, 244, 238)
CRIMSON = (206, 26, 38)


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


def _empty() -> Image.Image:
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    wing = _extract_7x_wing()

    # 00: Locked original UV mentahan (upscaled cleanly to 2048×2048)
    uv_img = Image.open(UV_SRC).convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
    uv_img.save(OUT_DIR / "00_MENTAHAN_UV_LOCKED.png", "PNG")

    arr = np.array(uv_img, dtype=np.float32)
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b

    # Detect lavender/blue glass mask in wireframe and close internal grid lines completely!
    glass_raw = ((b - r > 26.0) & (b > 110.0)).astype(np.float32)
    glass_closed = ndimage.binary_closing(glass_raw > 0.5, iterations=6)
    glass_mask = ndimage.binary_fill_holes(ndimage.gaussian_filter(glass_closed.astype(np.float32), sigma=1.2) > 0.45)

    # 01: Base flat color layer (Bus 8 r25 SG.jpeg gray body is ~lum 85..115!)
    body_raw = (lum > 68.0) & (np.abs(b - r) < 28.0) & (~glass_mask)
    body_mask = ndimage.binary_closing(body_raw, iterations=5) & (~glass_mask)
    inv = ~body_mask & (~glass_mask)
    lbl, n_lbl = ndimage.label(inv)
    sizes = np.bincount(lbl.ravel())
    body_mask = body_mask | ((sizes < 320) & (np.arange(n_lbl + 1) > 0))[lbl]
    body_mask &= ~glass_mask

    l_body = _empty()
    b_arr = np.array(l_body)
    b_arr[body_mask] = (12, 54, 38, 255)  # Flat British Racing Green (swap easily in PhotoCraft!)
    l_body = Image.fromarray(b_arr, "RGBA")
    l_body.save(OUT_DIR / "01_WARNA_BODI_SOLID.png", "PNG")

    # 02: Smooth grid-free tinted glass layer (adjust layer opacity in PhotoCraft for semi-transparent export!)
    l_glass = _empty()
    g_arr = np.array(l_glass)
    g_arr[glass_mask] = (18, 22, 26, 255)
    l_glass = Image.fromarray(g_arr, "RGBA")
    l_glass.save(OUT_DIR / "02_KACA_SEMI_TRANSPARAN.png", "PNG")

    # 03: Racing stripe / garis curves layer (transparent RGBA)
    l_stripe = _empty()
    sd = ImageDraw.Draw(l_stripe)
    for flip, dy in ((False, 0), (True, 740)):
        def _p(x, y):
            return (2030 - x, y + dy) if flip else (x, y + dy)
        c1 = [_p(*p) for p in _cubic_bezier((34, 1110), (540, 1080), (1080, 1165), (1700, 1225))]
        c2 = [_p(*p) for p in _cubic_bezier((34, 1138), (560, 1108), (1100, 1192), (1660, 1245))]
        c3 = [_p(*p) for p in _cubic_bezier((34, 1094), (520, 1066), (1040, 1146), (1560, 1202))]
        _draw_tapered(sd, c1, 20, 28, 3, (*GOLD, 255))
        _draw_tapered(sd, c2, 9, 14, 2, (*CREAM, 255))
        _draw_tapered(sd, c3, 4, 6, 1, (*CRIMSON, 255))
    # Rear cowl V-stripes (framed cleanly around RACHMAN 7X logo)
    _draw_tapered(sd, _cubic_bezier((498, 294), (516, 362), (552, 412), (594, 444)), 14, 18, 2, (*GOLD, 255))
    _draw_tapered(sd, _cubic_bezier((890, 294), (872, 362), (836, 412), (794, 444)), 14, 18, 2, (*GOLD, 255))
    l_stripe.save(OUT_DIR / "03_GARIS_STRIP.png", "PNG")

    # 04: PO Rachman 7X Logo & Name layer (transparent RGBA)
    l_logo = _empty()
    ld = ImageDraw.Draw(l_logo)
    # Upper side
    ld.text((1330, 1030), "RACHMAN 7X", font=_font("bold", 48), fill=(*GOLD_LIGHT, 255), anchor="mm")
    ld.text((1330, 1068), "TRANSPORTATION", font=_font("bold", 21), fill=(*CREAM, 255), anchor="mm")
    _paste_fit(l_logo, wing, (1485, 1002, 1605, 1076))
    # Lower side
    ld.text((710, 1770), "RACHMAN 7X", font=_font("bold", 48), fill=(*GOLD_LIGHT, 255), anchor="mm")
    ld.text((710, 1808), "TRANSPORTATION", font=_font("bold", 21), fill=(*CREAM, 255), anchor="mm")
    _paste_fit(l_logo, wing, (435, 1742, 555, 1816))
    # Rear cowl logo
    ld.text((695, 365), "RACHMAN 7X", font=_font("bold", 34), fill=(*GOLD_LIGHT, 255), anchor="mm")
    ld.text((695, 396), "TRANSPORTATION", font=_font("bold", 16), fill=(*CREAM, 255), anchor="mm")
    _paste_fit(l_logo, wing, (635, 410, 755, 476))
    l_logo.save(OUT_DIR / "04_LOGO_PO_RACHMAN7X.png", "PNG")

    # 05: Glass stickers layer ("LUXURY IN MOTION", "#7xGank", "SKYLANDER R25")
    l_glass_txt = _empty()
    gd = ImageDraw.Draw(l_glass_txt)
    for y_base, flip in ((0, False), (740, True)):
        def _cx(x):
            return 2030 - x if flip else x
        gd.text((_cx(1040), 855 + y_base), "LUXURY IN MOTION", font=_font("bold", 28), fill=(*CREAM, 255), anchor="mm")
        gd.text((_cx(1460), 926 + y_base), "#7xGank", font=_font("bi", 26), fill=(*CREAM, 255), anchor="mm")
        gd.text((_cx(490), 858 + y_base), "SKYLANDER R25", font=_font("bi", 22), fill=(*CREAM, 235), anchor="mm")
    l_glass_txt.save(OUT_DIR / "05_TEKS_KACA_LUXURY.png", "PNG")

    # 06: Editable Julukan & Rear A7X Lyric Quote layer
    l_julukan = _empty()
    jd = ImageDraw.Draw(l_julukan)
    jd.text((235, 118), "SKYLANDER R25", font=_font("bold", 22), fill=(*CREAM, 255), anchor="mm")
    jd.line([(92, 138), (378, 138)], fill=(*GOLD, 255), width=3)
    jd.text((235, 200), "DEAR GOD", font=_font("serif", 46), fill=(*GOLD_LIGHT, 255), anchor="mm")
    jd.text((695, 132), '"Dear God, the only thing I ask of you."', font=_font("serif_it", 19), fill=(*CREAM, 255), anchor="mm")
    jd.text((695, 158), "— A7X", font=_font("serif_it", 18), fill=(*GOLD_LIGHT, 255), anchor="mm")
    l_julukan.save(OUT_DIR / "06_JULUKAN_LIRIK.png", "PNG")

    # 07: Optional Scania Griffin + #ScaniaTransJawa overlay layer (toggle on/off!)
    l_scania = _empty()
    _paste_fit(l_scania, Image.open(GRIFFIN_R).convert("RGBA"), (36, 824, 368, 1252))
    _paste_fit(l_scania, Image.open(GRIFFIN_L).convert("RGBA"), (1662, 1564, 1994, 1992))
    sc_d = ImageDraw.Draw(l_scania)
    sc_d.text((733, 862), "#ScaniaTransJawa", font=_font("bi", 24), fill=(*CREAM, 255), anchor="mm")
    sc_d.text((733, 898), "SCANIA K450 CB", font=_font("bold", 17), fill=(*GOLD_LIGHT, 255), anchor="mm")
    sc_d.text((1312, 1598), "#ScaniaTransJawa", font=_font("bi", 24), fill=(*CREAM, 255), anchor="mm")
    sc_d.text((1312, 1634), "SCANIA K450 CB", font=_font("bold", 17), fill=(*GOLD_LIGHT, 255), anchor="mm")
    l_scania.save(OUT_DIR / "07_OPSIONAL_SCANIA_GRIFFIN.png", "PNG")

    # 99: Composite Preview showing all layers stacked together
    preview = uv_img.convert("RGBA")
    for layer in (l_body, l_glass, l_stripe, l_logo, l_glass_txt, l_julukan, l_scania):
        preview = Image.alpha_composite(preview, layer)
    preview.convert("RGB").save(OUT_DIR / "99_PREVIEW_GABUNGAN.png", "PNG")
    print(f"[OK] Saved 9 PNG files -> {OUT_DIR}")


if __name__ == "__main__":
    main()
