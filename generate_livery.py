#!/usr/bin/env python3
"""
Rachman 7X Transportation (#7xGank) - Local Livery Generator CLI
===============================================================
Pipeline otomatis untuk menghasilkan livery bus 2048x2048 px (100% Kaca Solid
RGB 24-bit Lossless PNG) dari CSV/JSON roster tanpa edit manual di Photoshop.

Subcommand utama:
  - list-presets : Menampilkan seluruh preset koordinat sasis (JB5/SDD/R25/JB3+/SR2).
  - prepare-base : Membersihkan livery yang sudah ada menjadi blank base bersih.
  - build        : Render massal dari file CSV/JSON (+ audit QA + contact sheet + ZIP).
  - single       : Render cepat 1 unit langsung dari terminal.

Kebutuhan library:
  pip install pillow numpy scipy
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import os
import re
import shutil
import subprocess
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

CANVAS_SIZE = 2048


# ==============================================================================
# KONFIGURASI PRESET KOORDINAT (NATIVE 2048x2048 PX)
# ==============================================================================
@dataclass(frozen=True)
class EraseZone:
    """Zona pembersihan teks/badge lama pada template 2048x2048."""
    x0: int
    x1: int
    y0: int
    y1: int
    method: str = "row_linear"  # "coons", "row_linear", "diagonal", "vignette", "flat_median", "jb5_ws", "jb5_rear"
    margin: int = 6
    feather: int = 4
    slope_dx_dy: float = 0.0
    grain: float = 0.55
    skip_top_left_px: int = 0
    skip_top_right_px: int = 0
    skip_top_rows: int = 0


@dataclass(frozen=True)
class TextSlot:
    cx: int
    cy: int
    max_w: int
    max_h: int
    font_sz: int = 16
    tracking: int = 2


@dataclass(frozen=True)
class Preset:
    name: str
    folder: str
    chassis: str
    variant: str
    is_v2: bool
    front_slot: TextSlot
    rear_slot: TextSlot
    hotline_mid: Tuple[int, int, int]  # (cx, cy, font_sz)
    hotline_bot: Tuple[int, int, int]  # (cx, cy, font_sz)
    front_erase: EraseZone
    rear_erase: EraseZone
    hotline_mid_erase: EraseZone
    hotline_bot_erase: EraseZone
    wheel_arches: Tuple[Tuple[int, int, int, int], ...]  # (y0, y1, x0, x1)
    ws_hole_box: Tuple[int, int, int, int]               # (y0, y1, x0, x1)
    badge_mid: Optional[Tuple[int, int, int]] = None     # (cx, cy, font_sz)
    badge_bot: Optional[Tuple[int, int, int]] = None
    badge_mid_erase: Optional[EraseZone] = None
    badge_bot_erase: Optional[EraseZone] = None
    badge_color: Tuple[int, int, int] = (210, 190, 128)
    rear_mirror_center: Optional[int] = None
    rear_poly: Optional[Tuple[Tuple[int, int], ...]] = None
    rear_refl_x0: float = 666.0
    rear_refl_y0: float = 160.0
    rear_refl_slope: float = -0.70
    rear_fade_y_start: float = 154.0
    rear_fade_y_end: float = 172.0
    audit_ws_crop: Tuple[int, int, int, int] = (20, 25, 435, 215)
    audit_rq_crop: Tuple[int, int, int, int] = (515, 40, 885, 205)
    audit_hot_crop: Tuple[int, int, int, int] = (1478, 1082, 1716, 1136)


_JB5_WHEEL_ARCHES = (
    (1230, 1290, 565, 630),
    (1230, 1290, 1605, 1665),
    (1960, 2020, 360, 420),
    (1960, 2020, 1400, 1460),
)
_JB5_REAR_POLY = (
    (572, 66), (700, 62), (828, 66), (842, 74), (848, 96), (844, 148),
    (838, 175), (824, 188), (576, 188), (562, 175), (556, 148), (552, 96), (558, 74),
)

_SDD_WHEEL_ARCHES = (
    (1225, 1290, 440, 500),
    (1225, 1290, 690, 750),
    (1225, 1290, 1605, 1665),
    (1960, 2025, 375, 435),
    (1960, 2025, 1290, 1350),
    (1960, 2025, 1545, 1605),
)

_R25_WHEEL_ARCHES = (
    (1220, 1290, 445, 515),
    (1220, 1290, 695, 765),
    (1220, 1290, 1595, 1665),
    (1955, 2025, 360, 430),
    (1955, 2025, 1280, 1350),
    (1955, 2025, 1530, 1600),
)

_JB3_WHEEL_ARCHES = (
    (1220, 1300, 560, 640),
    (1220, 1300, 1600, 1680),
    (1950, 2030, 355, 435),
    (1950, 2030, 1395, 1475),
)

_SR2_WHEEL_ARCHES = (
    (1225, 1295, 580, 660),
    (1225, 1295, 1595, 1675),
    (1960, 2030, 360, 440),
    (1960, 2030, 1375, 1455),
)

PRESETS: Dict[str, Preset] = {
    "jb5_v1": Preset(
        name="jb5_v1",
        folder="02_Jetbus5_SHD",
        chassis="Adiputro Jetbus 5 SHD",
        variant="V1 — British Racing Green (Pinstripe Emas)",
        is_v2=False,
        front_slot=TextSlot(cx=232, cy=150, max_w=295, max_h=62, font_sz=38, tracking=2),
        rear_slot=TextSlot(cx=700, cy=114, max_w=255, max_h=66, font_sz=14),
        hotline_mid=(1610, 1109, 17),
        hotline_bot=(452, 1849, 17),
        front_erase=EraseZone(62, 398, 117, 192, method="jb5_ws", margin=6, feather=10, grain=0.55),
        rear_erase=EraseZone(545, 855, 60, 176, method="jb5_rear", grain=0.55),
        hotline_mid_erase=EraseZone(1528, 1692, 1094, 1125, method="row_linear", margin=8, feather=3, grain=0.65),
        hotline_bot_erase=EraseZone(370, 540, 1836, 1866, method="row_linear", margin=8, feather=3, grain=0.65),
        wheel_arches=_JB5_WHEEL_ARCHES,
        ws_hole_box=(118, 192, 60, 400),
        rear_mirror_center=700,
        rear_poly=_JB5_REAR_POLY,
        audit_ws_crop=(20, 25, 435, 215),
        audit_rq_crop=(515, 40, 885, 205),
        audit_hot_crop=(1478, 1082, 1716, 1136),
    ),
    "jb5_v2": Preset(
        name="jb5_v2",
        folder="02_Jetbus5_SHD",
        chassis="Adiputro Jetbus 5 SHD",
        variant="V2 — Deep Burgundy (Rear Diagonal Slash)",
        is_v2=True,
        front_slot=TextSlot(cx=232, cy=150, max_w=295, max_h=62, font_sz=38, tracking=2),
        rear_slot=TextSlot(cx=700, cy=114, max_w=255, max_h=66, font_sz=14),
        hotline_mid=(1610, 1109, 17),
        hotline_bot=(452, 1849, 17),
        front_erase=EraseZone(62, 398, 117, 192, method="jb5_ws", margin=6, feather=10, grain=0.55),
        rear_erase=EraseZone(545, 855, 60, 176, method="jb5_rear", grain=0.55),
        hotline_mid_erase=EraseZone(1528, 1692, 1094, 1125, method="row_linear", margin=8, feather=3, grain=0.65),
        hotline_bot_erase=EraseZone(370, 540, 1836, 1866, method="row_linear", margin=8, feather=3, grain=0.65),
        wheel_arches=_JB5_WHEEL_ARCHES,
        ws_hole_box=(118, 192, 60, 400),
        rear_mirror_center=700,
        rear_poly=_JB5_REAR_POLY,
        audit_ws_crop=(20, 25, 435, 215),
        audit_rq_crop=(515, 40, 885, 205),
        audit_hot_crop=(1478, 1082, 1716, 1136),
    ),
    "sdd_v1": Preset(
        name="sdd_v1",
        folder="03_Jetbus5_SDD_DoubleDecker",
        chassis="Adiputro Jetbus 5 SDD Double Decker",
        variant="V1 — British Racing Green (Pinstripe Emas)",
        is_v2=False,
        front_slot=TextSlot(cx=228, cy=142, max_w=295, max_h=48, font_sz=34, tracking=2),
        rear_slot=TextSlot(cx=700, cy=70, max_w=255, max_h=44, font_sz=13),
        hotline_mid=(1665, 1157, 14),
        hotline_bot=(385, 1897, 14),
        front_erase=EraseZone(44, 408, 112, 175, method="diagonal", slope_dx_dy=-0.64),
        rear_erase=EraseZone(572, 825, 46, 98, method="diagonal", slope_dx_dy=-0.80),
        hotline_mid_erase=EraseZone(1598, 1732, 1147, 1168, method="row_linear", margin=8, feather=2, grain=0.55),
        hotline_bot_erase=EraseZone(318, 452, 1887, 1908, method="row_linear", margin=8, feather=2, grain=0.55),
        badge_mid=(1936, 1260, 13),
        badge_bot=(113, 1998, 13),
        badge_mid_erase=EraseZone(1898, 1980, 1246, 1272, method="row_linear", margin=8, feather=2, grain=0.5),
        badge_bot_erase=EraseZone(74, 154, 1984, 2012, method="row_linear", margin=8, feather=2, grain=0.5),
        wheel_arches=_SDD_WHEEL_ARCHES,
        ws_hole_box=(115, 165, 60, 390),
        audit_ws_crop=(25, 30, 425, 195),
        audit_rq_crop=(540, 20, 880, 130),
        audit_hot_crop=(1550, 1135, 1770, 1185),
    ),
    "sdd_v2": Preset(
        name="sdd_v2",
        folder="03_Jetbus5_SDD_DoubleDecker",
        chassis="Adiputro Jetbus 5 SDD Double Decker",
        variant="V2 — Deep Burgundy (Rear Diagonal Slash)",
        is_v2=True,
        front_slot=TextSlot(cx=228, cy=142, max_w=295, max_h=48, font_sz=34, tracking=2),
        rear_slot=TextSlot(cx=700, cy=70, max_w=255, max_h=44, font_sz=13),
        hotline_mid=(1665, 1157, 14),
        hotline_bot=(385, 1897, 14),
        front_erase=EraseZone(44, 408, 112, 175, method="diagonal", slope_dx_dy=-0.64),
        rear_erase=EraseZone(572, 825, 46, 98, method="diagonal", slope_dx_dy=-0.80),
        hotline_mid_erase=EraseZone(1598, 1732, 1147, 1168, method="row_linear", margin=8, feather=2, grain=0.55),
        hotline_bot_erase=EraseZone(318, 452, 1887, 1908, method="row_linear", margin=8, feather=2, grain=0.55),
        wheel_arches=_SDD_WHEEL_ARCHES,
        ws_hole_box=(115, 165, 60, 390),
        audit_ws_crop=(25, 30, 425, 195),
        audit_rq_crop=(540, 20, 880, 130),
        audit_hot_crop=(1550, 1135, 1770, 1185),
    ),
    "r25_v1": Preset(
        name="r25_v1",
        folder="04_Skylander_R25_Tronton",
        chassis="New Armada Skylander R25 Tronton",
        variant="V1 — British Racing Green (Pinstripe Emas)",
        is_v2=False,
        front_slot=TextSlot(cx=230, cy=134, max_w=285, max_h=60, font_sz=38, tracking=2),
        rear_slot=TextSlot(cx=700, cy=92, max_w=265, max_h=48, font_sz=13),
        hotline_mid=(1635, 1114, 13),
        hotline_bot=(403, 1859, 13),
        front_erase=EraseZone(48, 408, 96, 178, method="vignette", grain=0.55, skip_top_left_px=45, skip_top_right_px=50, skip_top_rows=4),
        rear_erase=EraseZone(576, 816, 62, 122, method="flat_median", feather=4, grain=0.55),
        hotline_mid_erase=EraseZone(1576, 1696, 1103, 1126, method="row_linear", margin=8, feather=4, grain=0.75),
        hotline_bot_erase=EraseZone(344, 462, 1848, 1871, method="row_linear", margin=8, feather=4, grain=0.75),
        wheel_arches=_R25_WHEEL_ARCHES,
        ws_hole_box=(100, 170, 65, 395),
        audit_ws_crop=(25, 25, 430, 205),
        audit_rq_crop=(535, 35, 870, 142),
        audit_hot_crop=(1545, 1090, 1725, 1138),
    ),
    "r25_v2": Preset(
        name="r25_v2",
        folder="04_Skylander_R25_Tronton",
        chassis="New Armada Skylander R25 Tronton",
        variant="V2 — Deep Burgundy (Rear Diagonal Slash)",
        is_v2=True,
        front_slot=TextSlot(cx=230, cy=134, max_w=285, max_h=60, font_sz=38, tracking=2),
        rear_slot=TextSlot(cx=700, cy=92, max_w=265, max_h=48, font_sz=13),
        hotline_mid=(1666, 1062, 12),
        hotline_bot=(375, 1806, 12),
        front_erase=EraseZone(48, 408, 96, 178, method="vignette", grain=0.55),
        rear_erase=EraseZone(556, 836, 56, 125, method="flat_median", feather=4, grain=0.55),
        hotline_mid_erase=EraseZone(1612, 1720, 1054, 1070, method="row_linear", margin=6, feather=2, grain=0.75),
        hotline_bot_erase=EraseZone(322, 428, 1794, 1815, method="row_linear", margin=6, feather=2, grain=0.75),
        wheel_arches=_R25_WHEEL_ARCHES,
        ws_hole_box=(100, 170, 65, 395),
        audit_ws_crop=(25, 25, 430, 205),
        audit_rq_crop=(535, 35, 870, 142),
        audit_hot_crop=(1575, 1035, 1755, 1085),
    ),
    "jb3_v2": Preset(
        name="jb3_v2",
        folder="01_Universal_Reguler",
        chassis="Adiputro Jetbus 3+ SHD (Selendang / Non-Selendang)",
        variant="V2 — Deep Burgundy (Rear Diagonal Slash)",
        is_v2=True,
        front_slot=TextSlot(cx=232, cy=138, max_w=275, max_h=46, font_sz=38, tracking=2),
        rear_slot=TextSlot(cx=702, cy=114, max_w=285, max_h=38, font_sz=15),
        hotline_mid=(1688, 1116, 20),
        hotline_bot=(382, 1856, 20),
        front_erase=EraseZone(90, 375, 112, 165, method="coons", margin=5, feather=8),
        rear_erase=EraseZone(540, 865, 84, 150, method="coons", margin=4, feather=6),
        hotline_mid_erase=EraseZone(1596, 1790, 1094, 1138, method="row_linear", margin=8, feather=2, grain=0.6),
        hotline_bot_erase=EraseZone(290, 482, 1834, 1876, method="row_linear", margin=8, feather=2, grain=0.6),
        wheel_arches=_JB3_WHEEL_ARCHES,
        ws_hole_box=(112, 165, 105, 365),
        audit_ws_crop=(30, 30, 420, 200),
        audit_rq_crop=(520, 30, 880, 200),
        audit_hot_crop=(1545, 1085, 1795, 1145),
    ),
    "sr2_v1": Preset(
        name="sr2_v1",
        folder="01_Universal_Reguler",
        chassis="Laksana Legacy SR2",
        variant="V1 — British Racing Green (Pinstripe Emas)",
        is_v2=False,
        front_slot=TextSlot(cx=238, cy=260, max_w=285, max_h=44, font_sz=38, tracking=2),
        rear_slot=TextSlot(cx=695, cy=165, max_w=300, max_h=38, font_sz=14),
        hotline_mid=(1698, 1076, 13),
        hotline_bot=(338, 1816, 13),
        front_erase=EraseZone(90, 390, 238, 285, method="coons", margin=5, feather=6),
        rear_erase=EraseZone(565, 825, 145, 188, method="coons", margin=4, feather=5),
        hotline_mid_erase=EraseZone(1632, 1775, 1062, 1090, method="row_linear", margin=6, feather=2, grain=0.55),
        hotline_bot_erase=EraseZone(272, 415, 1802, 1830, method="row_linear", margin=6, feather=2, grain=0.55),
        wheel_arches=_SR2_WHEEL_ARCHES,
        ws_hole_box=(238, 285, 105, 375),
        audit_ws_crop=(25, 205, 430, 325),
        audit_rq_crop=(520, 120, 870, 210),
        audit_hot_crop=(1600, 1050, 1800, 1100),
    ),
}


# ==============================================================================
# AUTO-DETEKSI FONT LINTAS OS (WINDOWS / LINUX / MACOS)
# ==============================================================================
_FONT_CANDIDATES = {
    "serif": [
        # Linux (Debian/Ubuntu & Fedora/RHEL)
        "/usr/share/fonts/opentype/urw-base35/P052-Roman.otf",
        "/usr/share/fonts/urw-base35/P052-Roman.otf",
        "/usr/share/fonts/google-noto/NotoSerif-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
        "/usr/share/fonts/liberation-serif/LiberationSerif-Regular.ttf",
        # Windows
        r"C:\Windows\Fonts\pala.ttf",
        r"C:\Windows\Fonts\palab.ttf",
        r"C:\Windows\Fonts\georgia.ttf",
        r"C:\Windows\Fonts\times.ttf",
        r"C:\Windows\Fonts\GARA.TTF",
        r"C:\Windows\Fonts\constan.ttf",
        # macOS
        "/System/Library/Fonts/Palatino.ttc",
        "/System/Library/Fonts/Supplemental/Georgia.ttf",
        "/System/Library/Fonts/Times.ttc",
    ],
    "italic": [
        # Linux (Debian/Ubuntu & Fedora/RHEL)
        "/usr/share/fonts/msttcore/ariali.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf",
        "/usr/share/fonts/liberation-sans/LiberationSans-Italic.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
        "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Oblique.ttf",
        "/usr/share/fonts/truetype/lato/Lato-Italic.ttf",
        # Windows
        r"C:\Windows\Fonts\ariali.ttf",
        r"C:\Windows\Fonts\calibrii.ttf",
        r"C:\Windows\Fonts\segoeuii.ttf",
        r"C:\Windows\Fonts\timesi.ttf",
        # macOS
        "/System/Library/Fonts/Supplemental/Arial Italic.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ],
    "sans_bold": [
        # Linux (Debian/Ubuntu & Fedora/RHEL)
        "/usr/share/fonts/msttcore/arialbd.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/liberation-sans/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/lato/Lato-Bold.ttf",
        # Windows
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\calibrib.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\tahomabd.ttf",
        # macOS
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ],
}

_FC_MATCH_QUERIES = {
    "serif": "Palatino:style=Regular",
    "italic": "Arial:italic",
    "sans_bold": "Arial:bold",
}

_FONT_FLAGS = {
    "serif": "--font-serif",
    "italic": "--font-italic",
    "sans_bold": "--font-sans",
}


def resolve_font(role: str, override: Optional[str] = None) -> str:
    if override:
        p = Path(override)
        if not p.is_file():
            raise FileNotFoundError(f"Font override tidak ditemukan ({role}): {override}")
        return str(p)
    for candidate in _FONT_CANDIDATES[role]:
        if os.path.isfile(candidate):
            return candidate
    fc_match = shutil.which("fc-match")
    if fc_match:
        try:
            out = subprocess.check_output(
                [fc_match, "-f", "%{file}", _FC_MATCH_QUERIES[role]],
                text=True,
                stderr=subprocess.DEVNULL,
            ).strip()
            if out and os.path.isfile(out):
                return out
        except subprocess.SubprocessError:
            pass
    raise FileNotFoundError(
        f"Tidak menemukan font sistem untuk '{role}'. "
        f"Tentukan manual via flag {_FONT_FLAGS[role]}."
    )


# ==============================================================================
# UTILITAS MASK UV & REKONSTRUKSI PERMUKAAN
# ==============================================================================
def load_closed_uv_mask(bp_path: str, size: int = CANVAS_SIZE) -> np.ndarray:
    """Bangun mask siluet UV tertutup penuh sebelum render teks (cegah bug lubang hitam)."""
    bp = np.array(
        Image.open(bp_path).convert("RGB").resize((size, size), Image.Resampling.LANCZOS)
    )
    uv_raw = ndimage.binary_closing(bp.max(axis=2) > 20, structure=np.ones((9, 9)))
    uv_filled = ndimage.binary_fill_holes(uv_raw)
    uv_clean = ndimage.binary_dilation(uv_filled, structure=np.ones((5, 5)))
    return uv_clean


def load_glass_mask(bp_path: str, size: int = CANVAS_SIZE) -> np.ndarray:
    """Deteksi area kaca biru pada wireframe UV (eroded 3px agar karet kaca tetap solid)."""
    bp = np.array(
        Image.open(bp_path).convert("RGB").resize((size, size), Image.Resampling.LANCZOS),
        dtype=np.int16,
    )
    r, g, b = bp[..., 0], bp[..., 1], bp[..., 2]
    blue_glass = (b - r > 28) & (b - g > 28) & (b > 75)
    blue_glass = ndimage.binary_closing(blue_glass, structure=np.ones((7, 7)))
    blue_glass = ndimage.binary_fill_holes(blue_glass)
    return ndimage.binary_erosion(blue_glass, structure=np.ones((5, 5)))


def apply_transparent_glass(rgb_arr: np.ndarray, glass_mask: np.ndarray) -> np.ndarray:
    """Konversi RGB Kaca Solid menjadi RGBA dengan kaca polos transparan & stiker tetap solid."""
    r = rgb_arr[..., 0].astype(np.float32)
    g = rgb_arr[..., 1].astype(np.float32)
    b = rgb_arr[..., 2].astype(np.float32)
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    sat = np.where(mx > 0, (mx - mn) * 255.0 / np.maximum(mx, 1.0), 0.0)
    is_blue_tint = (b - r > 15) & (b - g > 10) & (lum < 120)
    stickers = glass_mask & (~is_blue_tint) & ((lum > 88) | ((sat > 50) & (lum > 55)))
    stickers = ndimage.binary_dilation(stickers, structure=np.ones((5, 5)))

    alpha = np.full(rgb_arr.shape[:2], 255, dtype=np.uint8)
    alpha[glass_mask & (~stickers)] = 0
    alpha_img = Image.fromarray(alpha, "L").filter(ImageFilter.GaussianBlur(0.8))
    return np.dstack([rgb_arr, np.array(alpha_img, dtype=np.uint8)])


def _coons_patch(arr: np.ndarray, z: EraseZone) -> np.ndarray:
    out = arr.astype(np.float32).copy()
    x0, x1, y0, y1, m = z.x0, z.x1, z.y0, z.y1, z.margin
    h, w = y1 - y0, x1 - x0
    top = np.median(out[y0 - m:y0, x0:x1], axis=0)
    bot = np.median(out[y1:y1 + m, x0:x1], axis=0)
    left = np.median(out[y0:y1, x0 - m:x0], axis=1)
    right = np.median(out[y0:y1, x1:x1 + m], axis=1)
    for s_arr in (top, bot, left, right):
        bad = s_arr.max(axis=1) == 0
        if bad.any() and (~bad).any():
            s_arr[bad] = np.median(s_arr[~bad], axis=0)
    ty = np.linspace(0.0, 1.0, h)[:, None, None]
    tx = np.linspace(0.0, 1.0, w)[None, :, None]
    tl, tr = top[:m].mean(axis=0), top[-m:].mean(axis=0)
    bl, br = bot[:m].mean(axis=0), bot[-m:].mean(axis=0)
    patch = (
        ((1.0 - ty) * top[None, :, :] + ty * bot[None, :, :])
        + ((1.0 - tx) * left[:, None, :] + tx * right[:, None, :])
        - ((1.0 - tx) * (1.0 - ty) * tl + tx * (1.0 - ty) * tr + (1.0 - tx) * ty * bl + tx * ty * br)
    )
    if z.feather > 0:
        wy = np.ones(h, dtype=np.float32)
        wx = np.ones(w, dtype=np.float32)
        f = min(z.feather, h // 4, w // 4)
        wy[:f], wy[-f:] = np.linspace(0, 1, f), np.linspace(1, 0, f)
        wx[:f], wx[-f:] = np.linspace(0, 1, f), np.linspace(1, 0, f)
        alpha = np.minimum(wy[:, None], wx[None, :])[:, :, None]
        is_hole = out[y0:y1, x0:x1].max(axis=2, keepdims=True) == 0
        alpha = np.where(is_hole, 1.0, alpha)
        out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1.0 - alpha) + patch * alpha
    else:
        out[y0:y1, x0:x1] = patch
    return np.clip(out, 0, 255).astype(np.uint8)


def _row_linear(arr: np.ndarray, z: EraseZone, seed: int = 11) -> np.ndarray:
    out = arr.astype(np.float32).copy()
    x0, x1, y0, y1, sw = z.x0, z.x1, z.y0, z.y1, z.margin
    h, w = y1 - y0, x1 - x0
    left = np.median(out[y0:y1, x0 - sw:x0], axis=1)
    right = np.median(out[y0:y1, x1:x1 + sw], axis=1)
    tx = np.linspace(0.0, 1.0, w)[None, :, None]
    patch = (1.0 - tx) * left[:, None, :] + tx * right[:, None, :]
    if z.grain > 0:
        patch += np.random.default_rng(seed).normal(0, z.grain, patch.shape).astype(np.float32)
    if z.feather > 0:
        wy, wx = np.ones(h, dtype=np.float32), np.ones(w, dtype=np.float32)
        fy, fx = min(z.feather, h // 4), min(z.feather, w // 4)
        if fy > 0:
            wy[:fy], wy[-fy:] = np.linspace(0, 1, fy), np.linspace(1, 0, fy)
        if fx > 0:
            wx[:fx], wx[-fx:] = np.linspace(0, 1, fx), np.linspace(1, 0, fx)
        alpha = np.minimum(wy[:, None], wx[None, :])[:, :, None]
        out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1.0 - alpha) + patch * alpha
    else:
        out[y0:y1, x0:x1] = patch
    return np.clip(out, 0, 255).astype(np.uint8)


def _diagonal_fill(arr: np.ndarray, z: EraseZone) -> np.ndarray:
    out = arr.astype(np.float32).copy()
    H, W, _ = out.shape
    y_top, y_bot = z.y0 - 2, z.y1 + 2
    for y in range(z.y0, z.y1):
        t = (y - y_top) / float(y_bot - y_top)
        for x in range(z.x0, z.x1):
            xt = int(np.clip(round(x - z.slope_dx_dy * (y - y_top)), 0, W - 1))
            xb = int(np.clip(round(x + z.slope_dx_dy * (y_bot - y)), 0, W - 1))
            out[y, x] = (1.0 - t) * arr[y_top, xt].astype(np.float32) + t * arr[y_bot, xb].astype(np.float32)
    return np.clip(out, 0, 255).astype(np.uint8)


def _vignette_fill(arr: np.ndarray, z: EraseZone, seed: int = 55) -> np.ndarray:
    out = arr.astype(np.float32).copy()
    rng = np.random.default_rng(seed)
    x0, x1, y0, y1 = z.x0, z.x1, z.y0, z.y1
    h, w = y1 - y0, x1 - x0
    bot_prof = np.median(out[y1 - 2:y1 + 14, x0:x1], axis=0)
    for c in range(3):
        bot_prof[:, c] = ndimage.gaussian_filter1d(bot_prof[:, c], sigma=2.5)
    mid_l, mid_r = max(0, w // 2 - 15), min(w, w // 2 + 15)
    top_c = np.median(out[y0 - 3:y0 + 1, x0 + mid_l:x0 + mid_r], axis=(0, 1))
    bot_c = np.median(bot_prof[mid_l:mid_r], axis=0)
    r_top = float(np.clip(top_c.mean() / (bot_c.mean() + 1e-4), 0.55, 0.98))
    ty_1d = np.linspace(0.0, 1.0, h)
    v_scale = (r_top + (1.0 - r_top) * (ty_1d ** 0.9))[:, None, None]
    l_edge_col = np.median(out[y0:y1, max(0, x0 - 3):x0 + 5], axis=1)
    r_edge_col = np.median(out[y0:y1, x1 - 10:min(CANVAS_SIZE, x1 - 2)], axis=1)
    for c in range(3):
        l_edge_col[:, c] = ndimage.gaussian_filter1d(l_edge_col[:, c], sigma=4)
        r_edge_col[:, c] = ndimage.gaussian_filter1d(r_edge_col[:, c], sigma=4)
    ws_patch = bot_prof[None, :, :] * v_scale
    tx_1d = np.linspace(0, 1, w)[None, :, None]
    ws_patch += (1 - tx_1d) * (l_edge_col - ws_patch[:, 0, :])[:, None, :] * ((1 - tx_1d) ** 2)
    ws_patch += tx_1d * (r_edge_col - ws_patch[:, -1, :])[:, None, :] * (tx_1d ** 2)
    if z.grain > 0:
        ws_patch += rng.normal(0, z.grain, ws_patch.shape).astype(np.float32)

    fy_top = np.clip(np.arange(h) / 5.0, 0, 1)
    fy_bot = np.clip((h - 1 - np.arange(h)) / 18.0, 0, 1)
    fx_l = np.clip(np.arange(w) / 7.0, 0, 1)
    fx_r = np.clip((w - 1 - np.arange(w)) / 7.0, 0, 1)
    a_ws = 0.5 - 0.5 * np.cos(np.pi * np.minimum(np.minimum(fy_top, fy_bot)[:, None], np.minimum(fx_l, fx_r)[None, :]))
    if z.skip_top_rows > 0:
        if z.skip_top_left_px > 0:
            a_ws[:z.skip_top_rows, :z.skip_top_left_px] = 0
        if z.skip_top_right_px > 0:
            a_ws[:z.skip_top_rows, -z.skip_top_right_px:] = 0
    out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - a_ws[:, :, None]) + ws_patch * a_ws[:, :, None]
    return np.clip(out, 0, 255).astype(np.uint8)


def _flat_median_fill(arr: np.ndarray, z: EraseZone, seed: int = 33) -> np.ndarray:
    out = arr.astype(np.float32).copy()
    x0, x1, y0, y1 = z.x0, z.x1, z.y0, z.y1
    rh, rw = y1 - y0, x1 - x0
    borders = np.concatenate([
        np.median(out[y0 - 3:y0, x0:x1], axis=0),
        np.median(out[y1:y1 + 3, x0:x1], axis=0),
        np.median(out[y0:y1, x0 - 3:x0], axis=1),
        np.median(out[y0:y1, x1:x1 + 3], axis=1),
    ], axis=0)
    valid = borders[borders.max(axis=1) >= 10]
    flat_col = np.median(valid if len(valid) else borders, axis=0)
    patch = np.ones((rh, rw, 3), dtype=np.float32) * flat_col[None, None, :]
    if z.grain > 0:
        patch += np.random.default_rng(seed).normal(0, z.grain, patch.shape).astype(np.float32)
    f = max(1, z.feather)
    rfy = np.minimum(np.clip(np.arange(rh) / float(f), 0, 1), np.clip((rh - 1 - np.arange(rh)) / float(f), 0, 1))
    rfx = np.minimum(np.clip(np.arange(rw) / float(f), 0, 1), np.clip((rw - 1 - np.arange(rw)) / float(f), 0, 1))
    a = (0.5 - 0.5 * np.cos(np.pi * np.minimum(rfy[:, None], rfx[None, :])))[:, :, None]
    out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - a) + patch * a
    return np.clip(out, 0, 255).astype(np.uint8)


def _jb5_ws_fill(arr: np.ndarray, z: EraseZone, seed: int = 42) -> np.ndarray:
    out = arr.astype(np.float32).copy()
    rng = np.random.default_rng(seed)
    x0, x1, y0, y1 = z.x0, z.x1, z.y0, z.y1
    h, w = y1 - y0, x1 - x0
    left_col = np.median(out[y0:y1, 60:72], axis=1)
    right_col = np.median(out[y0:y1, 388:400], axis=1)
    bot_row = np.median(out[191:196, x0:x1], axis=0)
    t_l = np.median(out[115:118, 62:135], axis=(0, 1))
    t_r = np.median(out[115:118, 335:398], axis=(0, 1))
    tx_1d = np.linspace(0, 1, w)[:, None]
    top_row = (1 - tx_1d) * t_l[None, :] + tx_1d * t_r[None, :]
    for vec in (left_col, right_col, bot_row):
        bad = vec.max(axis=1) < 6
        if bad.any() and (~bad).any():
            vec[bad] = np.median(vec[~bad], axis=0)
    for c in range(3):
        left_col[:, c] = ndimage.gaussian_filter1d(left_col[:, c], sigma=4)
        right_col[:, c] = ndimage.gaussian_filter1d(right_col[:, c], sigma=4)
        bot_row[:, c] = ndimage.gaussian_filter1d(bot_row[:, c], sigma=8)
    ty = np.linspace(0, 1, h)[:, None, None]
    tx = np.linspace(0, 1, w)[None, :, None]
    tl, tr, bl, br = top_row[0], top_row[-1], bot_row[0], bot_row[-1]
    patch = (
        ((1 - ty) * top_row[None, :, :] + ty * bot_row[None, :, :])
        + ((1 - tx) * left_col[:, None, :] + tx * right_col[:, None, :])
        - ((1 - tx) * (1 - ty) * tl + tx * (1 - ty) * tr + (1 - tx) * ty * bl + tx * ty * br)
    ) + rng.normal(0, z.grain, (h, w, 3)).astype(np.float32)

    fy_top = np.clip(np.arange(h) / 4.0, 0, 1)
    fy_bot = np.clip((h - 1 - np.arange(h)) / 8.0, 0, 1)
    fx_l = np.clip(np.arange(w) / 10.0, 0, 1)
    fx_r = np.clip((w - 1 - np.arange(w)) / 10.0, 0, 1)
    a = (0.5 - 0.5 * np.cos(np.pi * np.minimum(np.minimum(fy_top, fy_bot)[:, None], np.minimum(fx_l, fx_r)[None, :])))[:, :, None]
    out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - a) + patch * a
    return np.clip(out, 0, 255).astype(np.uint8)


def _jb5_rear_fill(arr: np.ndarray, preset: Preset, seed: int = 101) -> np.ndarray:
    out = arr.astype(np.float32).copy()
    rng = np.random.default_rng(seed)
    center = preset.rear_mirror_center or 700
    for y in range(62, 165):
        for x in range(832, 862):
            if y < 68 and out[y, x, 0] > 80 and out[y, x, 1] < 40:
                continue
            out[y, x] = out[y, (2 * center) - x]
    rg_m = Image.new("L", (CANVAS_SIZE, CANVAS_SIZE), 0)
    ImageDraw.Draw(rg_m).polygon(list(preset.rear_poly or _JB5_REAR_POLY), fill=255)
    rg_soft = ndimage.gaussian_filter(np.array(rg_m, dtype=np.float32) / 255.0, sigma=1.2)
    y_idx = np.arange(CANVAS_SIZE)[:, None]
    x_idx = np.arange(CANVAS_SIZE)[None, :]
    fade_len = max(1.0, preset.rear_fade_y_end - preset.rear_fade_y_start)
    bot_fade = 0.5 - 0.5 * np.cos(np.pi * np.clip((preset.rear_fade_y_end - y_idx) / fade_len, 0, 1))
    rg_alpha = rg_soft * bot_fade

    l_cols, r_cols = [], []
    for ys in range(164, 186):
        xe = preset.rear_refl_x0 + preset.rear_refl_slope * (ys - preset.rear_refl_y0)
        l_cols.append(np.median(out[ys, int(xe - 75):int(xe - 10)], axis=0))
        r_cols.append(np.median(out[ys, int(xe + 12):int(xe + 95)], axis=0))
    l_base, r_base = np.median(l_cols, axis=0), np.median(r_cols, axis=0)
    t_ry = np.clip((y_idx - 62.0) / 110.0, 0, 1)
    l_grad = l_base[None, None, :] * (0.86 + 0.14 * t_ry[:, :, None])
    r_grad = r_base[None, None, :] * (0.86 + 0.14 * t_ry[:, :, None])
    x_edge_y = preset.rear_refl_x0 + preset.rear_refl_slope * (y_idx - preset.rear_refl_y0)
    refl_b = np.clip((x_edge_y - x_idx) / 2.0 + 0.5, 0, 1)[:, :, None]
    glass_recon = refl_b * l_grad + (1.0 - refl_b) * r_grad + rng.normal(0, 0.55, (CANVAS_SIZE, CANVAS_SIZE, 3)).astype(np.float32)

    roi_a = rg_alpha[60:176, 545:855, None]
    out[60:176, 545:855] = out[60:176, 545:855] * (1.0 - roi_a) + glass_recon[60:176, 545:855] * roi_a
    return np.clip(out, 0, 255).astype(np.uint8)


def apply_erase(arr: np.ndarray, z: EraseZone, preset: Preset, seed: int = 42) -> np.ndarray:
    if z.method == "jb5_ws":
        return _jb5_ws_fill(arr, z, seed=seed)
    if z.method == "jb5_rear":
        return _jb5_rear_fill(arr, preset, seed=seed)
    if z.method == "coons":
        return _coons_patch(arr, z)
    if z.method == "row_linear":
        return _row_linear(arr, z, seed=seed)
    if z.method == "diagonal":
        return _diagonal_fill(arr, z)
    if z.method == "vignette":
        return _vignette_fill(arr, z, seed=seed)
    if z.method == "flat_median":
        return _flat_median_fill(arr, z, seed=seed)
    raise ValueError(f"Metode erase tidak dikenal: {z.method}")


def clean_base_for_preset(arr: np.ndarray, preset: Preset) -> np.ndarray:
    out = arr.copy()
    seed = 101 if preset.is_v2 else 42
    out = apply_erase(out, preset.front_erase, preset, seed=seed)
    out = apply_erase(out, preset.rear_erase, preset, seed=seed + 1)
    out = apply_erase(out, preset.hotline_mid_erase, preset, seed=seed + 2)
    out = apply_erase(out, preset.hotline_bot_erase, preset, seed=seed + 3)
    if preset.badge_mid_erase:
        out = apply_erase(out, preset.badge_mid_erase, preset, seed=seed + 4)
    if preset.badge_bot_erase:
        out = apply_erase(out, preset.badge_bot_erase, preset, seed=seed + 5)
    return out


# ==============================================================================
# RENDER TIPOGRAFI (4x SUPERSAMPLING + METALLIC GRADIENT)
# ==============================================================================
def draw_metallic_serif(
    img_pil: Image.Image,
    text: str,
    slot: TextSlot,
    is_v2: bool,
    font_path: str,
) -> None:
    ss = 4
    w_box, h_box = int((slot.max_w + 60) * ss), int((slot.max_h + 40) * ss)
    words = text.upper().split()
    if len(text) >= 15 and len(words) >= 2:
        best_split, best_diff = 1, 999
        for i in range(1, len(words)):
            d = abs(len(" ".join(words[:i])) - len(" ".join(words[i:])))
            if d < best_diff:
                best_diff, best_split = d, i
        lines = [" ".join(words[:best_split]), " ".join(words[best_split:])]
    else:
        lines = [text.upper()]

    start_size = slot.font_sz if len(lines) == 1 else min(28, slot.font_sz)
    font = ImageFont.truetype(font_path, 14 * ss)
    for sz in range(start_size, 12, -1):
        f_try = ImageFont.truetype(font_path, sz * ss)
        ws = [
            (f_try.getbbox(ln)[2] - f_try.getbbox(ln)[0]) + max(0, len(ln) - 1) * slot.tracking * ss
            for ln in lines
        ]
        hs = [f_try.getbbox(ln)[3] - f_try.getbbox(ln)[1] for ln in lines]
        if max(ws) <= slot.max_w * ss and (sum(hs) + (len(lines) - 1) * int(5 * ss)) <= slot.max_h * ss:
            font = f_try
            break

    mask_ss = Image.new("L", (w_box, h_box), 0)
    dm = ImageDraw.Draw(mask_ss)
    lm = []
    for ln in lines:
        advs = [font.getlength(ch) for ch in ln]
        bb = font.getbbox(ln)
        lm.append((ln, advs, sum(advs) + max(0, len(ln) - 1) * slot.tracking * ss, bb[3] - bb[1], bb[1]))

    gap = int(5 * ss)
    cy_cur = (h_box - (sum(m[3] for m in lm) + (len(lines) - 1) * gap)) // 2
    for ln, advs, wl, hl, yo in lm:
        cx_cur = (w_box - wl) / 2.0
        for ch, adv in zip(ln, advs):
            dm.text((cx_cur, cy_cur - yo), ch, fill=255, font=font)
            cx_cur += adv + slot.tracking * ss
        cy_cur += hl + gap

    top_c = np.array([235, 186, 155] if is_v2 else [236, 211, 138], dtype=np.float32)
    bot_c = np.array([192, 132, 98] if is_v2 else [194, 155, 76], dtype=np.float32)
    t = np.linspace(0.0, 1.0, h_box)[:, None]
    grad = np.zeros((h_box, w_box, 3), dtype=np.uint8)
    for c in range(3):
        grad[:, :, c] = np.clip(top_c[c] * (1.0 - t) + bot_c[c] * t, 0, 255).astype(np.uint8)

    shad_ss = mask_ss.filter(ImageFilter.GaussianBlur(radius=1.8 * ss))
    shad_arr = np.zeros((h_box, w_box, 4), dtype=np.uint8)
    shad_arr[:, :, 3] = (np.array(shad_ss, dtype=np.float32) * 0.65).astype(np.uint8)
    text_rgba = Image.fromarray(grad, "RGB").convert("RGBA")
    text_rgba.putalpha(mask_ss)

    comp = Image.new("RGBA", (w_box, h_box), (0, 0, 0, 0))
    comp.alpha_composite(Image.fromarray(shad_arr, "RGBA"), (int(1.2 * ss), int(1.5 * ss)))
    comp.alpha_composite(text_rgba, (0, 0))
    c1 = comp.resize((w_box // ss, h_box // ss), Image.Resampling.LANCZOS)
    img_pil.paste(c1, (int(slot.cx - c1.width // 2), int(slot.cy - c1.height // 2)), c1)


def draw_rear_quote(
    img_pil: Image.Image,
    quote_text: str,
    slot: TextSlot,
    font_path: str,
) -> None:
    if not quote_text:
        return
    ss = 4
    w_box, h_box = int((slot.max_w + 40) * ss), int((slot.max_h + 30) * ss)
    if " — " in quote_text:
        lyric, attr_tail = quote_text.rsplit(" — ", 1)
        attr = f"— {attr_tail.strip()}"
    else:
        lyric, attr = quote_text, ""

    font = ImageFont.truetype(font_path, slot.font_sz * ss)
    bf = font.getbbox(lyric)
    if (bf[2] - bf[0]) > slot.max_w * ss and " " in lyric:
        words = lyric.split()
        bi, bd = len(words) // 2, 999
        for i in range(1, len(words)):
            d = abs(len(" ".join(words[:i])) - len(" ".join(words[i:])))
            if d < bd:
                bd, bi = d, i
        lines = [" ".join(words[:bi]), " ".join(words[bi:])]
    else:
        lines = [lyric]
    if attr:
        lines.append(attr)

    mask_ss = Image.new("L", (w_box, h_box), 0)
    dm = ImageDraw.Draw(mask_ss)
    ms = [
        (ln, font.getbbox(ln)[2] - font.getbbox(ln)[0], font.getbbox(ln)[3] - font.getbbox(ln)[1], font.getbbox(ln)[1])
        for ln in lines
    ]
    gap = int(4 * ss)
    cy_cur = (h_box - (sum(m[2] for m in ms) + (len(lines) - 1) * gap)) // 2
    for ln, wl, hl, yo in ms:
        if attr and ln == attr and len(lines) >= 2:
            xl = (w_box + max(m[1] for m in ms[:-1])) // 2 - wl
        else:
            xl = (w_box - wl) // 2
        dm.text((xl, cy_cur - yo), ln, fill=242, font=font)
        cy_cur += hl + gap

    shad_ss = mask_ss.filter(ImageFilter.GaussianBlur(radius=1.2 * ss))
    shad_arr = np.zeros((h_box, w_box, 4), dtype=np.uint8)
    shad_arr[:, :, 3] = (np.array(shad_ss, dtype=np.float32) * 0.6).astype(np.uint8)
    txt_rgba = Image.new("RGBA", (w_box, h_box), (242, 243, 245, 0))
    txt_rgba.putalpha(mask_ss)
    comp = Image.new("RGBA", (w_box, h_box), (0, 0, 0, 0))
    comp.alpha_composite(Image.fromarray(shad_arr, "RGBA"), (int(1.0 * ss), int(1.0 * ss)))
    comp.alpha_composite(txt_rgba, (0, 0))
    c1 = comp.resize((w_box // ss, h_box // ss), Image.Resampling.LANCZOS)
    img_pil.paste(c1, (int(slot.cx - c1.width // 2), int(slot.cy - c1.height // 2)), c1)


def draw_hotline_digits(
    img_pil: Image.Image,
    digits: str,
    spec: Tuple[int, int, int],
    font_path: str,
) -> None:
    if not digits:
        return
    cx, cy, font_sz = spec
    ss = 4
    w_box, h_box = 240 * ss, 42 * ss
    font = ImageFont.truetype(font_path, font_sz * ss)
    b = font.getbbox(digits)
    mask_ss = Image.new("L", (w_box, h_box), 0)
    ImageDraw.Draw(mask_ss).text(
        ((w_box - (b[2] - b[0])) // 2, (h_box - (b[3] - b[1])) // 2 - b[1]),
        digits,
        fill=246,
        font=font,
    )
    txt_rgba = Image.new("RGBA", (w_box, h_box), (245, 247, 246, 0))
    txt_rgba.putalpha(mask_ss)
    c1 = txt_rgba.resize((w_box // ss, h_box // ss), Image.Resampling.LANCZOS)
    img_pil.paste(c1, (int(cx - c1.width // 2), int(cy - c1.height // 2)), c1)


def draw_tiny_badge(
    img_pil: Image.Image,
    text: str,
    spec: Tuple[int, int, int],
    color_rgb: Tuple[int, int, int],
    font_path: str,
) -> None:
    cx, cy, font_sz = spec
    ss = 4
    w_box, h_box = 90 * ss, 26 * ss
    font = ImageFont.truetype(font_path, font_sz * ss)
    b = font.getbbox(text)
    mask_ss = Image.new("L", (w_box, h_box), 0)
    ImageDraw.Draw(mask_ss).text(
        ((w_box - (b[2] - b[0])) // 2, (h_box - (b[3] - b[1])) // 2 - b[1]),
        text,
        fill=255,
        font=font,
    )
    txt_rgba = Image.new("RGBA", (w_box, h_box), (*color_rgb, 0))
    txt_rgba.putalpha(mask_ss)
    c1 = txt_rgba.resize((w_box // ss, h_box // ss), Image.Resampling.LANCZOS)
    img_pil.paste(c1, (int(cx - c1.width // 2), int(cy - c1.height // 2)), c1)


# ==============================================================================
# RENDER UNIT, AUDIT QA, & CONTACT SHEET
# ==============================================================================
def safe_slug(text: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9]+", "_", text.strip()).strip("_")
    return slug or "Unit"


def render_unit(
    base_arr: np.ndarray,
    preset: Preset,
    code: str,
    title: str,
    quote: str,
    hotline: str,
    fonts: Dict[str, str],
    auto_clean: bool = False,
    blueprint_mask: Optional[np.ndarray] = None,
) -> np.ndarray:
    arr = base_arr.copy()
    if arr.shape != (CANVAS_SIZE, CANVAS_SIZE, 3):
        arr = np.array(
            Image.fromarray(arr, "RGB").resize((CANVAS_SIZE, CANVAS_SIZE), Image.Resampling.LANCZOS),
            dtype=np.uint8,
        )

    # Urutan aman: masking UV tertutup penuh dijalankan SEBELUM render teks
    if blueprint_mask is not None:
        arr[~blueprint_mask] = 0

    if auto_clean:
        arr = clean_base_for_preset(arr, preset)

    im = Image.fromarray(arr, "RGB")
    draw_metallic_serif(im, title, preset.front_slot, preset.is_v2, fonts["serif"])
    draw_rear_quote(im, quote, preset.rear_slot, fonts["italic"])
    draw_hotline_digits(im, hotline, preset.hotline_mid, fonts["sans_bold"])
    draw_hotline_digits(im, hotline, preset.hotline_bot, fonts["sans_bold"])

    if preset.badge_mid and code:
        draw_tiny_badge(im, code, preset.badge_mid, preset.badge_color, fonts["sans_bold"])
    if preset.badge_bot and code:
        draw_tiny_badge(im, code, preset.badge_bot, preset.badge_color, fonts["sans_bold"])

    return np.array(im, dtype=np.uint8)


def audit_unit(arr: np.ndarray, preset: Preset, code: str) -> List[str]:
    errors: List[str] = []
    if arr.ndim != 3 or arr.shape[:2] != (CANVAS_SIZE, CANVAS_SIZE) or arr.shape[2] not in (3, 4):
        errors.append(f"[{code}] Ukuran tidak valid: {arr.shape} (harus 2048x2048x3/4)")
        return errors

    rgb = arr[..., :3]
    y0, y1, x0, x1 = preset.ws_hole_box
    ws_zeros = int((rgb[y0:y1, x0:x1].max(axis=2) == 0).sum())
    if ws_zeros > 0:
        errors.append(f"[{code}] Terdeteksi {ws_zeros} piksel lubang hitam (0,0,0) di kaca depan.")

    for idx, (wy0, wy1, wx0, wx1) in enumerate(preset.wheel_arches, 1):
        w_max = int(rgb[wy0:wy1, wx0:wx1].max())
        if w_max > 0:
            errors.append(f"[{code}] Ruang roda #{idx} tidak hitam pekat (max RGB={w_max}).")

    return errors


def _gamma_boost(arr: np.ndarray, g: float = 2.0) -> np.ndarray:
    return np.clip(((arr.astype(np.float32) / 255.0) ** (1.0 / g)) * 255.0, 0, 255).astype(np.uint8)


def build_audit_sheet(items: Sequence[Tuple[str, Preset, np.ndarray]], out_path: str) -> None:
    if not items:
        return
    cols = min(len(items), 6)
    rows = (len(items) + cols - 1) // cols
    cell_w, cell_h = 310, 500
    sheet = Image.new("RGB", (cols * cell_w + 10, rows * cell_h + 10), (16, 16, 16))
    for k, (_code, preset, arr) in enumerate(items):
        r, c = divmod(k, cols)
        ox, oy = c * cell_w + 8, r * cell_h + 8
        wx0, wy0, wx1, wy1 = preset.audit_ws_crop
        rx0, ry0, rx1, ry1 = preset.audit_rq_crop
        hx0, hy0, hx1, hy1 = preset.audit_hot_crop
        ws = arr[wy0:wy1, wx0:wx1]
        rq = arr[ry0:ry1, rx0:rx1]
        ht = arr[hy0:hy1, hx0:hx1]
        sheet.paste(Image.fromarray(ws).resize((294, 130), Image.Resampling.LANCZOS), (ox, oy))
        sheet.paste(Image.fromarray(rq).resize((294, 118), Image.Resampling.LANCZOS), (ox, oy + 136))
        sheet.paste(Image.fromarray(ht).resize((294, 62), Image.Resampling.NEAREST), (ox, oy + 260))
        sheet.paste(Image.fromarray(_gamma_boost(ws)).resize((294, 84), Image.Resampling.LANCZOS), (ox, oy + 328))
        sheet.paste(Image.fromarray(_gamma_boost(rq)).resize((294, 78), Image.Resampling.LANCZOS), (ox, oy + 416))
    sheet.save(out_path, format="PNG")


# ==============================================================================
# PEMBACA ROSTER CSV / JSON & CEK DUPLIKAT
# ==============================================================================
def load_roster(path: str) -> List[Dict[str, str]]:
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(f"File roster tidak ditemukan: {path}")
    ext = p.suffix.lower()
    if ext == ".csv":
        with p.open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            return [
                {k.strip(): (v or "").strip() for k, v in row.items() if k}
                for row in reader
                if any((v or "").strip() for v in row.values())
            ]
    if ext == ".json":
        with p.open("r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            raise ValueError("Format JSON roster harus berupa array of objects.")
        return [{str(k).strip(): str(v or "").strip() for k, v in row.items()} for row in data]
    raise ValueError(f"Ekstensi roster tidak didukung: {ext} (gunakan .csv atau .json)")


def load_existing_titles_and_hotlines(path: str) -> Tuple[set, set]:
    """Baca daftar judul & hotline lama dari file .txt katalog MasterPack atau .csv."""
    titles, hotlines = set(), set()
    p = Path(path)
    if not p.is_file():
        return titles, hotlines
    if p.suffix.lower() == ".csv":
        for row in load_roster(path):
            if row.get("title"):
                titles.add(row["title"].lower())
            if row.get("hotline"):
                hotlines.add(row["hotline"])
    else:
        txt = p.read_text(encoding="utf-8", errors="ignore")
        for m in re.finditer(r"\[[A-Z0-9\-]+\]\s+([^|]+?)\s+\|.*?(08\d{2}-\d{4}-\d{4})", txt):
            titles.add(m.group(1).strip().lower())
            hotlines.add(m.group(2).strip())
    return titles, hotlines


# ==============================================================================
# SUBCOMMAND HANDLERS
# ==============================================================================
def cmd_list_presets(_args: argparse.Namespace) -> None:
    print(f"{'PRESET':<10} {'KAROSERI':<52} {'VARIAN'}")
    print("-" * 102)
    for p in PRESETS.values():
        print(f"{p.name:<10} {p.chassis:<52} {p.variant}")


def cmd_prepare_base(args: argparse.Namespace) -> None:
    preset = PRESETS[args.preset]
    src = np.array(Image.open(args.input).convert("RGB"))
    if src.shape != (CANVAS_SIZE, CANVAS_SIZE, 3):
        src = np.array(Image.fromarray(src).resize((CANVAS_SIZE, CANVAS_SIZE), Image.Resampling.LANCZOS))
    if args.blueprint:
        bp_mask = load_closed_uv_mask(args.blueprint, CANVAS_SIZE)
        src[~bp_mask] = 0
    cleaned = clean_base_for_preset(src, preset)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(cleaned, "RGB").save(out, format="PNG", compress_level=6)
    print(f"[OK] Blank base tersimpan: {out} (preset={preset.name}, {cleaned.shape[1]}x{cleaned.shape[0]} RGB)")


def cmd_single(args: argparse.Namespace) -> None:
    preset = PRESETS[args.preset]
    fonts = {
        "serif": resolve_font("serif", args.font_serif),
        "italic": resolve_font("italic", args.font_italic),
        "sans_bold": resolve_font("sans_bold", args.font_sans),
    }
    base_arr = np.array(Image.open(args.base).convert("RGB"))
    bp_mask = load_closed_uv_mask(args.blueprint, CANVAS_SIZE) if args.blueprint else None
    if args.transparent_glass and not args.blueprint:
        raise SystemExit("Flag --transparent-glass membutuhkan --blueprint <file_uv> untuk deteksi area kaca.")
    arr = render_unit(
        base_arr=base_arr,
        preset=preset,
        code=args.code,
        title=args.title,
        quote=args.quote,
        hotline=args.hotline,
        fonts=fonts,
        auto_clean=args.auto_clean,
        blueprint_mask=bp_mask,
    )
    errs = audit_unit(arr, preset, args.code)
    if errs and not args.allow_warnings:
        raise SystemExit("AUDIT GAGAL:\n  " + "\n  ".join(errs))
    for e in errs:
        print(f"[WARN] {e}")

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    if args.transparent_glass:
        glass_mask = load_glass_mask(args.blueprint, CANVAS_SIZE)
        out_arr = apply_transparent_glass(arr, glass_mask)
        Image.fromarray(out_arr, "RGBA").save(out, format="PNG", compress_level=4)
        print(f"[OK] Selesai: {out} ({out_arr.shape[1]}x{out_arr.shape[0]} RGBA Kaca Transparan)")
    else:
        Image.fromarray(arr, "RGB").save(out, format="PNG", compress_level=4)
        print(f"[OK] Selesai: {out} ({arr.shape[1]}x{arr.shape[0]} RGB Kaca Solid)")


def cmd_build(args: argparse.Namespace) -> None:
    rows = load_roster(args.roster)
    if not rows:
        raise SystemExit("File roster kosong.")

    fonts = {
        "serif": resolve_font("serif", args.font_serif),
        "italic": resolve_font("italic", args.font_italic),
        "sans_bold": resolve_font("sans_bold", args.font_sans),
    }
    print("Font aktif:")
    for k, v in fonts.items():
        print(f"  - {k:<10}: {v}")

    seen_codes: set = set()
    seen_titles: set = set()
    seen_hotlines: set = set()
    if args.existing_roster:
        ex_t, ex_h = load_existing_titles_and_hotlines(args.existing_roster)
        seen_titles.update(ex_t)
        seen_hotlines.update(ex_h)
        print(f"Cross-check aktif: {len(ex_t)} judul & {len(ex_h)} hotline lama dimuat.")

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    bases_dir = Path(args.bases_dir)
    base_cache: Dict[str, np.ndarray] = {}
    bp_cache: Dict[str, np.ndarray] = {}
    glass_cache: Dict[str, np.ndarray] = {}
    audit_items: List[Tuple[str, Preset, np.ndarray]] = []
    manifest_lines = [
        "==========================================================================",
        "  RACHMAN 7X TRANSPORTATION (#7xGank) - GENERATED LIVERY ROSTER           ",
        "  FORMAT: 100% KACA SOLID (RGB 24-BIT LOSSLESS PNG 2048x2048)             ",
        "==========================================================================",
        "",
    ]
    zip_entries: List[Tuple[str, bytes]] = []
    all_errors: List[str] = []

    for i, row in enumerate(rows, 1):
        code = row.get("code", f"UNIT-{i:02d}")
        preset_key = row.get("preset", "").lower()
        title = row.get("title", "")
        quote = row.get("quote", "")
        hotline = row.get("hotline", "")
        note = row.get("note", "")
        is_universal = row.get("universal", "").lower() in ("true", "1", "yes", "ya")

        if preset_key not in PRESETS:
            raise SystemExit(f"Baris {i} ({code}): preset '{preset_key}' tidak dikenal. Jalankan 'list-presets'.")
        if not title:
            raise SystemExit(f"Baris {i} ({code}): kolom 'title' wajib diisi.")

        if code.lower() in seen_codes:
            all_errors.append(f"[{code}] Kode unit duplikat!")
        if not is_universal and title.lower() in seen_titles:
            all_errors.append(f"[{code}] Julukan duplikat (sudah terpakai): '{title}'")
        if not is_universal and hotline and hotline in seen_hotlines:
            all_errors.append(f"[{code}] Hotline duplikat (sudah terpakai): '{hotline}'")
        seen_codes.add(code.lower())
        if not is_universal:
            seen_titles.add(title.lower())
            if hotline:
                seen_hotlines.add(hotline)

        preset = PRESETS[preset_key]
        base_path_str = row.get("base_image") or str(bases_dir / f"{preset_key}.png")
        if base_path_str not in base_cache:
            bp_file = Path(base_path_str)
            if not bp_file.is_file():
                raise SystemExit(
                    f"Base template tidak ditemukan: {bp_file}\n"
                    f"Siapkan file di {bases_dir}/ atau isi kolom 'base_image' di roster."
                )
            base_cache[base_path_str] = np.array(Image.open(bp_file).convert("RGB"))

        bp_mask = None
        bp_arg = row.get("blueprint") or args.blueprint or ""
        if bp_arg:
            if bp_arg not in bp_cache:
                bp_cache[bp_arg] = load_closed_uv_mask(bp_arg, CANVAS_SIZE)
            bp_mask = bp_cache[bp_arg]
        if args.transparent_glass and not bp_arg:
            raise SystemExit(
                f"Baris {i} ({code}): --transparent-glass butuh blueprint (--blueprint atau kolom 'blueprint' di roster)."
            )

        arr = render_unit(
            base_arr=base_cache[base_path_str],
            preset=preset,
            code=code,
            title=title,
            quote=quote,
            hotline=hotline,
            fonts=fonts,
            auto_clean=args.auto_clean,
            blueprint_mask=bp_mask,
        )
        errs = audit_unit(arr, preset, code)
        all_errors.extend(errs)

        custom_name = row.get("filename", "")
        suffix = "Kaca_Transparan" if args.transparent_glass else "Solid"
        fname = custom_name if custom_name else f"{code}_Rachman7X_{safe_slug(title)}_Reborn_AKAP_{suffix}.png"
        rel_path = f"{preset.folder}/{fname}"
        dest = out_dir / rel_path
        dest.parent.mkdir(parents=True, exist_ok=True)

        buf = io.BytesIO()
        if args.transparent_glass:
            if bp_arg not in glass_cache:
                glass_cache[bp_arg] = load_glass_mask(bp_arg, CANVAS_SIZE)
            out_arr = apply_transparent_glass(arr, glass_cache[bp_arg])
            Image.fromarray(out_arr, "RGBA").save(buf, format="PNG", compress_level=4)
        else:
            Image.fromarray(arr, "RGB").save(buf, format="PNG", compress_level=4)
        png_bytes = buf.getvalue()
        dest.write_bytes(png_bytes)
        zip_entries.append((rel_path, png_bytes))
        audit_items.append((code, preset, arr))

        tag = f" | {note}" if note else ""
        manifest_lines.append(f"{i:02d}. [{code}] {title:<25s} | {preset.name:<6s} | {hotline}{tag}")
        manifest_lines.append(f"    Quote: {quote}")
        print(f"  [OK] {rel_path} ({len(png_bytes)/1024/1024:.2f} MB)")

    if args.audit_sheet:
        build_audit_sheet(audit_items, args.audit_sheet)
        print(f"[OK] Audit contact sheet tersimpan: {args.audit_sheet}")

    manifest_text = "\n".join(manifest_lines)
    (out_dir / "DAFTAR_ARMADA.txt").write_text(manifest_text, encoding="utf-8")

    if all_errors:
        print("\n=== PERINGATAN / TEMUAN AUDIT ===")
        for e in all_errors:
            print(f"  - {e}")
        if not args.allow_warnings:
            raise SystemExit("\nBuild dihentikan karena temuan audit di atas (gunakan --allow-warnings jika ingin tetap ZIP).")

    if args.zip:
        comp = zipfile.ZIP_DEFLATED if args.deflate else zipfile.ZIP_STORED
        with zipfile.ZipFile(args.zip, "w", comp) as zf:
            zf.writestr("DAFTAR_ARMADA.txt", manifest_text.encode("utf-8"))
            for rel_path, png_bytes in zip_entries:
                zf.writestr(rel_path, png_bytes)
        sz_mb = Path(args.zip).stat().st_size / (1024 * 1024)
        print(f"[OK] ZIP selesai: {args.zip} ({len(zip_entries)} livery, {sz_mb:.2f} MB)")


def main(argv: Optional[Sequence[str]] = None) -> None:
    parser = argparse.ArgumentParser(
        prog="generate_livery.py",
        description="CLI Generator Livery Rachman 7X Transportation (2048x2048 RGB Kaca Solid)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list-presets", help="Tampilkan daftar preset sasis.")
    p_list.set_defaults(func=cmd_list_presets)

    p_prep = sub.add_parser("prepare-base", help="Bersihkan teks lama dari livery jadi blank base.")
    p_prep.add_argument("--preset", required=True, choices=sorted(PRESETS.keys()))
    p_prep.add_argument("--input", required=True, help="File PNG livery sumber (2048x2048).")
    p_prep.add_argument("--output", required=True, help="Path file blank base output.")
    p_prep.add_argument("--blueprint", help="Opsional: wireframe blueprint untuk masking UV tertutup.")
    p_prep.set_defaults(func=cmd_prepare_base)

    p_single = sub.add_parser("single", help="Generate 1 livery cepat dari terminal.")
    p_single.add_argument("--preset", required=True, choices=sorted(PRESETS.keys()))
    p_single.add_argument("--base", required=True, help="File PNG blank base / sumber.")
    p_single.add_argument("--code", required=True, help="Kode unit, mis. JB5-37.")
    p_single.add_argument("--title", required=True, help="Julukan kaca depan, mis. 'Creating God'.")
    p_single.add_argument("--quote", default="", help="Kutipan kaca belakang.")
    p_single.add_argument("--hotline", default="", help="Nomor hotline, mis. 0812-7707-0137.")
    p_single.add_argument("--output", required=True, help="File PNG output.")
    p_single.add_argument("--blueprint", help="Opsional: file wireframe blueprint.")
    p_single.add_argument("--auto-clean", action="store_true", help="Bersihkan teks lama di base otomatis.")
    p_single.add_argument("--transparent-glass", action="store_true", help="Opsional: ekspor RGBA kaca transparan (butuh --blueprint).")
    p_single.add_argument("--allow-warnings", action="store_true", help="Tetap simpan meski ada warning audit.")
    p_single.add_argument("--font-serif")
    p_single.add_argument("--font-italic")
    p_single.add_argument("--font-sans")
    p_single.set_defaults(func=cmd_single)

    p_build = sub.add_parser("build", help="Generate massal dari file roster CSV atau JSON.")
    p_build.add_argument("roster", help="Path file roster (.csv atau .json).")
    p_build.add_argument("--bases-dir", default="bases", help="Folder berisi blank base <preset>.png.")
    p_build.add_argument("--out-dir", default="output", help="Folder output PNG.")
    p_build.add_argument("--zip", help="Opsional: kemas seluruh hasil ke file .zip.")
    p_build.add_argument("--deflate", action="store_true", help="Gunakan ZIP_DEFLATED (default ZIP_STORED lebih cepat).")
    p_build.add_argument("--audit-sheet", help="Opsional: simpan contact sheet audit visual (.png).")
    p_build.add_argument("--existing-roster", help="Opsional: file katalog lama (.txt/.csv) untuk cek duplikat.")
    p_build.add_argument("--blueprint", help="Opsional: blueprint UV default untuk seluruh baris roster.")
    p_build.add_argument("--auto-clean", action="store_true", help="Bersihkan teks lama di base sebelum render.")
    p_build.add_argument("--transparent-glass", action="store_true", help="Opsional: ekspor RGBA kaca transparan (butuh blueprint).")
    p_build.add_argument("--allow-warnings", action="store_true", help="Tetap buat ZIP meski ada warning audit.")
    p_build.add_argument("--font-serif")
    p_build.add_argument("--font-italic")
    p_build.add_argument("--font-sans")
    p_build.set_defaults(func=cmd_build)

    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
