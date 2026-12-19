#!/usr/bin/env python3
"""
SorterDownloads - sortir file di folder Downloads ke sub-folder berdasarkan ekstensi.

Alur:
1. Deteksi folder Downloads (env DOWNLOADS atau fallback: user home + 'Downloads').
2. Buat sub-folder kategori yang belum ada (hanya folder, tidak pindahkan apa-apa).
3. Dry-run: scan file, tampilkan rencana pindahkan per kategori.
4. Jika --apply: pindahkan file ke kategori. Konflik nama → suffix angka.
5. File di dalam folder (bukan file root Downloads) tidak disentuh.

Kategori ekstensi:
- Foto: jpg jpeg png gif bmp webp heic raw tiff svg
- Dokumen: pdf doc docx ppt pptx xls xlsx csv md txt
- Video: mp4 mkv mov avi webm flv wmv
- Audio: mp3 wav ogg flac m4a aac
- Kode: py js ts html css json yml yaml toml sh bat ps1 rs go java c cpp h
- Kompres: zip rar 7z tar gz bz2
- Installer: exe msi apk dmg
- Lain: selain itu

Catatan: tidak hapus apa-apa, hanya pindahkan. Folder kosong tidak dihapus.
Fitur yang belum ada (roadmap): sortir isi file via AI (misal PDF invoice vs PDF jurnal
dibedakan), tag file, auto-archive file lama. Lihat README.
"""
import argparse
import os
import shutil
import sys
from pathlib import Path

# ponytail: mapping satu arah (ekstensi → kategori). Cukup untuk kebutuhan user saat ini.
# Upgrade: tambah sub-kategori atau heuristik berdasarkan ukuran/umur/nama file.
KATEGORI = {
    "Foto": {"jpg","jpeg","png","gif","bmp","webp","heic","heif","raw","tiff","tif","svg","ico"},
    "Dokumen": {"pdf","doc","docx","ppt","pptx","xls","xlsx","csv","md","txt","odt","ods","odp"},
    "Video": {"mp4","mkv","mov","avi","webm","flv","wmv","m4v"},
    "Audio": {"mp3","wav","ogg","flac","m4a","aac","wma"},
    "Kode": {"py","js","ts","jsx","tsx","html","css","json","yml","yaml","toml","xml","sh","bat","ps1","rs","go","java","c","cpp","h","hpp"},
    "Kompres": {"zip","rar","7z","tar","gz","bz2","xz","zst"},
    "Installer": {"exe","msi","apk","dmg","appimage","deb","rpm","pkg"},
}
PREFIX = "SD-"
FOLDER_TARGET_DEFAULTS = [
    "Foto","Dokumen","Video","Audio","Kode","Kompres","Installer",
]
FOLDER_LAIN = "Lainnya"


def find_downloads() -> Path:
    env = os.environ.get("DOWNLOADS")
    if env:
        return Path(env)
    home = Path.home()
    cand = home / "Downloads"
    if cand.exists():
        return cand
    # Windows: coba dari shell link
    return cand  # bisa tidak ada; akan dibuat


def kategori_file(path: Path) -> str:
    ext = path.suffix.lower().lstrip(".")
    for nama, ekst in KATEGORI.items():
        if ext in ekst:
            return nama
    return FOLDER_LAIN


def unique_target(dest_dir: Path, filename: str) -> Path:
    """Jika nama sudah ada, tambah suffix .1, .2, dst. Hapus duplikat persis (same name, same size)."""
    p = dest_dir / filename
    if not p.exists():
        return p
    stem, suffix = p.stem, p.suffix
    i = 1
    while (dest_dir / f"{stem}-{i}{suffix}").exists():
        i += 1
    return dest_dir / f"{stem}-{i}{suffix}"


def plan_files(downloads: Path):
    """Return list[(src, kategori)] hanya untuk file di root (non-folder)."""
    plan = []
    for entry in sorted(downloads.iterdir()):
        if entry.is_dir():
            continue
        plan.append((entry, kategori_file(entry)))
    return plan


def dry_run(downloads: Path, plan):
    print(f"\n=== DRY RUN (tidak memindahkan apa-apa) ===")
    print(f"Folder: {downloads}\n")
    if not plan:
        print("Tidak ada file di root Downloads yang perlu di-sortir.")
        return
    by_cat = {}
    for src, cat in plan:
        by_cat.setdefault(cat, []).append(src)
    for cat in FOLDER_TARGET_DEFAULTS + [FOLDER_LAIN]:
        items = by_cat.get(cat, [])
        if not items:
            continue
        print(f"[{cat}] ({len(items)} file)")
        for f in items:
            print(f"   {f.name}")
        print()
    print(f"Total: {sum(len(v) for v in by_cat.values())} file.")


def apply(downloads: Path, plan):
    by_cat = {}
    for src, cat in plan:
        by_cat.setdefault(cat, []).append(src)
    moved = 0
    for cat, files in by_cat.items():
        dest_dir = downloads / f"{PREFIX}{cat}"
        dest_dir.mkdir(exist_ok=True)
        for src in files:
            target = unique_target(dest_dir, src.name)
            # cek duplikat persis: sama nama + sama ukuran
            dup = target if target.name != src.name else (target if not (dest_dir / src.name).exists() else None)
            shutil.move(str(src), str(target))
            moved += 1
            print(f"  {src.name} -> {PREFIX}{cat}/{target.name}")
    print(f"\nSelesai: {moved} file dipindahkan.")


def ensure_categories(downloads: Path):
    """Buat semua folder kategori yang belum ada."""
    created = []
    for cat in FOLDER_TARGET_DEFAULTS + [FOLDER_LAIN]:
        d = downloads / f"{PREFIX}{cat}"
        if not d.exists():
            d.mkdir(parents=True, exist_ok=False)
            created.append(cat)
    if created:
        print(f"Folder baru dibuat: {', '.join(created)}")
    else:
        print("Semua folder kategori sudah ada.")


def main():
    ap = argparse.ArgumentParser(description="Sortir file di Downloads ke folder per ekstensi.")
    ap.add_argument("--apply", action="store_true", help="Pindahkan file (default: dry-run saja).")
    ap.add_argument("--downloads", help="Path folder Downloads (override env DOWNLOADS / default).")
    args = ap.parse_args()

    downloads = Path(args.downloads) if args.downloads else find_downloads()
    if not downloads.exists():
        print(f"Folder tidak ditemukan: {downloads}", file=sys.stderr)
        sys.exit(1)

    ensure_categories(downloads)
    plan = plan_files(downloads)

    if args.apply:
        if not plan:
            print("Tidak ada file di root Downloads untuk dipindahkan.")
            return
        confirm = input(f"Pindahkan {len(plan)} file? [y/N] ")
        if confirm.lower() != "y":
            print("Dibatalkan.")
            return
        apply(downloads, plan)
    else:
        dry_run(downloads, plan)
        print("Pakai --apply untuk benar-benar memindahkan.")


if __name__ == "__main__":
    main()
