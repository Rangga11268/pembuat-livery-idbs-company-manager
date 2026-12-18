# Rachman 7X Transportation (`#7xGank`) — Livery CLI Generator

Tool Python lokal untuk membuat dan mengganti julukan kaca depan, kutipan lirik belakang, nomor hotline, serta kode unit livery **2048×2048 px (100% Kaca Solid RGB 24-bit Lossless PNG)** langsung dari CSV/JSON di VS Code.

## Struktur Folder

- `generate_livery.py` — Script CLI utama
- `gui_server.py` & `web/` — Local Web GUI studio (`./livery gui`)
- `livery` — Wrapper CLI singkat (otomatis memakai `.venv` & path default)
- `bases/` — 8 *blank base* bersih 2048×2048 px siap pakai (`jb5_v1`, `jb5_v2`, `sdd_v1`, `sdd_v2`, `r25_v1`, `r25_v2`, `jb3_v2`, `sr2_v1`)
- `roster_contoh.csv` & `roster_contoh.json` — Contoh daftar unit (memakai judul A7X baru yang belum terpakai)
- `roster_master_61.csv` — Roster lengkap 61 armada Master Pack (`2 Universal`, `36 JB5`, `8 SDD`, `15 R25`)
- `DAFTAR_MASTER_ARMADA_RACHMAN7X_ALL_IN_ONE.txt` — Katalog 59 unit lama untuk cek duplikat otomatis
- `requirements.txt` — Daftar library Python

## 1. Instalasi (Sekali Saja)

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Script otomatis mencari font bawaan Windows (`Palatino Linotype` / `Georgia` untuk julukan serif emas, `Arial Italic` untuk kutipan belakang, `Arial Bold` untuk hotline), Linux (termasuk Fedora/Ubuntu serta fallback otomatis `fc-match`), maupun macOS. Jika ingin memakai file font `.ttf`/`.otf` kustom, tambahkan flag:

```bash
--font-serif path/ke/font.ttf --font-italic path/ke/italic.ttf --font-sans path/ke/bold.ttf
```

## 2. Daftar Preset & Wrapper Singkat (`./livery`)

```bash
./livery gui      # Buka Rachman 7X Livery Studio di browser (http://127.0.0.1:8765)
./livery list
./livery build roster_contoh.csv --zip Rachman7X_Batch_Baru.zip
./livery master   # Generate ulang seluruh 61 unit Master Pack -> Rachman7X_Master_61_Armada.zip
```

*(Tambahkan `--transparent-glass --blueprint <file_uv.png>` pada `single` atau `build` jika sewaktu-waktu butuh ekspor RGBA kaca transparan.)*

Preset tersedia: `jb5_v1`, `jb5_v2`, `sdd_v1`, `sdd_v2`, `r25_v1`, `r25_v2`, `jb3_v2`, `sr2_v1`.

## 3. Generate Massal dari CSV atau JSON (`build`)

Edit `roster_contoh.csv` (bisa dibuka di Excel atau VS Code) atau `roster_contoh.json`, lalu jalankan:

```bash
python generate_livery.py build roster_contoh.csv ^
  --bases-dir bases ^
  --existing-roster DAFTAR_MASTER_ARMADA_RACHMAN7X_ALL_IN_ONE.txt ^
  --out-dir output ^
  --audit-sheet audit_sheet.png ^
  --zip Rachman7X_Batch_Baru_KacaSolid_HD_2048.zip
```

*(Di Git Bash / macOS / Linux ganti karakter baris baru `^` menjadi `\` atau tulis dalam 1 baris.)*

### Kolom Roster (`roster_contoh.csv`)
- `code` — Kode unit (mis. `JB5-37`, `SDD-09`, `R25-16`). Untuk `sdd_v1`, kode ini juga otomatis dicetak sebagai *badge* kecil di sudut bumper samping.
- `preset` — Salah satu dari `jb5_v1`, `jb5_v2`, `sdd_v1`, `sdd_v2`, `r25_v1`, `r25_v2`, `jb3_v2`, `sr2_v1`.
- `title` — Julukan kaca depan (otomatis *ALL-CAPS* & di-wrap 2 baris bila >= 15 karakter).
- `quote` — Kutipan kaca belakang (format `"Lirik..." — A7X`).
- `hotline` — Nomor hotline di kedua sisi bodi (mis. `0812-7707-0137`).
- `universal` — Isi `true` jika membuat seragam universal (melewati cek duplikat judul/hotline).
- `note` — Catatan opsional untuk file katalog `DAFTAR_ARMADA.txt`.
- Kolom opsional tambahan: `base_image` (path base kustom), `blueprint` (wireframe UV untuk masking tertutup), `filename` (nama file output kustom).

## 4. Generate Cepat 1 Unit (`single`)

```bash
python generate_livery.py single ^
  --preset jb5_v1 ^
  --base bases/jb5_v1.png ^
  --code JB5-37 ^
  --title "Creating God" ^
  --quote ""We're creating God, master of our designs." — A7X" ^
  --hotline 0812-7707-0137 ^
  --output JB5-37_Creating_God.png
```

## 5. Membuat Blank Base Baru dari Livery Lama (`prepare-base`)

Jika nanti kamu punya *master template* baru (misalnya warna atau karoseri lain):

```bash
python generate_livery.py prepare-base ^
  --preset jb5_v1 ^
  --input livery_lama.png ^
  --output bases/jb5_v1_baru.png
```

Tambahkan `--blueprint wireframe.png` jika ingin sekaligus memotong area luar UV memakai siluet tertutup (`binary_fill_holes`).

## Audit Otomatis Sebelum ZIP
Setiap kali perintah `build` berjalan, script mengecek:
1. Dimensi wajib `2048×2048` mode `RGB` 24-bit *opaque* (tanpa *alpha channel*).
2. Tidak ada lubang hitam `(0, 0, 0)` di area julukan kaca depan.
3. Ruang roda hitam pekat tanpa artefak tekstur ban ganda.
4. Tidak ada duplikasi `code`, `title`, maupun `hotline` (termasuk terhadap katalog 59 unit lama jika `--existing-roster` diaktifkan).
