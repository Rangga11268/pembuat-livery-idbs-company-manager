#!/usr/bin/env python3
"""Generate PO Rachman 7X × SCANIA K450 CB (R25-11 'Strength of the World').

Uses R25-11 (r25_v1 base) so R25-01 'Dear God' stays reserved for Special Edition.
Features smooth, tapered Bezier racing curves (Crimson Red + Pure White + Gold hairline)
echoing authentic Indonesian karoseri Scania K450 CB flagship liveries.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent
SRC_R25 = BASE_DIR / "output_master" / "04_Skylander_R25_Tronton" / "R25-11_Rachman7X_Strength_of_the_World_Reborn_AKAP_Solid.png"
GRIFFIN_R = BASE_DIR / "sponsors" / "scania" / "scania_griffin_right.png"
GRIFFIN_L = BASE_DIR / "sponsors" / "scania" / "scania_griffin_left.png"
OUT_DIR = BASE_DIR / "output" / "04_Skylander_R25_Tronton_Chassis_Collab"
OUT_FILE = OUT_DIR / "R25-11_Strength_of_the_World_x_SCANIA_K450CB.png"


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


def _body_mask(arr: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    mask = (g - r > 6.0) & (g - b > 4.0) & (lum > 10.0) & (lum < 145.0)
    return mask, lum


def _recolor_obsidian(arr: np.ndarray, mask: np.ndarray, lum: np.ndarray) -> np.ndarray:
    out = arr.copy()
    ref = max(24.0, float(np.median(lum[mask])))
    shade = np.clip(((lum / ref) - 1.0) * 0.85 + 1.0, 0.50, 1.25)
    out[mask] = np.clip(shade[mask, None] * np.array([18.0, 20.0, 24.0], dtype=np.float32)[None, :], 0, 255)
    return out


def _cubic_bezier(p0, p1, p2, p3, n: int = 80) -> list[tuple[float, float]]:
    t = np.linspace(0.0, 1.0, n)
    return [
        (
            (1 - u) ** 3 * p0[0] + 3 * (1 - u) ** 2 * u * p1[0] + 3 * (1 - u) * u**2 * p2[0] + u**3 * p3[0],
            (1 - u) ** 3 * p0[1] + 3 * (1 - u) ** 2 * u * p1[1] + 3 * (1 - u) * u**2 * p2[1] + u**3 * p3[1],
        )
        for u in t
    ]


def _draw_tapered_curve(
    draw: ImageDraw.ImageDraw,
    pts: list[tuple[float, float]],
    w_start: float,
    w_mid: float,
    w_end: float,
    fill: tuple[int, int, int, int],
) -> None:
    """Draw a smooth, variable-width aerodynamic ribbon along a curve."""
    n = len(pts)
    upper: list[tuple[float, float]] = []
    lower: list[tuple[float, float]] = []
    for i in range(n):
        u = i / max(1, n - 1)
        # Quadratic interpolation of thickness: w_start -> w_mid -> w_end
        half_w = 0.5 * ((1 - u) ** 2 * w_start + 2 * (1 - u) * u * w_mid + u**2 * w_end)
        p_prev = pts[max(0, i - 1)]
        p_next = pts[min(n - 1, i + 1)]
        dx, dy = p_next[0] - p_prev[0], p_next[1] - p_prev[1]
        length = float(np.hypot(dx, dy)) or 1.0
        nx, ny = -dy / length, dx / length
        upper.append((pts[i][0] + nx * half_w, pts[i][1] + ny * half_w))
        lower.append((pts[i][0] - nx * half_w, pts[i][1] - ny * half_w))
    draw.polygon(upper + list(reversed(lower)), fill=fill)


def _mirror_pts(pts: list[tuple[float, float]], x_sum: float = 2030.0, y_shift: float = 740.0) -> list[tuple[float, float]]:
    return [(x_sum - x, y + y_shift) for x, y in pts]


def _paste_fit(canvas: Image.Image, path: Path, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    im = Image.open(path).convert("RGBA")
    tw, th = max(1, x1 - x0), max(1, y1 - y0)
    scale = min(tw / im.width, th / im.height)
    nw, nh = max(1, int(round(im.width * scale))), max(1, int(round(im.height * scale)))
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas.paste(im, (x0 + (tw - nw) // 2, y0 + (th - nh) // 2), im)


def _apply_masked_overlay(base: Image.Image, ov: Image.Image, mask: np.ndarray, lum: np.ndarray, min_shade: float = 0.84) -> None:
    o_arr = np.array(ov, dtype=np.float32)
    ref = max(24.0, float(np.median(lum[mask])))
    shade = np.clip(lum / ref, min_shade, 1.15)
    o_arr[..., :3] = np.clip(o_arr[..., :3] * shade[..., None], 0, 255)
    o_arr[~mask, 3] = 0
    base.paste(Image.fromarray(o_arr.astype(np.uint8), "RGBA"), (0, 0), Image.fromarray(o_arr[..., 3].astype(np.uint8), "L"))


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    src = Image.open(SRC_R25).convert("RGB")
    arr = np.array(src, dtype=np.float32)
    mask, lum = _body_mask(arr)

    # 1. Gloss Jet Black / Deep Obsidian base
    base = Image.fromarray(_recolor_obsidian(arr, mask, lum).astype(np.uint8), "RGB")

    # 2. Smooth, tapered karoseri-grade Bezier racing curves (Crimson + White + Gold hairline)
    gfx = Image.new("RGBA", base.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(gfx)
    crimson = (208, 22, 34, 255)
    white = (246, 248, 250, 255)
    gold = (232, 186, 72, 255)

    # Upper side anchor curves (smooth flow from behind the Griffin across the tandem wheels to front)
    c_main_u = _cubic_bezier((250, 1112), (560, 1082), (960, 1148), (1535, 1252))
    c_sub_u = _cubic_bezier((275, 1132), (595, 1106), (985, 1172), (1440, 1258))
    c_gold_u = _cubic_bezier((260, 1094), (545, 1064), (920, 1126), (1380, 1218))
    c_upper_u = _cubic_bezier((840, 1118), (1120, 1122), (1360, 1162), (1625, 1212))
    c_upper_w_u = _cubic_bezier((875, 1130), (1145, 1136), (1375, 1176), (1590, 1218))

    for pts_fn, mirror in ((lambda p: p, False), (_mirror_pts, True)):
        # Primary flowing Crimson swoosh (thick rear -> razor-sharp front tip)
        _draw_tapered_curve(gd, pts_fn(c_main_u), 24, 34, 2, crimson)
        # Sleek Pure White hugging ribbon beneath
        _draw_tapered_curve(gd, pts_fn(c_sub_u), 10, 16, 1, white)
        # Delicate Gold chrome hairline gliding along top edge (ties into Griffin's gold crown)
        _draw_tapered_curve(gd, pts_fn(c_gold_u), 3, 5, 1, gold)
        # Secondary high-speed blade sweeping forward over baggage doors
        _draw_tapered_curve(gd, pts_fn(c_upper_u), 1, 20, 2, crimson)
        _draw_tapered_curve(gd, pts_fn(c_upper_w_u), 1, 8, 1, white)

    # Lower skirt razor accent (kept cleanly clear of SKYLANDER R25 TRONTON)
    gd.rectangle([34, 1254, 390, 1262], fill=crimson)
    gd.rectangle([1210, 1254, 1685, 1262], fill=crimson)
    gd.rectangle([1640, 1994, 1995, 2002], fill=crimson)
    gd.rectangle([345, 1994, 820, 2002], fill=crimson)

    # Rear cowl ("bokong") smooth curved V-blades echoing the side graphics
    rc_l = _cubic_bezier((508, 294), (534, 348), (576, 392), (624, 418))
    rc_r = _cubic_bezier((898, 294), (872, 348), (830, 392), (782, 418))
    rc_lw = _cubic_bezier((508, 326), (530, 372), (566, 408), (602, 428))
    rc_rw = _cubic_bezier((898, 326), (876, 372), (840, 408), (804, 428))
    rc_lg = _cubic_bezier((512, 280), (542, 336), (586, 380), (636, 408))
    rc_rg = _cubic_bezier((894, 280), (864, 336), (820, 380), (770, 408))
    _draw_tapered_curve(gd, rc_l, 18, 22, 2, crimson)
    _draw_tapered_curve(gd, rc_r, 18, 22, 2, crimson)
    _draw_tapered_curve(gd, rc_lw, 8, 10, 1, white)
    _draw_tapered_curve(gd, rc_rw, 8, 10, 1, white)
    _draw_tapered_curve(gd, rc_lg, 3, 4, 1, gold)
    _draw_tapered_curve(gd, rc_rg, 3, 4, 1, gold)
    # Front bumper crimson lip
    gd.rectangle([20, 488, 445, 496], fill=crimson)

    _apply_masked_overlay(base, gfx, mask, lum, min_shade=0.84)

    # 3. Oversized Scania Griffin on both rear pillars (facing forward)
    ov = Image.new("RGBA", base.size, (0, 0, 0, 0))
    _paste_fit(ov, GRIFFIN_R, (36, 824, 368, 1252))
    _paste_fit(ov, GRIFFIN_L, (1662, 1564, 1994, 1992))

    # 4. Crisp bold white SCANIA K450 CB wordmark + chassis specs on solid panel
    d = ImageDraw.Draw(ov)
    f_bold = _find_font(bold=True)
    f_med = _find_font(bold=False)
    f_scania = ImageFont.truetype(f_bold, 38)
    f_sub = ImageFont.truetype(f_bold, 11)
    f_sm = ImageFont.truetype(f_med, 10)

    for cx, y0 in ((628, 1022), (1402, 1762)):
        d.text((cx, y0), "SCANIA K450 CB", font=f_scania, fill=white, anchor="mm")
        d.rectangle([cx - 178, y0 + 26, cx + 178, y0 + 30], fill=crimson)
        d.text((cx, y0 + 44), "OPTICRUISE  •  EURO 5  •  TRONTON", font=f_sub, fill=gold, anchor="mm")
        d.text((cx, y0 + 61), "R25-11  •  STRENGTH OF THE WORLD", font=f_sm, fill=(214, 218, 226, 255), anchor="mm")

    base.paste(ov, (0, 0), ov)
    base.save(OUT_FILE, "PNG")
    print(f"[OK] {OUT_FILE}")


if __name__ == "__main__":
    main()
