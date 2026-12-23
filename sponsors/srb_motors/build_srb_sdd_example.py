#!/usr/bin/env python3
"""
Build PO Rachman 7X x SRB Motors Bekasi (Jetbus 5 SDD V1 & V2)
Preserves each unit's original A7X windshield nickname, rear A7X quote,
hotline, unit badge, 3D body shading, and symmetrical pure-black wheel arches.
"""

from __future__ import annotations

import os
import sys
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

ROOT_DIR = Path("/home/darellrangga/Pictures/Livery/Rachman7X_Livery_CLI_Tool")
sys.path.insert(0, str(ROOT_DIR))

import generate_livery as gl

SRB_DIR = ROOT_DIR / "sponsors" / "srb_motors"
OUT_DIR = ROOT_DIR / "output" / "03_Jetbus5_SDD_DoubleDecker_SRB_Motors"


def _draw_rounded_pill(
    draw: ImageDraw.ImageDraw,
    cx: int,
    cy: int,
    text: str,
    font: ImageFont.FreeTypeFont,
    bg: tuple[int, int, int, int],
    fg: tuple[int, int, int, int],
    pad_x: int = 16,
    pad_y: int = 6,
) -> None:
    b = font.getbbox(text)
    tw, th = b[2] - b[0], b[3] - b[1]
    x0 = cx - tw // 2 - pad_x
    y0 = cy - th // 2 - pad_y
    x1 = cx + tw // 2 + pad_x
    y1 = cy + th // 2 + pad_y
    draw.rounded_rectangle([x0, y0, x1, y1], radius=(y1 - y0) // 2, fill=bg)
    draw.text((cx, cy - b[1] // 2 + 1), text, font=font, fill=fg, anchor="mm")


def _paste_rgba_fit(canvas: Image.Image, asset_path: Path, box: tuple[int, int, int, int], mirror: bool = False) -> None:
    x0, y0, x1, y1 = box
    im = Image.open(asset_path).convert("RGBA")
    if mirror:
        im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    bw, bh = x1 - x0, y1 - y0
    scale = min(bw / im.width, bh / im.height)
    nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    px = x0 + (bw - nw) // 2
    py = y0 + (bh - nh) // 2
    canvas.paste(im, (px, py), im)


def _paint_side_halfwrap(
    base_rgb: Image.Image,
    base_arr: np.ndarray,
    y_top: int,
    rear_on_left: bool,
    f_bold: str,
    f_med: str,
) -> None:
    """Paint SRB Motors Split Half-Wrap onto one SDD side panel with 3D shading & exact UV bounds."""
    is_upper = y_top < 1000
    ug0, ug1 = (784, 916) if is_upper else (1521, 1654)
    by0, by1 = (934, 1286) if is_upper else (1670, 2020)

    overlay = Image.new("RGBA", base_rgb.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    # 1. Rear 60% campaign dark wrap polygon + diagonal slash stripes (strictly inside UV edges x=74..1982)
    if rear_on_left:
        wrap_poly = [(74, by0), (915, by0), (1185, by1), (74, by1)]
        slash_gold = [(905, by0), (918, by0), (1188, by1), (1175, by1)]
        slash_white = [(918, by0), (936, by0), (1206, by1), (1188, by1)]
        slash_blue = [(936, by0), (998, by0), (1268, by1), (1206, by1)]
        f_blue1 = [(1340, by0 + 185), (1375, by0 + 185), (1285, by1), (1250, by1)]
        f_white1 = [(1375, by0 + 185), (1389, by0 + 185), (1299, by1), (1285, by1)]
        f_blue2 = [(1460, by0 + 185), (1495, by0 + 185), (1405, by1), (1370, by1)]
        f_white2 = [(1495, by0 + 185), (1509, by0 + 185), (1419, by1), (1405, by1)]
        edge_blue = [(74, by0), (184, by0), (184, by1), (74, by1)]
        edge_white = [(184, by0), (194, by0), (194, by1), (184, by1)]
        edge_gold = [(194, by0), (202, by0), (202, by1), (194, by1)]
        # Cover the curved rear corner pillar cleanly below the roof rail (x=72..280, y=780..934)
        pillar_box = (72, 780, 280, by0)
        owv_box = (84, ug0, 612, ug1)
    else:
        wrap_poly = [(1130, by0), (1982, by0), (1982, by1), (860, by1)]
        slash_gold = [(1127, by0), (1140, by0), (870, by1), (857, by1)]
        slash_white = [(1109, by0), (1127, by0), (857, by1), (839, by1)]
        slash_blue = [(1047, by0), (1109, by0), (839, by1), (777, by1)]
        f_blue1 = [(670, by0 + 185), (705, by0 + 185), (795, by1), (760, by1)]
        f_white1 = [(656, by0 + 185), (670, by0 + 185), (760, by1), (746, by1)]
        f_blue2 = [(550, by0 + 185), (585, by0 + 185), (675, by1), (640, by1)]
        f_white2 = [(536, by0 + 185), (550, by0 + 185), (640, by1), (626, by1)]
        edge_blue = [(1872, by0), (1982, by0), (1982, by1), (1872, by1)]
        edge_white = [(1862, by0), (1872, by0), (1872, by1), (1862, by1)]
        edge_gold = [(1854, by0), (1862, by0), (1862, by1), (1854, by1)]
        pillar_box = (1770, 1517, 1984, by0)
        owv_box = (1438, ug0, 1966, ug1)

    wrap_bg = Image.new("RGBA", base_rgb.size, (0, 0, 0, 0))
    wd = ImageDraw.Draw(wrap_bg)
    wd.polygon(wrap_poly, fill=(16, 48, 114, 255))
    wd.polygon(slash_gold, fill=(214, 172, 68, 255))
    wd.polygon(slash_white, fill=(242, 246, 252, 255))
    wd.polygon(slash_blue, fill=(0, 116, 255, 255))
    for poly, col in ((f_blue1, (0, 116, 255, 245)), (f_white1, (242, 246, 252, 245)),
                      (f_blue2, (0, 116, 255, 245)), (f_white2, (242, 246, 252, 245))):
        wd.polygon(poly, fill=col)
    wd.polygon(edge_blue, fill=(0, 116, 255, 255))
    wd.polygon(edge_white, fill=(242, 246, 252, 255))
    wd.polygon(edge_gold, fill=(214, 172, 68, 255))

    # Paint rear upper-corner pillar in Electric Blue (matching the user's "Bagian Ini birukan saja"!)
    px0, py0, px1, py1 = pillar_box
    wd.rectangle([px0, py0, px1, py1], fill=(0, 116, 255, 255))

    # Modulate wrap_bg RGB by 3D body luminance from base_arr (keep high floor so blue stays vivid in-game)
    w_arr = np.array(wrap_bg, dtype=np.float32)
    b_lum = (0.299 * base_arr[..., 0] + 0.587 * base_arr[..., 1] + 0.114 * base_arr[..., 2]).astype(np.float32)
    body_ref_lum = float(np.median(b_lum[950:1010, 1000:1200]))
    body_ref_lum = max(22.0, body_ref_lum)
    shade = np.clip(b_lum / body_ref_lum, 0.68, 1.22)
    is_electric_blue = (w_arr[..., 2] > 200) & (w_arr[..., 0] < 20)
    shade = np.where(is_electric_blue, np.maximum(shade, 0.80), shade)
    glass_band = b_lum < 10
    shade[glass_band] = 0.88
    w_arr[..., :3] = np.clip(w_arr[..., :3] * shade[..., None], 0, 255)

    # Inside pillar_box: keep neutral black window rubber seal & exterior untouched; tint all green/burgundy pillar pixels
    p_mask = np.zeros(base_arr.shape[:2], dtype=bool)
    p_mask[py0:py1, px0:px1] = True
    rb_diff = np.abs(base_arr[..., 0].astype(np.int16) - base_arr[..., 2].astype(np.int16))
    gr_diff = np.abs(base_arr[..., 1].astype(np.int16) - base_arr[..., 0].astype(np.int16))
    is_neutral_black = (base_arr.max(axis=2) <= 14) & (rb_diff < 8) & (gr_diff < 8)
    pillar_body = p_mask & (~is_neutral_black)
    if pillar_body.any():
        p_ref = max(14.0, float(np.median(b_lum[pillar_body])))
        p_shade = np.clip(b_lum[pillar_body] / p_ref, 0.72, 1.18)
        raw_blue = np.array([0.0, 102.0, 230.0], dtype=np.float32)
        w_arr[pillar_body, :3] = np.clip(raw_blue[None, :] * p_shade[:, None], 0, 255)
    w_arr[p_mask & is_neutral_black, 3] = 0

    base_rgb.paste(Image.fromarray(w_arr.astype(np.uint8), "RGBA"), (0, 0), Image.fromarray(w_arr[..., 3].astype(np.uint8), "L"))

    # 2. One-way vision banner clipped strictly to exact 2 rear window panes
    ox0, oy0, ox1, oy1 = owv_box
    owv_layer = Image.new("RGBA", base_rgb.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(owv_layer)
    od.rectangle([ox0, oy0, ox1, oy1], fill=(12, 72, 172, 255))
    od.rectangle([ox0, oy1 - 22, ox1, oy1], fill=(8, 38, 98, 255))
    od.line([(ox0, oy0 + 1), (ox1, oy0 + 1)], fill=(214, 172, 68, 255), width=2)
    od.line([(ox0, oy1 - 22), (ox1, oy1 - 22)], fill=(214, 172, 68, 255), width=2)

    f_owv_h = ImageFont.truetype(f_bold, 15)
    f_owv_s = ImageFont.truetype(f_med, 10)
    f_owv_b = ImageFont.truetype(f_med, 9)

    if rear_on_left:
        _paste_rgba_fit(owv_layer, SRB_DIR / "logos" / "srb_logo_trans.png", (165, oy0 + 8, 265, oy1 - 26))
        tcx = 484
        od.text((tcx, oy0 + 34), "RACHMAN 7X  ×  SRB MOTORS", font=f_owv_h, fill=(255, 255, 255, 255), anchor="mm")
        od.text((tcx, oy0 + 58), "OFFICIAL SPONSOR  •  DEALER BEKASI", font=f_owv_s, fill=(224, 234, 250, 255), anchor="mm")
        od.text((tcx, oy1 - 11), "LIMITED EDITION  •  #7xGank  •  @srb.motors", font=f_owv_b, fill=(235, 242, 255, 255), anchor="mm")
    else:
        _paste_rgba_fit(owv_layer, SRB_DIR / "logos" / "srb_logo_trans.png", (1785, oy0 + 8, 1885, oy1 - 26))
        tcx = 1566
        od.text((tcx, oy0 + 34), "RACHMAN 7X  ×  SRB MOTORS", font=f_owv_h, fill=(255, 255, 255, 255), anchor="mm")
        od.text((tcx, oy0 + 58), "OFFICIAL SPONSOR  •  DEALER BEKASI", font=f_owv_s, fill=(224, 234, 250, 255), anchor="mm")
        od.text((tcx, oy1 - 11), "LIMITED EDITION  •  #7xGank  •  @srb.motors", font=f_owv_b, fill=(235, 242, 255, 255), anchor="mm")

    owv_arr = np.array(owv_layer, dtype=np.uint8)
    g_lum = b_lum
    # Glass pixels inside rubber seal (exclude green/burgundy outer body & black rubber seal)
    g_chroma = np.abs(base_arr[..., 1].astype(np.int16) - base_arr[..., 0].astype(np.int16))
    glass_region = np.zeros(base_arr.shape[:2], dtype=bool)
    glass_region[oy0:oy1 + 1, ox0:ox1 + 1] = True
    cand = glass_region & (g_chroma < 12) & (g_lum > 18)
    lbl, _ = ndimage.label(cand)
    seeds = [(oy0 + 16, 130), (oy0 + 40, 484)] if is_upper else [(oy0 + 16, 1920), (oy0 + 40, 1566)]
    keep_ids = {lbl[sy, sx] for sy, sx in seeds if lbl[sy, sx] > 0}
    in_glass = ndimage.binary_fill_holes(np.isin(lbl, list(keep_ids)))
    ys_grad = np.linspace(1.03, 0.90, oy1 - oy0 + 1, dtype=np.float32)[:, None, None]
    owv_arr[oy0:oy1 + 1, ox0:ox1 + 1, :3] = np.clip(
        owv_arr[oy0:oy1 + 1, ox0:ox1 + 1, :3].astype(np.float32) * ys_grad, 0, 255
    ).astype(np.uint8)
    owv_arr[~in_glass, 3] = 0
    base_rgb.paste(Image.fromarray(owv_arr, "RGBA"), (0, 0), Image.fromarray(owv_arr[..., 3], "L"))

    # 3. Rear campaign copy, SRB logo, motor cutout, and WhatsApp pill (strictly on solid body panels)
    f_edge = ImageFont.truetype(f_bold, 17)
    f_edge_sm = ImageFont.truetype(f_med, 10)
    f_pill = ImageFont.truetype(f_bold, 13)
    f_promo = ImageFont.truetype(f_bold, 15)
    f_promo_sm = ImageFont.truetype(f_med, 11)
    f_wa = ImageFont.truetype(f_bold, 13)

    if rear_on_left:
        d.text((130, by0 + 24), "SRB", font=f_edge, fill=(255, 255, 255, 255), anchor="mm")
        d.text((130, by0 + 42), "MOTORS", font=f_edge_sm, fill=(225, 235, 255, 255), anchor="mm")
        d.text((130, by0 + 56), "BEKASI", font=f_edge_sm, fill=(214, 172, 68, 255), anchor="mm")

        # Solid rear quarter panel (x=208..536, y=946..1130 — clear of lower-deck glass at x>=545)
        _paste_rgba_fit(overlay, SRB_DIR / "logos" / "srb_logo_trans.png", (208, by0 + 14, 344, by0 + 146))
        _paste_rgba_fit(overlay, SRB_DIR / "motors" / "honda-beat.webp", (346, by0 + 12, 536, by0 + 190), mirror=False)

        # Clean upper band above lower-deck glass (x=560..895, y=944..1008)
        _draw_rounded_pill(d, 725, by0 + 30, "WA 0897-8638-849", f_wa, (0, 116, 255, 255), (255, 255, 255, 255), 14, 6)
        d.text((725, by0 + 56), "@srb.motors • srb-motor.vercel.app", font=f_promo_sm, fill=(225, 235, 250, 255), anchor="mm")

        # Clean lower body panel ahead of tandem wheels (x=835..1075, y=1148..1238 — clear of handles & louvers)
        _draw_rounded_pill(d, 955, by0 + 228, "DP MULAI 500RB • COD", f_pill, (214, 172, 68, 255), (14, 18, 26, 255), 12, 5)
        d.text((955, by0 + 258), "STOP HABIS DI ONGKOS.", font=f_promo, fill=(255, 255, 255, 255), anchor="mm")
        d.text((955, by0 + 278), "KTP & KK • NGONTRAK ACC", font=f_promo_sm, fill=(210, 224, 244, 255), anchor="mm")
    else:
        d.text((1926, by0 + 24), "SRB", font=f_edge, fill=(255, 255, 255, 255), anchor="mm")
        d.text((1926, by0 + 42), "MOTORS", font=f_edge_sm, fill=(225, 235, 255, 255), anchor="mm")
        d.text((1926, by0 + 56), "BEKASI", font=f_edge_sm, fill=(214, 172, 68, 255), anchor="mm")

        # Solid rear quarter panel (x=1520..1848, y=1684..1860 — clear of lower-deck glass at x<=1510)
        _paste_rgba_fit(overlay, SRB_DIR / "motors" / "honda-beat.webp", (1520, by0 + 12, 1710, by0 + 190), mirror=True)
        _paste_rgba_fit(overlay, SRB_DIR / "logos" / "srb_logo_trans.png", (1712, by0 + 14, 1848, by0 + 146))

        # Clean upper band above lower-deck glass (x=1160..1495, y=1682..1744)
        _draw_rounded_pill(d, 1330, by0 + 30, "WA 0897-8638-849", f_wa, (0, 116, 255, 255), (255, 255, 255, 255), 14, 6)
        d.text((1330, by0 + 56), "@srb.motors • srb-motor.vercel.app", font=f_promo_sm, fill=(225, 235, 250, 255), anchor="mm")

        # Clean lower body panel ahead of tandem wheels (x=970..1210, y=1884..1972 — clear of handles & louvers)
        _draw_rounded_pill(d, 1090, by0 + 228, "DP MULAI 500RB • COD", f_pill, (214, 172, 68, 255), (14, 18, 26, 255), 12, 5)
        d.text((1090, by0 + 258), "STOP HABIS DI ONGKOS.", font=f_promo, fill=(255, 255, 255, 255), anchor="mm")
        d.text((1090, by0 + 278), "KTP & KK • NGONTRAK ACC", font=f_promo_sm, fill=(210, 224, 244, 255), anchor="mm")

    base_rgb.paste(overlay, (0, 0), overlay)


def _enforce_symmetrical_wheel_arches(out_arr: np.ndarray, base_arr: np.ndarray) -> None:
    """Restore pure-black semicircular wheel arches, mirroring the clean half on the middle tandem axle."""
    # Upper rear1 (x=370..585, center ~472): mirror left half onto right half to fix flat inner seam
    # Lower rear1 (x=1215..1425, center ~1320): mirror right half onto left half to fix flat inner seam
    arches = [
        (1176, 1292, 370, 585, "mirror_left"),
        (1176, 1292, 615, 825, None),
        (1176, 1292, 1515, 1755, None),
        (1912, 2026, 295, 525, None),
        (1912, 2026, 1215, 1425, "mirror_right"),
        (1912, 2026, 1465, 1685, None),
    ]
    for wy0, wy1, wx0, wx1, sym in arches:
        sub = base_arr[wy0:wy1, wx0:wx1].max(axis=2) <= 4
        lbl, n = ndimage.label(sub)
        if n == 0:
            continue
        sizes = ndimage.sum(sub, lbl, range(1, n + 1))
        arch_mask = lbl == (int(np.argmax(sizes)) + 1)
        if sym == "mirror_left":
            # Find true center of arch at bottom row
            xs = np.where(arch_mask[-4])[0]
            if len(xs):
                cx = int((xs.min() + xs.max()) // 2)
                # Actually left edge is clean; mirror [0..cx] -> [cx..]
                # Compute left-half radius from leftmost black pixel at bottom
                left_x = xs.min()
                # Find peak column (minimum y where arch_mask is True)
                py_min = np.where(arch_mask.any(axis=1))[0].min()
                peak_xs = np.where(arch_mask[py_min])[0]
                cx = int(peak_xs.mean())
                w_left = min(cx, arch_mask.shape[1] - cx)
                arch_mask[:, cx:cx + w_left] = arch_mask[:, cx - w_left:cx][:, ::-1]
        elif sym == "mirror_right":
            py_min = np.where(arch_mask.any(axis=1))[0].min()
            peak_xs = np.where(arch_mask[py_min])[0]
            cx = int(peak_xs.mean())
            w_right = min(cx, arch_mask.shape[1] - cx)
            arch_mask[:, cx - w_right:cx] = arch_mask[:, cx:cx + w_right][:, ::-1]
        out_arr[wy0:wy1, wx0:wx1][arch_mask] = 0


def apply_srb_sponsor(src_path: Path, dst_path: Path, fonts: dict) -> None:
    base_arr = np.array(Image.open(src_path).convert("RGB"))
    im = Image.fromarray(base_arr, "RGB")
    _paint_side_halfwrap(im, base_arr, 580, rear_on_left=True, f_bold=fonts["sans_bold"], f_med=fonts["sans_bold"])
    _paint_side_halfwrap(im, base_arr, 1342, rear_on_left=False, f_bold=fonts["sans_bold"], f_med=fonts["sans_bold"])
    out_arr = np.array(im, dtype=np.uint8)
    _enforce_symmetrical_wheel_arches(out_arr, base_arr)
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(out_arr, "RGB").save(dst_path, format="PNG", compress_level=4)


def main() -> None:
    fonts = {
        "serif": gl.resolve_font("serif"),
        "italic": gl.resolve_font("italic"),
        "sans_bold": gl.resolve_font("sans_bold"),
    }

    # Collect SDD-01..08 from output_master and SDD-09..10 from output
    sources: list[Path] = []
    for folder in (
        ROOT_DIR / "output_master" / "03_Jetbus5_SDD_DoubleDecker",
        ROOT_DIR / "output" / "03_Jetbus5_SDD_DoubleDecker",
    ):
        if folder.is_dir():
            sources.extend(sorted(folder.glob("SDD-*.png")))

    zip_path = ROOT_DIR / "Rachman7X_x_SRB_Motors_SDD_10_Armada.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_STORED) as zf:
        for src in sources:
            out_name = src.name.replace("_Solid.png", "_SRB_Motors_Solid.png")
            dst = OUT_DIR / out_name
            apply_srb_sponsor(src, dst, fonts)
            zf.write(dst, f"03_Jetbus5_SDD_DoubleDecker_SRB_Motors/{out_name}")
            print(f"[OK] {out_name}")
    print(f"[OK] Packaged {len(sources)} SDD SRB liveries -> {zip_path}")


if __name__ == "__main__":
    main()
