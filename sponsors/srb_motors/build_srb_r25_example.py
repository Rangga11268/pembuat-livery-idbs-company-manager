#!/usr/bin/env python3
"""Generate SRB Motors sponsored livery example on Skylander R25 Tronton (R25-01).

Keeps each unit's original A7X windshield nickname, rear A7X lyric quote,
hotline, and unit badge intact while applying the SRB Motors × Rachman 7X
co-branded Royal/Electric Blue rear wrap strictly on solid body panels.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

BASE_DIR = Path(__file__).resolve().parents[2]
SRB_DIR = Path(__file__).resolve().parent
MASTER_R25_DIR = BASE_DIR / "output_master" / "04_Skylander_R25_Tronton"
NEW_R25_DIR = BASE_DIR / "output" / "04_Skylander_R25_Tronton"
OUT_DIR = BASE_DIR / "output" / "04_Skylander_R25_Tronton_SRB_Motors"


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
    px = x0 + (tw - nw) // 2
    py = y0 + (th - nh) // 2
    canvas.paste(im, (px, py), im)


def _draw_rounded_pill(
    draw: ImageDraw.ImageDraw,
    cx: int,
    cy: int,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill_rgba: tuple[int, int, int, int],
    text_rgba: tuple[int, int, int, int],
    pad_x: int = 12,
    pad_y: int = 5,
) -> None:
    tb = draw.textbbox((0, 0), text, font=font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    rx0, ry0 = cx - tw // 2 - pad_x, cy - th // 2 - pad_y
    rx1, ry1 = cx + tw // 2 + pad_x, cy + th // 2 + pad_y
    draw.rounded_rectangle([rx0, ry0, rx1, ry1], radius=(ry1 - ry0) // 2, fill=fill_rgba)
    draw.text((cx, cy), text, font=font, fill=text_rgba, anchor="mm")


def _paint_r25_side_wrap(base_rgb: Image.Image, is_upper: bool, f_bold: str, f_med: str) -> None:
    """Paint rear Royal/Electric Blue wrap, One-Way Vision window, and solid-panel SRB promo."""
    base_arr = np.array(base_rgb, dtype=np.float32)
    rear_on_left = is_upper

    # Beltline y and lower skirt y
    by0, by1 = (986, 1272) if is_upper else (1725, 2008)

    overlay = Image.new("RGBA", base_rgb.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    # 1. Rear wrap polygon + diagonal slash + bright Electric Blue corner (stay cleanly below gold beltline)
    if rear_on_left:
        wrap_poly = [(34, 924), (220, by0), (960, by0), (1125, by1), (34, by1)]
        slash_gold = [(952, by0), (964, by0), (1129, by1), (1117, by1)]
        slash_white = [(964, by0), (980, by0), (1145, by1), (1129, by1)]
        slash_blue = [(980, by0), (1034, by0), (1199, by1), (1145, by1)]
        edge_blue = [(34, 924), (186, 978), (186, by1), (34, by1)]
        edge_white = [(186, 978), (196, 982), (196, by1), (186, by1)]
        edge_gold = [(196, 982), (204, 985), (204, by1), (196, by1)]
        owv_box = (66, 818, 386, 962)
        owv_keep_x = [(66, 224), (236, 384)]  # 2 adjacent rear panes (zero belang)
    else:
        wrap_poly = [(1155, by0), (1815, by0), (1995, 1664), (1995, by1), (1092, by1)]
        slash_gold = [(1151, by0), (1163, by0), (1100, by1), (1088, by1)]
        slash_white = [(1135, by0), (1151, by0), (1088, by1), (1072, by1)]
        slash_blue = [(1081, by0), (1135, by0), (1072, by1), (1018, by1)]
        edge_blue = [(1848, 1716), (1995, 1664), (1995, by1), (1848, by1)]
        edge_white = [(1838, 1720), (1848, 1716), (1848, by1), (1838, by1)]
        edge_gold = [(1830, 1723), (1838, 1720), (1838, by1), (1830, by1)]
        owv_box = (1648, 1564, 1962, 1702)
        owv_keep_x = [(1650, 1790), (1804, 1962)]  # 2 adjacent rear panes (zero belang)

    wrap_bg = Image.new("RGBA", base_rgb.size, (0, 0, 0, 0))
    wd = ImageDraw.Draw(wrap_bg)
    wd.polygon(wrap_poly, fill=(16, 48, 114, 255))
    wd.polygon(slash_gold, fill=(214, 172, 68, 255))
    wd.polygon(slash_white, fill=(242, 246, 252, 255))
    wd.polygon(slash_blue, fill=(0, 116, 255, 255))
    wd.polygon(edge_blue, fill=(0, 116, 255, 255))
    wd.polygon(edge_white, fill=(242, 246, 252, 255))
    wd.polygon(edge_gold, fill=(214, 172, 68, 255))

    # Modulate wrap_bg RGB by 3D body luminance (preserve high floor so blue stays vivid in-game)
    w_arr = np.array(wrap_bg, dtype=np.float32)
    b_lum = (0.299 * base_arr[..., 0] + 0.587 * base_arr[..., 1] + 0.114 * base_arr[..., 2]).astype(np.float32)
    body_ref_lum = float(np.median(b_lum[1000:1060, 1000:1200]))
    body_ref_lum = max(22.0, body_ref_lum)
    shade = np.clip(b_lum / body_ref_lum, 0.68, 1.22)
    is_electric_blue = (w_arr[..., 2] > 200) & (w_arr[..., 0] < 20)
    shade = np.where(is_electric_blue, np.maximum(shade, 0.82), shade)
    w_arr[..., :3] = np.clip(w_arr[..., :3] * shade[..., None], 0, 255)

    # Preserve pure-black wheel-arch cutouts and bright chrome baggage door handles
    wheel_band = np.zeros(base_arr.shape[:2], dtype=bool)
    if is_upper:
        wheel_band[1130:1280, 380:820] = True
    else:
        wheel_band[1865:2015, 1215:1655] = True
    is_wheel_black = wheel_band & (b_lum < 10)
    w_arr[is_wheel_black, 3] = 0
    is_chrome_handle = (b_lum > 115) & (np.abs(base_arr[..., 0] - base_arr[..., 2]) < 15)
    w_arr[is_chrome_handle, 3] = 0

    base_rgb.paste(Image.fromarray(w_arr.astype(np.uint8), "RGBA"), (0, 0), Image.fromarray(w_arr[..., 3].astype(np.uint8), "L"))

    # 2. One-Way Vision window panes (strictly clipped to glass inside black rubber seals)
    ox0, oy0, ox1, oy1 = owv_box
    owv_layer = Image.new("RGBA", base_rgb.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(owv_layer)
    for kx0, kx1 in owv_keep_x:
        od.rectangle([kx0, oy0, kx1, oy1], fill=(12, 72, 172, 255))
        od.rectangle([kx0, oy1 - 24, kx1, oy1], fill=(8, 38, 98, 255))
        od.line([(kx0, oy0 + 1), (kx1, oy0 + 1)], fill=(214, 172, 68, 255), width=2)
        od.line([(kx0, oy1 - 24), (kx1, oy1 - 24)], fill=(214, 172, 68, 255), width=2)

    f_owv_h = ImageFont.truetype(f_bold, 13)
    f_owv_s = ImageFont.truetype(f_med, 9)
    f_owv_b = ImageFont.truetype(f_med, 8)

    if rear_on_left:
        _paste_rgba_fit(owv_layer, SRB_DIR / "logos" / "srb_logo_trans.png", (96, oy0 + 14, 206, oy1 - 30))
        tcx = 310
        od.text((tcx, oy0 + 32), "RACHMAN 7X", font=f_owv_h, fill=(255, 255, 255, 255), anchor="mm")
        od.text((tcx, oy0 + 50), "× SRB MOTORS", font=f_owv_h, fill=(130, 200, 255, 255), anchor="mm")
        od.text((tcx, oy0 + 72), "OFFICIAL SPONSOR", font=f_owv_s, fill=(224, 234, 250, 255), anchor="mm")
        od.text((tcx, oy0 + 86), "DEALER BEKASI", font=f_owv_s, fill=(214, 172, 68, 255), anchor="mm")
        od.text((tcx, oy1 - 12), "LIMITED • @srb.motors", font=f_owv_b, fill=(235, 242, 255, 255), anchor="mm")
    else:
        _paste_rgba_fit(owv_layer, SRB_DIR / "logos" / "srb_logo_trans.png", (1822, oy0 + 14, 1932, oy1 - 30))
        tcx = 1720
        od.text((tcx, oy0 + 32), "RACHMAN 7X", font=f_owv_h, fill=(255, 255, 255, 255), anchor="mm")
        od.text((tcx, oy0 + 50), "× SRB MOTORS", font=f_owv_h, fill=(130, 200, 255, 255), anchor="mm")
        od.text((tcx, oy0 + 72), "OFFICIAL SPONSOR", font=f_owv_s, fill=(224, 234, 250, 255), anchor="mm")
        od.text((tcx, oy0 + 86), "DEALER BEKASI", font=f_owv_s, fill=(214, 172, 68, 255), anchor="mm")
        od.text((tcx, oy1 - 12), "LIMITED • @srb.motors", font=f_owv_b, fill=(235, 242, 255, 255), anchor="mm")

    owv_arr = np.array(owv_layer, dtype=np.uint8)
    g_chroma = np.abs(base_arr[..., 1].astype(np.int16) - base_arr[..., 0].astype(np.int16))
    glass_region = np.zeros(base_arr.shape[:2], dtype=bool)
    for kx0, kx1 in owv_keep_x:
        glass_region[oy0:oy1 + 1, kx0:kx1 + 1] = True
    cand = glass_region & (g_chroma < 12) & (b_lum > 18)
    lbl, _ = ndimage.label(cand)
    seeds = [(oy0 + 20, kx0 + 25) for kx0, _ in owv_keep_x] + [(oy0 + 45, (kx0 + kx1) // 2) for kx0, kx1 in owv_keep_x]
    keep_ids = {lbl[sy, sx] for sy, sx in seeds if lbl[sy, sx] > 0}
    in_glass = ndimage.binary_fill_holes(np.isin(lbl, list(keep_ids)))
    ys_grad = np.linspace(1.03, 0.90, oy1 - oy0 + 1, dtype=np.float32)[:, None, None]
    owv_arr[oy0:oy1 + 1, ox0:ox1 + 1, :3] = np.clip(
        owv_arr[oy0:oy1 + 1, ox0:ox1 + 1, :3].astype(np.float32) * ys_grad, 0, 255
    ).astype(np.uint8)
    owv_arr[~in_glass, 3] = 0
    base_rgb.paste(Image.fromarray(owv_arr, "RGBA"), (0, 0), Image.fromarray(owv_arr[..., 3], "L"))

    # 3. Solid-panel campaign copy, SRB logo, Honda BeAT, and WA pill (zero handle/glass overlap)
    f_edge = ImageFont.truetype(f_bold, 17)
    f_edge_sm = ImageFont.truetype(f_med, 10)
    f_pill = ImageFont.truetype(f_bold, 13)
    f_promo = ImageFont.truetype(f_bold, 15)
    f_promo_sm = ImageFont.truetype(f_med, 11)
    f_wa = ImageFont.truetype(f_bold, 13)

    if rear_on_left:
        d.text((112, 955), "SRB", font=f_edge, fill=(255, 255, 255, 255), anchor="mm")
        d.text((112, 974), "MOTORS", font=f_edge_sm, fill=(225, 235, 255, 255), anchor="mm")
        d.text((112, 988), "BEKASI", font=f_edge_sm, fill=(214, 172, 68, 255), anchor="mm")

        # Solid panel behind wheel 1 (x=216..374, y=996..1142) + above wheel 1-2 (x=384..605, y=990..1130)
        _paste_rgba_fit(overlay, SRB_DIR / "logos" / "srb_logo_trans.png", (218, 998, 370, 1138))
        _paste_rgba_fit(overlay, SRB_DIR / "motors" / "honda-beat.webp", (386, 988, 608, 1132), mirror=False)

        # Solid panel above wheel 2 & Door 1 (clear of chrome handle at x=945, y=1175)
        _draw_rounded_pill(d, 740, 1022, "WA 0897-8638-849", f_wa, (0, 116, 255, 255), (255, 255, 255, 255), 14, 6)
        d.text((740, 1048), "@srb.motors • srb-motor.vercel.app", font=f_promo_sm, fill=(225, 235, 250, 255), anchor="mm")

        _draw_rounded_pill(d, 935, 1102, "DP MULAI 500RB • COD", f_pill, (214, 172, 68, 255), (14, 18, 26, 255), 12, 5)
        d.text((935, 1132), "STOP HABIS DI ONGKOS.", font=f_promo, fill=(255, 255, 255, 255), anchor="mm")
        d.text((935, 1152), "KTP & KK • NGONTRAK ACC", font=f_promo_sm, fill=(210, 224, 244, 255), anchor="mm")
    else:
        d.text((1918, 1694), "SRB", font=f_edge, fill=(255, 255, 255, 255), anchor="mm")
        d.text((1918, 1713), "MOTORS", font=f_edge_sm, fill=(225, 235, 255, 255), anchor="mm")
        d.text((1918, 1727), "BEKASI", font=f_edge_sm, fill=(214, 172, 68, 255), anchor="mm")

        # Solid panel above tandem wheels & behind rear wheel (x=1425..1815, y=1730..1872)
        _paste_rgba_fit(overlay, SRB_DIR / "motors" / "honda-beat.webp", (1425, 1728, 1646, 1872), mirror=True)
        _paste_rgba_fit(overlay, SRB_DIR / "logos" / "srb_logo_trans.png", (1662, 1736, 1814, 1876))

        # Solid panel above front tandem wheel (x=1205..1420, y=1734..1872) — clear of passenger door x=1085..1195
        _draw_rounded_pill(d, 1312, 1762, "WA 0897-8638-849", f_wa, (0, 116, 255, 255), (255, 255, 255, 255), 14, 6)
        d.text((1312, 1788), "@srb.motors • srb-motor.vercel.app", font=f_promo_sm, fill=(225, 235, 250, 255), anchor="mm")

        _draw_rounded_pill(d, 1312, 1824, "DP MULAI 500RB • COD", f_pill, (214, 172, 68, 255), (14, 18, 26, 255), 12, 5)
        d.text((1312, 1850), "STOP HABIS DI ONGKOS.", font=f_promo, fill=(255, 255, 255, 255), anchor="mm")
        d.text((1312, 1868), "KTP & KK • NGONTRAK ACC", font=f_promo_sm, fill=(210, 224, 244, 255), anchor="mm")

    base_rgb.paste(overlay, (0, 0), overlay)


def build_unit(src_path: Path, dst_path: Path, f_bold: str, f_med: str) -> None:
    im = Image.open(src_path).convert("RGB")
    _paint_r25_side_wrap(im, is_upper=True, f_bold=f_bold, f_med=f_med)
    _paint_r25_side_wrap(im, is_upper=False, f_bold=f_bold, f_med=f_med)
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    im.save(dst_path, "PNG")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build SRB Motors × Rachman 7X Skylander R25 Tronton liveries")
    parser.add_argument("--all", action="store_true", help="Build all 17 R25 units instead of just R25-01 example")
    args = parser.parse_args()

    f_bold = _find_font(bold=True)
    f_med = _find_font(bold=False)

    sources = sorted(MASTER_R25_DIR.glob("R25-*.png")) + sorted(NEW_R25_DIR.glob("R25-*.png"))
    if not args.all:
        sources = [p for p in sources if p.name.startswith("R25-01_")]

    for src in sources:
        out_name = src.name.replace("_Solid.png", "_SRB_Motors_Solid.png")
        dst = OUT_DIR / out_name
        build_unit(src, dst, f_bold, f_med)
        print(f"[OK] {out_name}")


if __name__ == "__main__":
    main()
