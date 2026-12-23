#!/usr/bin/env python3
"""Build custom buyer sample: KARINDRA TRANS — Jetbus 5 SDD (2048×2048 RGB Solid).

Theme requested by buyer (Sumatera / Lampung):
  - Deep Tosca Teal (Hijau Tosca Tua) recolored smoothly from bases/sdd_v1.png
    preserving 100% 3D shading, louvers, chrome badges, seals & pure-black wheel arches
  - Champagne Gold lettering + stylized Lampung Siger crown emblem
  - Cleanly removes all RACHMAN 7X / 7X wing / #7xGank branding
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
SRC_BASE = ROOT / "bases" / "sdd_v1.png"
OUT_DIR = ROOT / "output" / "Client_Samples" / "KARINDRA_TRANS"
OUT_FILE = OUT_DIR / "SAMPLE_KARINDRA_TRANS_JB5_SDD_HijauTosca_Solid.png"

TEAL = np.array([10.0, 86.0, 82.0], dtype=np.float32)
GOLD = (228, 194, 102)
GOLD_LIGHT = (244, 218, 140)
CREAM = (244, 242, 236)
TEAL_BRIGHT = (24, 138, 128)


def _font(style: str, size: int) -> ImageFont.FreeTypeFont:
    options = {
        "bold": [
            "/usr/share/fonts/google-noto/NotoSans-Bold.ttf",
            "/usr/share/fonts/msttcore/arialbd.ttf",
            "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf",
        ],
        "bi": [
            "/usr/share/fonts/msttcore/arialbi.ttf",
            "/usr/share/fonts/liberation-sans/LiberationSans-BoldItalic.ttf",
            "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-BoldOblique.ttf",
        ],
        "serif": [
            "/usr/share/fonts/urw-base35/P052-Bold.otf",
            "/usr/share/fonts/msttcore/georgiab.ttf",
            "/usr/share/fonts/dejavu-serif-fonts/DejaVuSerif-Bold.ttf",
        ],
    }
    for p in options[style]:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def _draw_siger_crown(draw: ImageDraw.ImageDraw, cx: float, cy: float, width: float, fill, outline=None) -> None:
    """Draw clean stylized geometric Lampung Siger (7-peak crown) emblem."""
    hw = width * 0.5
    h = width * 0.34
    # Base curved band + 7 symmetric peaks rising to center peak
    pts = [
        (cx - hw, cy + h * 0.35),
        (cx - hw * 0.90, cy - h * 0.10),
        (cx - hw * 0.72, cy + h * 0.08),
        (cx - hw * 0.58, cy - h * 0.42),
        (cx - hw * 0.38, cy - h * 0.04),
        (cx - hw * 0.24, cy - h * 0.72),
        (cx - hw * 0.10, cy - h * 0.22),
        (cx, cy - h * 1.05),  # center tall peak
        (cx + hw * 0.10, cy - h * 0.22),
        (cx + hw * 0.24, cy - h * 0.72),
        (cx + hw * 0.38, cy - h * 0.04),
        (cx + hw * 0.58, cy - h * 0.42),
        (cx + hw * 0.72, cy + h * 0.08),
        (cx + hw * 0.90, cy - h * 0.10),
        (cx + hw, cy + h * 0.35),
        (cx + hw * 0.62, cy + h * 0.52),
        (cx, cy + h * 0.60),
        (cx - hw * 0.62, cy + h * 0.52),
    ]
    draw.polygon(pts, fill=fill, outline=outline)
    # Subtle lower jewel arc line
    draw.line([(cx - hw * 0.68, cy + h * 0.30), (cx, cy + h * 0.40), (cx + hw * 0.68, cy + h * 0.30)], fill=(10, 62, 60), width=max(2, int(width * 0.025)))


def _recolor_green_to_teal(arr: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    f = arr.astype(np.float32)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b

    is_green = (g - r > 5.0) & (g > 16.0) & (r < 92.0)
    strength = np.clip((g - r - 4.0) / 14.0, 0.0, 1.0)
    strength[~is_green] = 0.0

    ref_lum = max(24.0, float(np.median(lum[965:1005, 450:800])))
    shade = np.clip(lum / ref_lum, 0.30, 1.55)
    target = np.clip(TEAL[None, None, :] * shade[..., None], 0.0, 255.0)
    out = f * (1.0 - strength[..., None]) + target * strength[..., None]
    return np.clip(out, 0, 255).astype(np.uint8), is_green


def _clean_patch_rowwise(arr: np.ndarray, box: tuple[int, int, int, int], sample_xs: tuple[int, int]) -> None:
    """Erase decal box using clean median row-by-row color from nearby blank area."""
    x0, y0, x1, y1 = box
    sx0, sx1 = sample_xs
    col = np.median(arr[y0:y1, sx0:sx1, :], axis=1, keepdims=True)
    arr[y0:y1, x0:x1, :] = np.clip(col, 0, 255).astype(np.uint8)


def main() -> None:
    src = Image.open(SRC_BASE).convert("RGB")
    orig_arr = np.array(src, dtype=np.uint8)
    orig_lum = (0.299 * orig_arr[..., 0].astype(np.float32)
                + 0.587 * orig_arr[..., 1].astype(np.float32)
                + 0.114 * orig_arr[..., 2].astype(np.float32))

    teal_arr, body_mask = _recolor_green_to_teal(orig_arr)

    # Cleanly erase all PO Rachman 7X branding boxes using adjacent matching surface color!
    # 1. Rear wordmark 'RACHMAN 7X TRANSPORTATION' + center '7X' wing crest
    _clean_patch_rowwise(teal_arr, (600, 380, 770, 416), (540, 585))
    _clean_patch_rowwise(teal_arr, (648, 420, 738, 458), (618, 642))
    # 2. Upper side: wing on glass (140..290, 790..890), '#7xGank' (1345..1505, 855..892),
    #    'RACHMAN 7X' + wing on body (1095..1510, 946..1002)
    _clean_patch_rowwise(teal_arr, (132, 790, 290, 888), (305, 345))
    _clean_patch_rowwise(teal_arr, (1345, 856, 1528, 892), (1245, 1315))
    _clean_patch_rowwise(teal_arr, (1085, 944, 1515, 1002), (820, 920))
    # 3. Lower side (mirrored): wing on glass (1735..1890, 1526..1624), '#7xGank' (515..676, 1592..1628),
    #    'RACHMAN 7X' + wing on body (515..940, 1682..1740)
    _clean_patch_rowwise(teal_arr, (1735, 1526, 1892, 1626), (1685, 1720))
    _clean_patch_rowwise(teal_arr, (515, 1592, 678, 1628), (700, 765))
    _clean_patch_rowwise(teal_arr, (515, 1682, 942, 1742), (1120, 1220))

    canvas = Image.fromarray(teal_arr, "RGB")

    # Add sleek Sumatera/Lampung diagonal gold & bright-tosca sash on lower flanks (masked to real body!)
    sash = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sash)
    for is_upper, rear_on_left in ((True, True), (False, False)):
        by0, by1 = (934, 1286) if is_upper else (1670, 2020)
        def _mx(x: float) -> float:
            return x if rear_on_left else 2056.0 - x
        # Dynamic twin sash ribbons sweeping gracefully behind rear wheels (zero door/logo clash)
        sd.polygon([(_mx(46), by0 + 18), (_mx(152), by0 + 18), (_mx(432), by1), (_mx(316), by1)], fill=(*TEAL_BRIGHT, 215))
        sd.polygon([(_mx(156), by0 + 18), (_mx(176), by0 + 18), (_mx(456), by1), (_mx(436), by1)], fill=(*GOLD, 240))
        sd.polygon([(_mx(182), by0 + 18), (_mx(194), by0 + 18), (_mx(474), by1), (_mx(462), by1)], fill=(*CREAM, 220))

    s_arr = np.array(sash, dtype=np.float32)
    ref_lum = max(24.0, float(np.median(orig_lum[965:1005, 450:800])))
    shade = np.clip(orig_lum / ref_lum, 0.34, 1.32)
    s_arr[..., :3] = np.clip(s_arr[..., :3] * (0.46 + 0.54 * shade[..., None]), 0.0, 255.0)
    s_arr[~body_mask, 3] = 0.0
    canvas.paste(
        Image.fromarray(s_arr.astype(np.uint8), "RGBA"),
        (0, 0),
        Image.fromarray(s_arr[..., 3].astype(np.uint8), "L"),
    )

    # Fresh KARINDRA TRANS typography + Siger Lampung gold crown emblems
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # Front upper windshield — clean executive identity (clear of silver divider line!)
    _draw_siger_crown(d, 238, 152, 92, GOLD_LIGHT)
    d.text((238, 192), "KARINDRA TRANS", font=_font("bold", 28), fill=GOLD_LIGHT, anchor="mm")
    d.text((238, 217), "TRANS SUMATERA  •  LAMPUNG", font=_font("bold", 11), fill=CREAM, anchor="mm")

    # Rear glass & rear body
    d.text((693, 78), "TRANS SUMATERA", font=_font("bold", 18), fill=GOLD_LIGHT, anchor="mm")
    d.text((693, 100), "LAMPUNG  •  EXECUTIVE CLASS", font=_font("bold", 11), fill=CREAM, anchor="mm")
    d.text((693, 393), "KARINDRA TRANS", font=_font("bold", 24), fill=GOLD_LIGHT, anchor="mm")
    d.text((693, 412), "SUMATERA  •  LAMPUNG", font=_font("bold", 11), fill=CREAM, anchor="mm")
    _draw_siger_crown(d, 693, 442, 66, GOLD_LIGHT)

    # Upper side (right flank — front on right)
    _draw_siger_crown(d, 212, 842, 118, GOLD_LIGHT)
    d.text((212, 876), "LAMPUNG", font=_font("bold", 14), fill=CREAM, anchor="mm")
    d.text((1416, 876), "#KarindraTrans", font=_font("bi", 21), fill=CREAM, anchor="mm")
    d.text((1265, 967), "KARINDRA TRANS", font=_font("bold", 34), fill=GOLD_LIGHT, anchor="mm")
    d.text((1265, 994), "TRANS SUMATERA  •  LAMPUNG", font=_font("bold", 13), fill=CREAM, anchor="mm")
    _draw_siger_crown(d, 1478, 976, 62, GOLD_LIGHT)

    # Lower side (left flank — front on left)
    _draw_siger_crown(d, 1814, 1578, 118, GOLD_LIGHT)
    d.text((1814, 1612), "LAMPUNG", font=_font("bold", 14), fill=CREAM, anchor="mm")
    d.text((596, 1612), "#KarindraTrans", font=_font("bi", 21), fill=CREAM, anchor="mm")
    _draw_siger_crown(d, 558, 1712, 62, GOLD_LIGHT)
    d.text((772, 1703), "KARINDRA TRANS", font=_font("bold", 34), fill=GOLD_LIGHT, anchor="mm")
    d.text((772, 1730), "TRANS SUMATERA  •  LAMPUNG", font=_font("bold", 13), fill=CREAM, anchor="mm")

    canvas.paste(ov, (0, 0), ov)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT_FILE, "PNG")
    print(f"[OK] {OUT_FILE} ({canvas.size[0]}x{canvas.size[1]} {canvas.mode})")


if __name__ == "__main__":
    main()
