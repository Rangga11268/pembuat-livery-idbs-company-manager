#!/usr/bin/env python3
"""Generate 2 senior-designer editorial TikTok posters (9:16, 1080×1920).

Design direction grounded in motorsport/editorial poster craft (no SaaS cards,
no rounded pill badges, no numbered icon grids):
  - Poster 1 (Outro): Deep British Racing Green archival print, depth-layered
    oversized display type behind bleeding Scania K450 CB bus elevation,
    hairline metadata, uniform film/paper grain.
  - Poster 2 (Commission): Warm archival cream paper (#EFE9DC) Swiss motorsport
    grid, sharp staggered portfolio strips, hairline spec table, bold
    condensed crimson & obsidian typography, full-bleed dark CTA footer.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "output" / "TikTok_Posters"

SRC_R25_MASTER = BASE_DIR / "output_master" / "04_Skylander_R25_Tronton" / "R25-01_Rachman7X_Dear_God_Reborn_AKAP_Solid.png"
SRC_SCANIA = BASE_DIR / "output" / "04_Skylander_R25_Tronton_Chassis_Collab" / "R25-11_Strength_of_the_World_x_SCANIA_K450CB.png"
SRC_SPEC_PLUM = BASE_DIR / "output" / "04_Skylander_R25_Tronton_Dark_Special" / "R25-02_So_Far_Away_Special_MidnightPlum_Silver.png"
SRC_SDD_SRB = BASE_DIR / "output" / "03_Jetbus5_SDD_DoubleDecker_SRB_Motors" / "SDD-01_Rachman7X_Roman_Sky_Reborn_AKAP_SRB_Motors_Solid.png"
SRC_JB5 = BASE_DIR / "output_master" / "02_Jetbus5_SHD" / "JB5-01_Rachman7X_Hail_to_the_King_Reborn_AKAP_Solid.png"

W, H = 1080, 1920


def _font(style: str, size: int) -> ImageFont.FreeTypeFont:
    options = {
        "heavy": [
            "/usr/share/fonts/google-noto/NotoSans-Black.ttf",
            "/usr/share/fonts/msttcore/impact.ttf",
            "/usr/share/fonts/msttcore/arialbd.ttf",
            "/usr/share/fonts/google-noto/NotoSans-Bold.ttf",
        ],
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
        "serif_it": [
            "/usr/share/fonts/urw-base35/P052-Italic.otf",
            "/usr/share/fonts/urw-base35/P052-Roman.otf",
            "/usr/share/fonts/msttcore/georgiai.ttf",
            "/usr/share/fonts/msttcore/ariali.ttf",
        ],
        "serif": [
            "/usr/share/fonts/urw-base35/P052-Roman.otf",
            "/usr/share/fonts/msttcore/georgia.ttf",
            "/usr/share/fonts/dejavu-serif-fonts/DejaVuSerif.ttf",
        ],
    }
    for p in options[style]:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def _add_print_grain(img: Image.Image, strength: float = 5.5, seed: int = 42) -> Image.Image:
    """Apply uniform subtle film/paper grain across all layers to unify the print."""
    rng = np.random.default_rng(seed)
    arr = np.array(img.convert("RGB"), dtype=np.float32)
    noise = rng.normal(0.0, strength, size=(arr.shape[0], arr.shape[1], 1)).astype(np.float32)
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, "RGB")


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
    tw, th = x1 - x0, y1 - y0
    scale = min(tw / im.width, th / im.height)
    nw, nh = max(1, int(round(im.width * scale))), max(1, int(round(im.height * scale)))
    r = im.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas.paste(r, (x0 + (tw - nw) // 2, y0 + (th - nh) // 2), r)


def _draw_tracked_text(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill,
    tracking: float = 3.0,
    align: str = "left",
) -> None:
    widths = [draw.textbbox((0, 0), ch, font=font)[2] - draw.textbbox((0, 0), ch, font=font)[0] for ch in text]
    total = sum(widths) + tracking * max(0, len(text) - 1)
    if align == "center":
        cx = x - total / 2.0
    elif align == "right":
        cx = x - total
    else:
        cx = float(x)
    for ch, cw in zip(text, widths):
        draw.text((cx, y), ch, font=font, fill=fill, anchor="lm")
        cx += cw + tracking


def _cover_crop(path: Path, crop_box: tuple[int, int, int, int], tw: int, th: int) -> Image.Image:
    im = Image.open(path).convert("RGB").crop(crop_box)
    sr, dr = im.width / im.height, tw / th
    if sr > dr:
        nw = int(im.height * dr)
        left = (im.width - nw) // 2
        im = im.crop((left, 0, left + nw, im.height))
    else:
        nh = int(im.width / dr)
        top = (im.height - nh) // 2
        im = im.crop((0, top, im.width, top + nh))
    return im.resize((tw, th), Image.Resampling.LANCZOS)


def _vignette_bg(base_rgb: tuple[int, int, int], center_rgb: tuple[int, int, int], cy_ratio: float = 0.42) -> Image.Image:
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = (xx - W * 0.5) / (W * 0.65)
    dy = (yy - H * cy_ratio) / (H * 0.55)
    d = np.clip(np.sqrt(dx * dx + dy * dy), 0.0, 1.0)
    t = (d ** 1.35)[..., None]
    c0 = np.array(center_rgb, dtype=np.float32)
    c1 = np.array(base_rgb, dtype=np.float32)
    arr = np.clip(c0 * (1.0 - t) + c1 * t, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, "RGB").convert("RGBA")


def build_outro_poster(wing: Image.Image) -> Path:
    """Editorial British Racing Green motorsport outro poster (9:16)."""
    cream = (242, 236, 224)
    gold = (218, 174, 72)
    crimson = (196, 28, 38)
    muted = (176, 186, 178)

    img = _vignette_bg((9, 20, 15), (22, 56, 40), cy_ratio=0.40)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)

    # 1. Architectural diagonal crimson + gold speed bands behind hero bus
    od.polygon([(0, 860), (W, 560), (W, 690), (0, 990)], fill=(*crimson, 215))
    od.polygon([(0, 1002), (W, 702), (W, 712), (0, 1012)], fill=(*gold, 235))

    # 2. Oversized depth-layered display typography tucked BEHIND the bus
    f_bg_huge = _font("heavy", 360)
    od.text((W // 2, 470), "7X", font=f_bg_huge, fill=(242, 236, 224, 24), anchor="mm")
    od.text((W // 2, 1015), "GANK", font=_font("heavy", 240), fill=(242, 236, 224, 18), anchor="mm")

    img = Image.alpha_composite(img, ov)
    d = ImageDraw.Draw(img)

    # 3. Top editorial letterbox hairline metadata
    f_meta = _font("bold", 18)
    _draw_tracked_text(d, 58, 118, "PO RACHMAN 7X TRANSPORTATION", f_meta, cream, tracking=4.0, align="left")
    _draw_tracked_text(d, W - 58, 118, "IDBS  /  VOL. 01", f_meta, gold, tracking=4.0, align="right")
    d.line([(58, 146), (W - 58, 146)], fill=(*gold, 150), width=2)

    # Subtle small serif eyebrow + 7X wing
    _paste_fit(img, wing, (W // 2 - 58, 198, W // 2 + 58, 274))
    _draw_tracked_text(d, W // 2, 308, "OFFICIAL LIVERY ARCHIVE  •  #7xGANK", _font("med", 19), muted, tracking=4.2, align="center")

    # 4. Hero bus render — BLEEDING with slight dynamic tilt & keeping full Griffin visible
    bus_strip = _cover_crop(SRC_SCANIA, (0, 812, 1980, 1265), 1070, 290).convert("RGBA")
    # Crisp 2px cream trim on top & bottom only (like a magazine spread bleed)
    bd = ImageDraw.Draw(bus_strip)
    bd.rectangle([0, 0, bus_strip.width, 3], fill=(*gold, 255))
    bd.rectangle([0, bus_strip.height - 4, bus_strip.width, bus_strip.height], fill=(*cream, 255))
    # Rotate subtly for motorsport diagonal energy
    bus_rot = bus_strip.rotate(3.6, resample=Image.Resampling.BICUBIC, expand=True)
    # Soft dark drop shadow
    sh = Image.new("RGBA", bus_rot.size, (0, 0, 0, 0))
    sh_alpha = bus_rot.split()[3].point(lambda a: int(a * 0.55))
    sh.paste((0, 0, 0, 255), (0, 0), sh_alpha)
    bx = (W - bus_rot.width) // 2
    by = 540
    img.alpha_composite(sh, (bx, by + 22))
    img.alpha_composite(bus_rot, (bx, by))

    # Micro caption anchored flush right beneath the angled bus
    d = ImageDraw.Draw(img)
    _draw_tracked_text(d, W - 58, 954, "FEATURED  —  R25-11  ×  SCANIA K450 CB", _font("bold", 17), gold, tracking=3.2, align="right")

    # 5. Editorial Typography Outro (ZERO boxes, pure scale contrast!)
    d.line([(58, 1044), (170, 1044)], fill=crimson, width=5)
    d.text((58, 1138), "FOLLOW", font=_font("heavy", 128), fill=cream, anchor="lm")
    d.text((62, 1246), "for the next", font=_font("serif_it", 62), fill=gold, anchor="lm")
    d.text((58, 1362), "DROP.", font=_font("heavy", 136), fill=cream, anchor="lm")

    # Short editorial subline
    d.text((60, 1468), "Armada baru, livery special edition, dan kolaborasi sasis", font=_font("med", 26), fill=muted, anchor="lm")
    d.text((60, 1506), "dirilis rutin setiap minggu.", font=_font("med", 26), fill=muted, anchor="lm")

    # 6. Hairline action footer (inspired by Ferrari SF90 spec footer)
    d.line([(58, 1618), (W - 58, 1618)], fill=(*cream, 95), width=2)
    actions = "LIKE   |   SAVE   |   KOMEN REQUEST   |   SHARE"
    _draw_tracked_text(d, W // 2, 1666, actions, _font("bold", 22), cream, tracking=3.0, align="center")
    d.line([(58, 1714), (W - 58, 1714)], fill=(*cream, 95), width=2)

    # Bottom corner micro-metadata
    _draw_tracked_text(d, 58, 1782, "2048 × 2048 HD READY", _font("med", 17), muted, tracking=3.5, align="left")
    _draw_tracked_text(d, W - 58, 1782, "NEXT  /  R25 SPECIAL", _font("bold", 17), gold, tracking=3.5, align="right")

    final = _add_print_grain(img, strength=5.0, seed=7)
    out_path = OUT_DIR / "TikTok_Outro_Follow_7xGank.png"
    final.save(out_path, "PNG")
    return out_path


def build_commission_poster(wing: Image.Image) -> Path:
    """Swiss Motorsport archival warm-cream commission poster (9:16)."""
    paper = (239, 233, 220)
    ink = (20, 23, 26)
    crimson = (184, 24, 34)
    green = (20, 58, 41)
    stone = (96, 92, 84)

    img = Image.new("RGBA", (W, H), (*paper, 255))
    d = ImageDraw.Draw(img)

    # Subtle outer frame registration lines (keep center text & table completely clean!)
    for gx in (58, W - 58):
        d.line([(gx, 88), (gx, 1690)], fill=(20, 23, 26, 26), width=1)

    # Top editorial masthead
    f_meta = _font("bold", 18)
    _draw_tracked_text(d, 58, 114, "BESPOKE LIVERY STUDIO", f_meta, ink, tracking=4.0, align="left")
    _draw_tracked_text(d, W - 58, 114, "OPEN ORDER  /  2026", f_meta, crimson, tracking=4.0, align="right")
    d.rectangle([58, 140, W - 58, 144], fill=ink)
    d.rectangle([58, 148, 280, 152], fill=crimson)

    # Giant brutalist headline (pure typography, zero pill badges)
    d.text((54, 254), "CUSTOM", font=_font("heavy", 150), fill=ink, anchor="lm")
    d.text((54, 392), "LIVERY.", font=_font("heavy", 156), fill=crimson, anchor="lm")
    d.text((62, 478), "Presisi UV untuk IDBS & Bus Simulator — siap pasang.", font=_font("serif_it", 34), fill=green, anchor="lm")

    # 3. Sharp staggered print-collage portfolio strips (ZERO rounded boxes!)
    def _paste_print_strip(src_path: Path, crop_box: tuple[int, int, int, int], box: tuple[int, int, int, int], tag: str) -> None:
        x0, y0, x1, y1 = box
        tw, th = x1 - x0, y1 - y0
        # Hard graphic offset shadow (print poster style)
        d.rectangle([x0 + 8, y0 + 8, x1 + 8, y1 + 8], fill=(20, 23, 26, 255))
        strip = _cover_crop(src_path, crop_box, tw, th)
        img.paste(strip, (x0, y0))
        d.rectangle([x0, y0, x1, y1], outline=ink, width=3)
        _draw_tracked_text(d, x0 + 2, y1 + 22, tag, _font("bold", 15), ink, tracking=2.6, align="left")

    # Full-width hero strip (R25 × Scania K450 CB)
    _paste_print_strip(SRC_SCANIA, (20, 812, 1980, 1265), (58, 522, W - 58, 724), "01  /  R25 TRONTON  ×  SCANIA K450 CB")
    # Tall portrait front windshield showing custom JULUKAN (Hail to the King)
    _paste_print_strip(SRC_JB5, (15, 25, 460, 585), (58, 764, 304, 1072), "02  /  JULUKAN DEPAN")
    # Right stack: JB5 SHD + R25 Special + SDD Sponsor
    _paste_print_strip(SRC_JB5, (10, 770, 2030, 1320), (330, 764, W - 58, 902), "03  /  JETBUS 5 SHD")
    _paste_print_strip(SRC_SPEC_PLUM, (20, 812, 1980, 1265), (330, 938, 662, 1072), "04  /  SPECIAL EDITION")
    _paste_print_strip(SRC_SDD_SRB, (50, 770, 1960, 1285), (688, 938, W - 58, 1072), "05  /  SDD SPONSOR")

    # 4. Swiss Hairline Specification Table (NO cards, NO borders!)
    table_top = 1148
    d.rectangle([58, table_top, W - 58, table_top + 4], fill=ink)
    rows = [
        ("BODI", "JB5 SHD  /  JB5 SDD  /  R25 TRONTON  /  JB3  /  SR2"),
        ("CUSTOM", "NAMA PO  /  JULUKAN  /  LIRIK  /  SASIS  /  SPONSOR"),
        ("FILE", "PNG 2048×2048 HD  /  SIAP PASANG  /  ARSIP ZIP"),
        ("REVISI", "PREVIEW RAPI & PENYESUAIAN SEBELUM FINAL"),
    ]
    ry = table_top
    for label, value in rows:
        d.text((58, ry + 48), label, font=_font("bold", 20), fill=crimson, anchor="lm")
        d.text((238, ry + 48), value, font=_font("bold", 22), fill=ink, anchor="lm")
        ry += 92
        d.line([(58, ry), (W - 58, ry)], fill=(20, 23, 26, 75), width=2)

    # Small wing mark + tagline centered in breathing space above CTA
    _paste_fit(img, wing, (58, 1588, 146, 1646))
    _draw_tracked_text(d, 168, 1618, "PO RACHMAN 7X  •  #7xGANK", _font("bold", 19), stone, tracking=3.5, align="left")

    # 5. Full-bleed solid obsidian editorial CTA band (no rounded pill!)
    d.rectangle([0, 1690, W, H], fill=ink)
    d.rectangle([0, 1690, W, 1698], fill=crimson)
    d.text((W // 2, 1776), "DM TIKTOK", font=_font("heavy", 64), fill=paper, anchor="mm")
    _draw_tracked_text(d, W // 2, 1844, "KONSULTASI KONSEP & ESTIMASI HARGA VIA DM", _font("med", 20), (218, 174, 72), tracking=3.2, align="center")

    final = _add_print_grain(img, strength=6.0, seed=19)
    out_path = OUT_DIR / "TikTok_Jasa_Custom_Livery.png"
    final.save(out_path, "PNG")
    return out_path


def build_pricelist_poster(wing: Image.Image) -> Path:
    """Swiss Motorsport archival warm-cream Price List poster (9:16, 1080×1920)."""
    paper = (239, 233, 220)
    ink = (20, 23, 26)
    crimson = (184, 24, 34)
    green = (20, 58, 41)
    stone = (96, 92, 84)
    gold = (218, 174, 72)

    img = Image.new("RGBA", (W, H), (*paper, 255))
    d = ImageDraw.Draw(img)

    # Subtle outer frame registration lines
    for gx in (58, W - 58):
        d.line([(gx, 88), (gx, 1690)], fill=(20, 23, 26, 26), width=1)

    # Top editorial masthead
    f_meta = _font("bold", 18)
    _draw_tracked_text(d, 58, 114, "BESPOKE LIVERY STUDIO", f_meta, ink, tracking=4.0, align="left")
    _draw_tracked_text(d, W - 58, 114, "PRICE LIST  /  2026", f_meta, crimson, tracking=4.0, align="right")
    d.rectangle([58, 140, W - 58, 144], fill=ink)
    d.rectangle([58, 148, 280, 152], fill=crimson)

    # Brutalist editorial title
    d.text((54, 250), "PRICE", font=_font("heavy", 146), fill=ink, anchor="lm")
    d.text((54, 384), "LIST.", font=_font("heavy", 150), fill=crimson, anchor="lm")
    d.text((62, 468), "Harga ramah, file HD 2048×2048, siap pasang di game.", font=_font("serif_it", 32), fill=green, anchor="lm")

    # Small clean showcase strip (R25 Scania K450 CB)
    strip = _cover_crop(SRC_SCANIA, (20, 812, 1980, 1265), W - 116, 170)
    d.rectangle([64, 514, W - 52, 684], fill=ink)
    img.paste(strip, (58, 508))
    d.rectangle([58, 508, W - 58, 678], outline=ink, width=3)

    # Main pricing table (2 bold tiers focused on Rp5K Full Custom)
    ty = 736
    d.rectangle([58, ty, W - 58, ty + 4], fill=ink)

    tiers = [
        (
            "01  /  FULL CUSTOM",
            "Rp5K",
            "/ UNIT",
            "Sudah termasuk nama PO, warna, motif custom, julukan, lirik,\nhotline, logo sasis (Scania/Mercy) & sponsor.",
            crimson,
        ),
        (
            "02  /  PAKET ARMADA",
            "Rp30K",
            "/ 10 UNIT",
            "Hemat 40% (cuma Rp3K/unit) · Bebas beda julukan tiap unit\nsudah dikemas arsip ZIP rapi siap pasang.",
            green,
        ),
    ]
    for tag, price, unit, desc, accent in tiers:
        _draw_tracked_text(d, 58, ty + 48, tag, _font("bold", 23), accent, tracking=3.2, align="left")
        d.text((58, ty + 132), price, font=_font("heavy", 96), fill=ink, anchor="lm")
        unit_x = 342 if len(price) <= 4 else 388
        d.text((unit_x, ty + 146), unit, font=_font("bold", 26), fill=accent, anchor="lm")
        for li, line in enumerate(desc.split("\n")):
            d.text((58, ty + 216 + li * 36), line, font=_font("med", 24), fill=stone, anchor="lm")
        ty += 312
        d.line([(58, ty), (W - 58, ty)], fill=(20, 23, 26, 95), width=2)

    # Compact Add-ons row
    ty += 48
    _draw_tracked_text(d, 58, ty, "ADD-ON OPSIONAL", _font("bold", 20), crimson, tracking=3.2, align="left")
    ty += 56
    d.text((58, ty), "Revisi Total", font=_font("bold", 28), fill=ink, anchor="lm")
    d.text((W - 58, ty), "Rp3K / unit", font=_font("bold", 28), fill=ink, anchor="rm")
    ty += 62
    d.line([(58, ty), (W - 58, ty)], fill=(20, 23, 26, 65), width=2)

    # Body support line + note
    ty += 40
    _draw_tracked_text(d, 58, ty, "BODI  :  JB5 SHD  /  SDD  /  R25  /  MEDIUM  /  JB3  /  SR2", _font("bold", 19), green, tracking=2.0, align="left")
    _paste_fit(img, wing, (58, 1612, 134, 1662))
    _draw_tracked_text(d, 152, 1638, "REVISI KECIL GRATIS 1×  •  PREVIEW SEBELUM FINAL", _font("bold", 17), stone, tracking=2.4, align="left")

    # Full-bleed solid obsidian CTA footer (consistent with Commission poster)
    d.rectangle([0, 1690, W, H], fill=ink)
    d.rectangle([0, 1690, W, 1698], fill=crimson)
    d.text((W // 2, 1776), "DM TIKTOK", font=_font("heavy", 64), fill=paper, anchor="mm")
    _draw_tracked_text(d, W // 2, 1844, "KIRIM TIPE BUS & KONSEP KAMU VIA DM", _font("med", 20), gold, tracking=3.2, align="center")

    final = _add_print_grain(img, strength=6.0, seed=31)
    out_path = OUT_DIR / "TikTok_PriceList_Custom_Livery.png"
    final.save(out_path, "PNG")
    return out_path


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    wing = _extract_7x_wing()
    p1 = build_outro_poster(wing)
    p2 = build_commission_poster(wing)
    p3 = build_pricelist_poster(wing)
    print(f"[OK] {p1}")
    print(f"[OK] {p2}")
    print(f"[OK] {p3}")


if __name__ == "__main__":
    main()
