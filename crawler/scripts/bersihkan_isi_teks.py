#!/usr/bin/env python3
"""
Bersihkan `isi_teks` dari noise yang ikut ter-scrape:
  1. Widget "video terkait" (Video:, Simak/Lihat/Tonton juga Video/vide) -
     selalu muncul di EKOR artikel -> aman di-truncate dari titik itu.
  2. Caption kredit foto ("Foto: <fotografer/sumber>") yang nyempil di
     TENGAH artikel -> cuma fragmen itu yang dibuang, bukan truncate.

Yang SENGAJA tidak disentuh (bukan noise, bagian isi artikel yang sah):
  - "video" huruf kecil di tengah kalimat (mis. "...dalam video yang diunggah...")
  - Kutipan ayat Arab (artikel renungan/religi - relevansinya diurus di
    tahap Classify, bukan di sini)
  - URL yang memang disebutkan sebagai informasi (mis. "cek di https://bmkg...")

Usage:
    python bersihkan_isi_teks.py <input.csv> [<output.csv>]
"""
import csv
import re
import sys
from pathlib import Path

WIDGET_VIDEO_RE = re.compile(
    r"(?:Lihat juga|Simak juga|Saksikan juga|Tonton juga)\s+[Vv]ide[o]?\b"
    r"|\bVideo:?\s+(?=[A-Z])"
)

FOTO_KREDIT_RE = re.compile(r"\bFoto:\s+(?:[\w./\-]+\s+){2}")


def bersihkan(isi_teks: str) -> str:
    if not isi_teks:
        return isi_teks

    teks = isi_teks

    # 1. Widget video - truncate dari titik ketemu (selalu di ekor)
    match = WIDGET_VIDEO_RE.search(teks)
    if match:
        teks = teks[: match.start()]

    # 2. Caption kredit foto - buang fragmennya saja (bisa di tengah)
    teks = FOTO_KREDIT_RE.sub(" ", teks)

    return re.sub(r"\s+", " ", teks).strip()


def main():
    if len(sys.argv) < 2:
        print("Usage: python bersihkan_isi_teks.py <input.csv> [<output.csv>]")
        sys.exit(1)

    input_path = Path(sys.argv[1])
    if len(sys.argv) >= 3:
        output_path = Path(sys.argv[2])
    else:
        output_path = input_path.with_name(input_path.stem + "_cleaned" + input_path.suffix)

    with input_path.open(encoding="utf-8", newline="") as inf:
        reader = csv.DictReader(inf)
        fields = reader.fieldnames
        rows = list(reader)

    total = len(rows)
    berubah = 0
    total_karakter_terpotong = 0
    terlalu_pendek = []

    for i, row in enumerate(rows):
        asli = row.get("isi_teks", "") or ""
        bersih = bersihkan(asli)
        if bersih != asli:
            berubah += 1
            total_karakter_terpotong += len(asli) - len(bersih)
        if len(bersih) < 200:
            terlalu_pendek.append(i)
        row["isi_teks"] = bersih

    with output_path.open("w", encoding="utf-8", newline="") as outf:
        writer = csv.DictWriter(outf, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Total baris: {total}")
    print(f"Baris yang isi_teks-nya berubah: {berubah}")
    print(f"Rata-rata karakter terpotong (dari yang berubah): "
          f"{total_karakter_terpotong / berubah if berubah else 0:.0f}")
    print(f"Baris jadi < 200 karakter setelah bersih: {len(terlalu_pendek)}"
          + (f" -> index: {terlalu_pendek}" if terlalu_pendek else ""))
    print(f"Tersimpan -> {output_path}")


if __name__ == "__main__":
    main()
