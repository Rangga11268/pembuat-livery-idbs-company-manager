#!/usr/bin/env python3
"""Apply Scania Griffin + #ScaniaTransJawa + Scania shield/badge to ALL 22 R25 units.

Sources:
  - R25-01..15 from output_master/04_Skylander_R25_Tronton/
  - R25-16..17 from output/04_Skylander_R25_Tronton/
  - R25-18..22 freshly generated via generate_livery.py from roster_r25_griffin_5.csv

Outputs:
  - Folder: output/04_Skylander_R25_Tronton_Full_22_Scania_Griffin/
  - ZIP:    Rachman7X_R25_FULL_22_Armada_Scania_TransJawa.zip
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent
MASTER_DIR = BASE_DIR / "output_master" / "04_Skylander_R25_Tronton"
PREV_NEW_DIR = BASE_DIR / "output" / "04_Skylander_R25_Tronton"
ROSTER_5 = BASE_DIR / "roster_r25_griffin_5.csv"
TMP_5_DIR = BASE_DIR / "output" / "_tmp_r25_18_22_base"
OUT_DIR = BASE_DIR / "output" / "04_Skylander_R25_Tronton_Full_22_Scania_Griffin"
ZIP_PATH = BASE_DIR / "Rachman7X_R25_FULL_22_Armada_Scania_TransJawa.zip"

GRIFFIN_R_PATH = BASE_DIR / "sponsors" / "scania" / "scania_griffin_right.png"
GRIFFIN_L_PATH = BASE_DIR / "sponsors" / "scania" / "scania_griffin_left.png"


def _find_font(variant: str = "bold") -> str:
    options = {
        "bold": [
            "/usr/share/fonts/google-noto/NotoSans-Bold.ttf",
            "/usr/share/fonts/msttcore/arialbd.ttf",
            "/usr/share/fonts/liberation-sans/LiberationSans-Bold.ttf",
            "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf",
        ],
        "bold_italic": [
            "/usr/share/fonts/msttcore/arialbi.ttf",
            "/usr/share/fonts/liberation-sans/LiberationSans-BoldItalic.ttf",
            "/usr/share/fonts/google-noto/NotoSans-BoldItalic.ttf",
            "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-BoldOblique.ttf",
        ],
    }
    for c in options[variant]:
        if Path(c).exists():
            return c
    return "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf"


def _paste_fit(canvas: Image.Image, im: Image.Image, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    tw, th = max(1, x1 - x0), max(1, y1 - y0)
    scale = min(tw / im.width, th / im.height)
    nw, nh = max(1, int(round(im.width * scale))), max(1, int(round(im.height * scale)))
    r = im.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas.paste(r, (x0 + (tw - nw) // 2, y0 + (th - nh) // 2), r)


def _make_scania_round_badge(griffin_r: Image.Image, size: int = 128) -> Image.Image:
    """Create a crisp circular Scania-style shield emblem using the real extracted Griffin."""
    badge = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(badge)
    c = size // 2
    d.ellipse([2, 2, size - 3, size - 3], fill=(238, 242, 248, 255))        # Silver outer rim
    d.ellipse([8, 8, size - 9, size - 9], fill=(12, 34, 78, 255))           # Scania Navy ring
    d.ellipse([16, 16, size - 17, size - 17], outline=(232, 238, 246, 255), width=2)
    pad = int(size * 0.19)
    _paste_fit(badge, griffin_r, (pad, pad, size - pad, size - pad))
    return badge


def _ensure_new_5_bases() -> list[Path]:
    if TMP_5_DIR.exists():
        shutil.rmtree(TMP_5_DIR)
    subprocess.run(
        [
            sys.executable,
            str(BASE_DIR / "generate_livery.py"),
            "build",
            str(ROSTER_5),
            "--bases-dir",
            str(BASE_DIR / "bases"),
            "--out-dir",
            str(TMP_5_DIR),
            "--existing-roster",
            str(BASE_DIR / "DAFTAR_MASTER_ARMADA_RACHMAN7X_ALL_IN_ONE.txt"),
            "--allow-warnings",
        ],
        check=True,
    )
    sub = TMP_5_DIR / "04_Skylander_R25_Tronton"
    return sorted((sub if sub.exists() else TMP_5_DIR).glob("R25-*.png"))


def _apply_decal(
    src_path: Path,
    dst_path: Path,
    griff_r: Image.Image,
    griff_l: Image.Image,
    scania_badge: Image.Image,
    f_bi: ImageFont.FreeTypeFont,
    f_b: ImageFont.FreeTypeFont,
    f_s: ImageFont.FreeTypeFont,
) -> None:
    im = Image.open(src_path).convert("RGB")
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # 1. Rear pillar Scania Griffin (facing forward, factory base untouched!)
    _paste_fit(ov, griff_r, (36, 824, 368, 1252))
    _paste_fit(ov, griff_l, (1662, 1564, 1994, 1992))

    # 2. Side window decals: "#ScaniaTransJawa" + circular Scania logo + "SCANIA K450 CB"
    # Upper side empty glass pane: x=602..865, y=820..958
    # Lower side empty glass area above facility icons: x=1198..1425, y=1568..1660
    placements = [
        # (cx, y_hashtag, y_badge_cy, badge_size, text_x, is_upper)
        (733, 862, 912, 42, 748, True),
        (1312, 1598, 1638, 34, 1326, False),
    ]
    for cx, yh, yb, bsz, tx, is_upper in placements:
        # Subtle dark drop-shadow behind text for crisp readability on glass reflection
        d.text((cx + 1, yh + 1), "#ScaniaTransJawa", font=f_bi, fill=(0, 0, 0, 190), anchor="mm")
        d.text((cx, yh), "#ScaniaTransJawa", font=f_bi, fill=(248, 250, 252, 255), anchor="mm")

        # Scania circular badge + SCANIA K450 CB row
        label_font = f_b if is_upper else f_s
        label_text = "SCANIA K450 CB"
        tb = d.textbbox((0, 0), label_text, font=label_font)
        tw = tb[2] - tb[0]
        gap = 7
        total_w = bsz + gap + tw
        start_x = cx - total_w // 2
        b_small = scania_badge.resize((bsz, bsz), Image.Resampling.LANCZOS)
        ov.paste(b_small, (start_x, yb - bsz // 2), b_small)
        ltx = start_x + bsz + gap
        d.text((ltx + 1, yb + 1), label_text, font=label_font, fill=(0, 0, 0, 190), anchor="lm")
        d.text((ltx, yb), label_text, font=label_font, fill=(248, 250, 252, 255), anchor="lm")

    im.paste(ov, (0, 0), ov)
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    im.save(dst_path, "PNG")


def main() -> None:
    griff_r = Image.open(GRIFFIN_R_PATH).convert("RGBA")
    griff_l = Image.open(GRIFFIN_L_PATH).convert("RGBA")
    scania_badge = _make_scania_round_badge(griff_r, size=128)

    f_bi = ImageFont.truetype(_find_font("bold_italic"), 22)
    f_b = ImageFont.truetype(_find_font("bold"), 17)
    f_s = ImageFont.truetype(_find_font("bold"), 15)

    sources = (
        sorted(MASTER_DIR.glob("R25-*.png"))
        + sorted(PREV_NEW_DIR.glob("R25-*.png"))
        + _ensure_new_5_bases()
    )
    if len(sources) != 22:
        print(f"[WARN] Expected 22 R25 sources, found {len(sources)}")

    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    saved: list[Path] = []
    for src in sources:
        out_name = src.name.replace("_Solid.png", "_Scania_TransJawa_Griffin_Solid.png")
        dst = OUT_DIR / out_name
        _apply_decal(src, dst, griff_r, griff_l, scania_badge, f_bi, f_b, f_s)
        saved.append(dst)
        print(f"[OK] {out_name}")

    # Clean up temporary generated bases
    if TMP_5_DIR.exists():
        shutil.rmtree(TMP_5_DIR)

    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_STORED) as zf:
        for f in saved:
            zf.write(f, arcname=f.name)
    print(f"[OK] Packaged {len(saved)} R25 units -> {ZIP_PATH}")


if __name__ == "__main__":
    main()
