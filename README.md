# SorterDownloads

Program Python (stdlib, tanpa dependency) yang membersihkan folder `Downloads` dengan membuat sub-folder per kategori dan memindahkan file sesuai ekstensinya.

## Masalah

Folder `Downloads` penuh file campur: PDF, foto, video, installer, arsip zip, kode, dll. Sulit cari apa-apa. Program ini **sortir file di root Downloads** ke folder kategori, dengan **dry-run dulu** supaya kamu lihat rencananya sebelum apply.

## Fitur (yang sudah ada)

- Buat sub-folder kategori di `Downloads`: `Foto`, `Dokumen`, `Video`, `Audio`, `Kode`, `Kompres`, `Installer`, `Lainnya`
- **Dry-run default**: scan + tampilkan rencana per kategori, tanpa pindahkan apa-apa
- `--apply`: konfirmasi, lalu pindahkan file (konflik nama → suffix `-1`, `-2`, dst)
- File di dalam sub-folder tidak disentuh (hanya file root `Downloads`)
- Tidak hapus apa-apa
- Env `DOWNLOADS` atau arg `--downloads` untuk override lokasi
- Python 3 stdlib saja (`pathlib`, `shutil`, `argparse`)

## Jalankan

Prasyarat: **Python 3** terpasang. Program memakai stdlib Python saja, tanpa install library.

```bash
python sorter.py                # dry-run (default)
python sorter.py --apply       # pindahkan
python sorter.py --downloads D:\data\unduhan
```

Jalankan dari folder `SorterDownloads`, atau pakai full path. Kalau `Downloads` belum ada, program error dengan pesan.

## Kategori ekstensi

| Folder | Ekstensi |
|---|---|
| Foto | jpg jpeg png gif bmp webp heic heif raw tiff tif svg ico |
| Dokumen | pdf doc docx ppt pptx xls xlsx csv md txt odt ods odp |
| Video | mp4 mkv mov avi webm flv wmv m4v |
| Audio | mp3 wav ogg flac m4a aac wma |
| Kode | py js ts jsx tsx html css json yml yaml toml xml sh bat ps1 rs go java c cpp h hpp |
| Kompres | zip rar 7z tar gz bz2 xz zst |
| Installer | exe msi apk dmg appimage deb rpm pkg |
| Lainnya | selain itu |

## Fitur yang akan ditambahkan (roadmap, belum ada)

- **Sortir isi file via AI** — sekarang sort hanya berdasarkan ekstensi. Nanti bisa bedakan isi, misal PDF invoice vs PDF jurnal, atau foto berdasarkan konten. Variasi file terlalu banyak untuk aturan manual.
- Tag file / kategorisasi custom per user
- Auto-archive file lama (misal pindah ke folder `Arsip-2025` setelah 90 hari)
- Undo log (riwayat pindahan, bisa kembalikan)

## Arsitektur

```mermaid
flowchart LR
  CLI[sorter.py<br>argparse] --> D[deteksi folder<br>env DOWNLOADS<br>arg --downloads<br>fallback ~/Downloads]
  D --> EC[ensure_categories<br>mkdir folder kategori<br>hanya folder, tidak pindahkan]
  EC --> P[plan_files<br>scan file root<br>kategori_file per ekstensi]
  P --> R{mode}
  R -->|default| DR[dry_run<br>cetak rencana<br>per kategori + total]
  R -->|--apply| CONF[konfirmasi y/N]
  CONF --> A[apply<br>unique_target<br>konflik nama -1 -2<br>shutil.move]
  A --> D
```

- `sorter.py` — satu file, stdlib Python 3.
- `plan_files` hanya baca file **root** `Downloads` (non-dir). Sub-folder (termasuk folder kategori yang sudah ada) tidak disentuh.
- `unique_target`: kalau tujuan sudah ada, tambah `-1`, `-2`, dst. Tidak overwrite.
- `ensure_categories`: buat folder yang hilang, idempotent.
- Dry-run default: tanpa `--apply` tidak ada pindahkan, hanya cetak rencana.
- Tidak ada state file / database — state = isi folder `Downloads` itu sendiri.

## Catatan

- Windows / macOS / Linux. Di Windows path `~/Downloads` = `C:\Users\<user>\Downloads`.
- File `sorter.py` bisa di-`Ctrl`+`Shift`+klik dari terminal atau double-click setelah set editor default, atau jalankan via `python sorter.py`.
- Jika `Downloads` tidak ada, program exit 1 dengan pesan.
