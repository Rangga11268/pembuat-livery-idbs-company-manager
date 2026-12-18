#!/usr/bin/env python3
"""
Rachman 7X Livery Studio — Local Web GUI Server
================================================
Stdlib HTTP server wrapping generate_livery.py for live 2048x2048 preview,
single-unit export, batch CSV/JSON ZIP build, and blank-base preparation.
"""

from __future__ import annotations

import argparse
import base64
import io
import json
import mimetypes
import os
import threading
import urllib.parse
import webbrowser
import zipfile
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image

import generate_livery as gl

ROOT_DIR = Path(__file__).resolve().parent
WEB_DIR = ROOT_DIR / "web"
BASES_DIR = ROOT_DIR / "bases"
OUT_DIR = ROOT_DIR / "output"
MASTER_TXT = ROOT_DIR / "DAFTAR_MASTER_ARMADA_RACHMAN7X_ALL_IN_ONE.txt"

_CACHE_LOCK = threading.Lock()
_BASE_CACHE: Dict[str, np.ndarray] = {}
_BP_MASK_CACHE: Dict[str, np.ndarray] = {}
_GLASS_MASK_CACHE: Dict[str, np.ndarray] = {}
_FONTS_CACHE: Optional[Dict[str, str]] = None
_EXISTING_CACHE: Optional[Tuple[set, set]] = None


def _get_fonts() -> Dict[str, str]:
    global _FONTS_CACHE
    with _CACHE_LOCK:
        if _FONTS_CACHE is None:
            _FONTS_CACHE = {
                "serif": gl.resolve_font("serif"),
                "italic": gl.resolve_font("italic"),
                "sans_bold": gl.resolve_font("sans_bold"),
            }
        return _FONTS_CACHE


def _get_existing() -> Tuple[set, set]:
    global _EXISTING_CACHE
    with _CACHE_LOCK:
        if _EXISTING_CACHE is None:
            if MASTER_TXT.is_file():
                _EXISTING_CACHE = gl.load_existing_titles_and_hotlines(str(MASTER_TXT))
            else:
                _EXISTING_CACHE = (set(), set())
        return _EXISTING_CACHE


def _load_base(path: Path) -> np.ndarray:
    key = str(path.resolve())
    with _CACHE_LOCK:
        if key not in _BASE_CACHE:
            _BASE_CACHE[key] = np.array(Image.open(path).convert("RGB"))
        return _BASE_CACHE[key]


def _load_bp_masks(bp_path: str) -> Tuple[np.ndarray, np.ndarray]:
    key = str(Path(bp_path).resolve())
    with _CACHE_LOCK:
        if key not in _BP_MASK_CACHE:
            _BP_MASK_CACHE[key] = gl.load_closed_uv_mask(key, gl.CANVAS_SIZE)
        if key not in _GLASS_MASK_CACHE:
            _GLASS_MASK_CACHE[key] = gl.load_glass_mask(key, gl.CANVAS_SIZE)
        return _BP_MASK_CACHE[key], _GLASS_MASK_CACHE[key]


def _resolve_safe_path(rel_or_abs: str) -> Path:
    p = Path(rel_or_abs)
    if not p.is_absolute():
        p = ROOT_DIR / p
    return p.resolve()


def _list_blueprints() -> List[Dict[str, str]]:
    items: List[Dict[str, str]] = []
    bahan_dir = ROOT_DIR.parent / "BAHAN"
    for folder, prefix in ((ROOT_DIR / "blueprints", "blueprints"), (bahan_dir, "../BAHAN")):
        if not folder.is_dir():
            continue
        for f in sorted(folder.iterdir()):
            if f.is_file() and f.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
                items.append({"label": f"{prefix}/{f.name}", "path": str(f.resolve())})
    return items


def _render_from_payload(data: Dict[str, Any]) -> Tuple[np.ndarray, gl.Preset, List[str], List[str], bool]:
    preset_key = str(data.get("preset", "jb5_v1")).lower()
    if preset_key not in gl.PRESETS:
        raise ValueError(f"Unknown preset: {preset_key}")
    preset = gl.PRESETS[preset_key]

    code = str(data.get("code", "")).strip() or "UNIT-01"
    title = str(data.get("title", "")).strip() or "RACHMAN 7X"
    quote = str(data.get("quote", "")).strip()
    hotline = str(data.get("hotline", "")).strip()
    is_universal = bool(data.get("universal", False))
    auto_clean = bool(data.get("auto_clean", False))
    transparent = bool(data.get("transparent_glass", False))
    bp_str = str(data.get("blueprint", "")).strip()

    base_str = str(data.get("base_image", "")).strip()
    base_path = _resolve_safe_path(base_str) if base_str else (BASES_DIR / f"{preset_key}.png")
    if not base_path.is_file():
        raise FileNotFoundError(f"Base image not found: {base_path}")

    bp_mask = None
    glass_mask = None
    if bp_str:
        bp_path = _resolve_safe_path(bp_str)
        if not bp_path.is_file():
            raise FileNotFoundError(f"Blueprint not found: {bp_path}")
        bp_mask, glass_mask = _load_bp_masks(str(bp_path))
    elif transparent:
        raise ValueError("Transparent glass export requires a UV blueprint.")

    arr = gl.render_unit(
        base_arr=_load_base(base_path),
        preset=preset,
        code=code,
        title=title,
        quote=quote,
        hotline=hotline,
        fonts=_get_fonts(),
        auto_clean=auto_clean,
        blueprint_mask=bp_mask,
    )
    audit_errs = gl.audit_unit(arr, preset, code)

    dup_warnings: List[str] = []
    if not is_universal:
        ex_titles, ex_hotlines = _get_existing()
        if title.lower() in ex_titles:
            dup_warnings.append(f"Title already used in master roster: '{title}'")
        if hotline and hotline in ex_hotlines:
            dup_warnings.append(f"Hotline already used in master roster: '{hotline}'")

    if transparent and glass_mask is not None:
        arr = gl.apply_transparent_glass(arr, glass_mask)

    return arr, preset, audit_errs, dup_warnings, transparent


def _encode_png(arr: np.ndarray, transparent: bool) -> bytes:
    buf = io.BytesIO()
    mode = "RGBA" if transparent else "RGB"
    Image.fromarray(arr, mode).save(buf, format="PNG", compress_level=4)
    return buf.getvalue()


class StudioHandler(BaseHTTPRequestHandler):
    server_version = "Rachman7XStudio/1.0"

    def log_message(self, format: str, *args: Any) -> None:
        # Keep console quiet unless error
        pass

    def _send_json(self, payload: Any, status: int = HTTPStatus.OK) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_bytes(self, data: bytes, content_type: str, download_name: Optional[str] = None) -> None:
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        if download_name:
            self.send_header("Content-Disposition", f'attachment; filename="{download_name}"')
        self.end_headers()
        self.wfile.write(data)

    def _read_json(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        return json.loads(raw.decode("utf-8"))

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/api/presets":
            presets = []
            for key, p in gl.PRESETS.items():
                presets.append({
                    "name": p.name,
                    "chassis": p.chassis,
                    "variant": p.variant,
                    "folder": p.folder,
                    "is_v2": p.is_v2,
                    "has_base": (BASES_DIR / f"{key}.png").is_file(),
                    "crops": {
                        "ws": list(p.audit_ws_crop),
                        "rq": list(p.audit_rq_crop),
                        "hot": list(p.audit_hot_crop),
                    },
                })
            self._send_json({"presets": presets, "blueprints": _list_blueprints()})
            return

        if path == "/api/rosters":
            rosters = []
            for f in sorted(ROOT_DIR.iterdir()):
                if f.is_file() and f.suffix.lower() in (".csv", ".json") and f.name.startswith("roster"):
                    rows = gl.load_roster(str(f))
                    rosters.append({"name": f.name, "count": len(rows), "rows": rows})
            self._send_json({"rosters": rosters})
            return

        if path == "/api/download":
            qs = urllib.parse.parse_qs(parsed.query)
            rel = qs.get("file", [""])[0]
            target = (ROOT_DIR / rel).resolve()
            if not str(target).startswith(str(ROOT_DIR.resolve())) or not target.is_file():
                self._send_json({"error": "File not found."}, HTTPStatus.NOT_FOUND)
                return
            ctype = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
            self._send_bytes(target.read_bytes(), ctype, download_name=target.name)
            return

        # Static files from web/
        rel_static = "index.html" if path == "/" else path.lstrip("/")
        file_path = (WEB_DIR / rel_static).resolve()
        if not str(file_path).startswith(str(WEB_DIR.resolve())) or not file_path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "Not found")
            return
        ctype = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
        self._send_bytes(file_path.read_bytes(), ctype)

    def do_POST(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        try:
            data = self._read_json()

            if path == "/api/preview":
                arr, preset, audit_errs, dup_warnings, transparent = _render_from_payload(data)
                png_bytes = _encode_png(arr, transparent)
                b64 = base64.b64encode(png_bytes).decode("ascii")
                self._send_json({
                    "image": f"data:image/png;base64,{b64}",
                    "width": int(arr.shape[1]),
                    "height": int(arr.shape[0]),
                    "mode": "RGBA" if transparent else "RGB",
                    "audit_errors": audit_errs,
                    "duplicate_warnings": dup_warnings,
                    "crops": {
                        "ws": list(preset.audit_ws_crop),
                        "rq": list(preset.audit_rq_crop),
                        "hot": list(preset.audit_hot_crop),
                    },
                })
                return

            if path == "/api/export-single":
                arr, preset, audit_errs, _dup, transparent = _render_from_payload(data)
                if audit_errs and not data.get("allow_warnings", False):
                    self._send_json({"error": "Audit failed", "audit_errors": audit_errs}, HTTPStatus.BAD_REQUEST)
                    return
                code = str(data.get("code", "UNIT-01")).strip()
                title = str(data.get("title", "Unit")).strip()
                suffix = "Kaca_Transparan" if transparent else "Solid"
                fname = f"{code}_Rachman7X_{gl.safe_slug(title)}_Reborn_AKAP_{suffix}.png"
                dest = OUT_DIR / preset.folder / fname
                dest.parent.mkdir(parents=True, exist_ok=True)
                png_bytes = _encode_png(arr, transparent)
                dest.write_bytes(png_bytes)
                rel = str(dest.relative_to(ROOT_DIR))
                self._send_json({
                    "saved_path": rel,
                    "download_url": f"/api/download?file={urllib.parse.quote(rel)}",
                    "bytes": len(png_bytes),
                })
                return

            if path == "/api/build-batch":
                rows = data.get("rows")
                roster_name = str(data.get("roster_name", "")).strip()
                if not rows and roster_name:
                    roster_path = _resolve_safe_path(roster_name)
                    if not roster_path.is_file():
                        raise FileNotFoundError(f"Roster not found: {roster_name}")
                    rows = gl.load_roster(str(roster_path))
                if not rows:
                    raise ValueError("Roster is empty.")

                transparent = bool(data.get("transparent_glass", False))
                bp_default = str(data.get("blueprint", "")).strip()
                skip_existing = bool(data.get("skip_existing_check", False)) or (
                    Path(roster_name).name == "roster_master_61.csv"
                )
                zip_name = str(data.get("zip_name", "")).strip() or "Rachman7X_Studio_Batch.zip"
                if not zip_name.endswith(".zip"):
                    zip_name += ".zip"

                fonts = _get_fonts()
                seen_codes: set = set()
                seen_titles: set = set()
                seen_hotlines: set = set()
                if not skip_existing:
                    ex_t, ex_h = _get_existing()
                    seen_titles.update(ex_t)
                    seen_hotlines.update(ex_h)

                OUT_DIR.mkdir(parents=True, exist_ok=True)
                zip_entries: List[Tuple[str, bytes]] = []
                audit_items: List[Tuple[str, gl.Preset, np.ndarray]] = []
                all_errors: List[str] = []
                manifest_lines = [
                    "==========================================================================",
                    "  RACHMAN 7X TRANSPORTATION (#7xGank) - GENERATED LIVERY ROSTER           ",
                    "==========================================================================",
                    "",
                ]

                for idx, row in enumerate(rows, 1):
                    code = str(row.get("code", f"UNIT-{idx:02d}")).strip()
                    pkey = str(row.get("preset", "")).lower().strip()
                    title = str(row.get("title", "")).strip()
                    quote = str(row.get("quote", "")).strip()
                    hotline = str(row.get("hotline", "")).strip()
                    note = str(row.get("note", "")).strip()
                    is_univ = str(row.get("universal", "")).lower() in ("true", "1", "yes", "ya")

                    if pkey not in gl.PRESETS:
                        raise ValueError(f"Row {idx} ({code}): unknown preset '{pkey}'")
                    if not title:
                        raise ValueError(f"Row {idx} ({code}): 'title' is required")

                    if code.lower() in seen_codes:
                        all_errors.append(f"[{code}] Duplicate unit code")
                    if not is_univ and title.lower() in seen_titles:
                        all_errors.append(f"[{code}] Duplicate title: '{title}'")
                    if not is_univ and hotline and hotline in seen_hotlines:
                        all_errors.append(f"[{code}] Duplicate hotline: '{hotline}'")
                    seen_codes.add(code.lower())
                    if not is_univ:
                        seen_titles.add(title.lower())
                        if hotline:
                            seen_hotlines.add(hotline)

                    preset = gl.PRESETS[pkey]
                    base_p = _resolve_safe_path(row.get("base_image") or str(BASES_DIR / f"{pkey}.png"))
                    bp_str = str(row.get("blueprint") or bp_default).strip()
                    bp_mask = None
                    glass_mask = None
                    if bp_str:
                        bp_mask, glass_mask = _load_bp_masks(str(_resolve_safe_path(bp_str)))
                    elif transparent:
                        raise ValueError(f"Row {idx} ({code}): transparent glass requires a blueprint")

                    arr = gl.render_unit(
                        base_arr=_load_base(base_p),
                        preset=preset,
                        code=code,
                        title=title,
                        quote=quote,
                        hotline=hotline,
                        fonts=fonts,
                        auto_clean=bool(data.get("auto_clean", False)),
                        blueprint_mask=bp_mask,
                    )
                    all_errors.extend(gl.audit_unit(arr, preset, code))
                    audit_items.append((code, preset, arr))

                    suffix = "Kaca_Transparan" if transparent else "Solid"
                    fname = str(row.get("filename", "")).strip() or (
                        f"{code}_Rachman7X_{gl.safe_slug(title)}_Reborn_AKAP_{suffix}.png"
                    )
                    rel_path = f"{preset.folder}/{fname}"
                    dest = OUT_DIR / rel_path
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    out_arr = gl.apply_transparent_glass(arr, glass_mask) if (transparent and glass_mask is not None) else arr
                    png_bytes = _encode_png(out_arr, transparent)
                    dest.write_bytes(png_bytes)
                    zip_entries.append((rel_path, png_bytes))
                    manifest_lines.append(f"{idx:02d}. [{code}] {title:<25s} | {preset.name:<6s} | {hotline}")

                if all_errors and not data.get("allow_warnings", False):
                    self._send_json({"error": "Audit failed", "audit_errors": all_errors}, HTTPStatus.BAD_REQUEST)
                    return

                audit_path = OUT_DIR / "audit_sheet_studio.png"
                gl.build_audit_sheet(audit_items, str(audit_path))

                zip_path = ROOT_DIR / zip_name
                manifest_text = "\n".join(manifest_lines)
                with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_STORED) as zf:
                    zf.writestr("DAFTAR_ARMADA.txt", manifest_text.encode("utf-8"))
                    for rel_path, png_bytes in zip_entries:
                        zf.writestr(rel_path, png_bytes)

                self._send_json({
                    "count": len(zip_entries),
                    "zip_name": zip_name,
                    "zip_mb": round(zip_path.stat().st_size / (1024 * 1024), 2),
                    "download_url": f"/api/download?file={urllib.parse.quote(zip_name)}",
                    "audit_errors": all_errors,
                })
                return

            if path == "/api/prepare-base":
                preset_key = str(data.get("preset", "")).lower().strip()
                if preset_key not in gl.PRESETS:
                    raise ValueError(f"Unknown preset: {preset_key}")
                src_b64 = str(data.get("source_base64", "")).strip()
                if not src_b64:
                    raise ValueError("Source image is required.")
                if "," in src_b64:
                    src_b64 = src_b64.split(",", 1)[1]
                raw = base64.b64decode(src_b64)
                src = np.array(
                    Image.open(io.BytesIO(raw)).convert("RGB").resize((gl.CANVAS_SIZE, gl.CANVAS_SIZE), Image.Resampling.LANCZOS),
                    dtype=np.uint8,
                )
                bp_str = str(data.get("blueprint", "")).strip()
                if bp_str:
                    bp_mask, _ = _load_bp_masks(str(_resolve_safe_path(bp_str)))
                    src[~bp_mask] = 0
                cleaned = gl.clean_base_for_preset(src, gl.PRESETS[preset_key])
                out_name = str(data.get("output_name", "")).strip() or f"{preset_key}_custom.png"
                if not out_name.endswith(".png"):
                    out_name += ".png"
                dest = BASES_DIR / Path(out_name).name
                Image.fromarray(cleaned, "RGB").save(dest, format="PNG", compress_level=6)
                with _CACHE_LOCK:
                    _BASE_CACHE.pop(str(dest.resolve()), None)
                png_bytes = _encode_png(cleaned, False)
                b64 = base64.b64encode(png_bytes).decode("ascii")
                self._send_json({
                    "saved_path": f"bases/{dest.name}",
                    "image": f"data:image/png;base64,{b64}",
                })
                return

            self._send_json({"error": f"Unknown endpoint: {path}"}, HTTPStatus.NOT_FOUND)
        except Exception as exc:
            self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)


def main() -> None:
    parser = argparse.ArgumentParser(description="Rachman 7X Livery Studio Local Web GUI")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-browser", action="store_true", help="Do not auto-open browser tab.")
    args = parser.parse_args()

    server = ThreadingHTTPServer((args.host, args.port), StudioHandler)
    url = f"http://{args.host}:{args.port}"
    print(f"Rachman 7X Livery Studio running at {url} (Ctrl+C to stop)")
    if not args.no_browser:
        threading.Timer(0.4, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
        server.server_close()


if __name__ == "__main__":
    main()
