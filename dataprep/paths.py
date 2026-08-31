"""Lokasi seluruh folder data, ditentukan di satu tempat.

Modul lain WAJIB mengambil path dari sini dan tidak menghitung sendiri dari
`__file__`. Kalau tiap file menghitung sendiri, memindahkannya ke subfolder
akan menggeser lokasi folder data tanpa memunculkan error apa pun -- script
tetap melapor "berhasil" sambil menulis ke tempat yang salah.

Fungsi di sini murni menghitung path; tidak ada yang membuat folder. Yang
menulis file yang bertanggung jawab memanggil mkdir.
"""
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

DATA = REPO_ROOT / "data"

# Hasil crawl tim, pembanding untuk verifikasi, bukan masukan pipeline.
REFERENSI = DATA / "referensi" / "detik_tim"

_PIPELINE = DATA / "pipeline"

BRONZE = _PIPELINE / "bronze"
MANIFEST = BRONZE / "manifest.json"
SILVER = _PIPELINE / "silver"
QUARANTINE = _PIPELINE / "quarantine"
IMAGES = _PIPELINE / "images"
REVIEWS = _PIPELINE / "reviews"
DUPLICATES = _PIPELINE / "duplicates"
GOLD = _PIPELINE / "gold"
CLEAN = _PIPELINE / "clean"
DATASET = _PIPELINE / "dataset"

TANPA_TANGGAL = "tanpa-tanggal"


def bulan_dari(tanggal_iso: str) -> str:
    """'2026-01-31T19:12:28+07:00' -> '2026-01'.

    Hasilnya dipakai sebagai nama folder, jadi bentuknya diperiksa ketat dulu.
    Tanggal yang tidak berangka nol di depan ("2026-1-5") ikut ditolak supaya
    satu bulan tidak terpecah ke dua folder.
    """
    bulan = (tanggal_iso or "")[:7]
    if len(bulan) == 7 and bulan[4] == "-" and bulan[:4].isdigit() and bulan[5:].isdigit():
        return bulan
    return TANPA_TANGGAL


def bronze_html(sumber: str, bulan_crawl: str) -> Path:
    return BRONZE / "html" / sumber / bulan_crawl


def bronze_search(sumber: str, bulan_crawl: str) -> Path:
    return BRONZE / "search" / sumber / bulan_crawl


def silver(sumber: str, bulan_publish: str) -> Path:
    return SILVER / sumber / bulan_publish


def quarantine(sumber: str, bulan_publish: str) -> Path:
    return QUARANTINE / sumber / bulan_publish


def reviews(sumber: str, bulan_publish: str) -> Path:
    return REVIEWS / sumber / bulan_publish


def images(sumber: str) -> Path:
    # Tanpa partisi bulan: nama file = hash konten, jadi gambar yang dipakai
    # beberapa artikel lintas bulan cukup tersimpan sekali.
    return IMAGES / sumber


def gold_csv(sumber: str, bulan: str) -> Path:
    return GOLD / f"{sumber}_{bulan}.csv"


def clean_csv(sumber: str, bulan: str) -> Path:
    return CLEAN / f"{sumber}_{bulan}.csv"


def dataset_csv(sumber: str, bulan: str) -> Path:
    return DATASET / f"{sumber}_{bulan}.csv"


def duplicates_json(sumber: str, bulan: str) -> Path:
    return DUPLICATES / f"{sumber}_{bulan}.json"


if __name__ == "__main__":
    print(f"REPO_ROOT   {REPO_ROOT}")
    print(f"  ada?      {REPO_ROOT.exists()}")
    print(f"DATA        {DATA}")
    print(f"  ada?      {DATA.exists()}")
    print(f"REFERENSI   {REFERENSI}")
    print(f"  ada?      {REFERENSI.exists()}")
    print()
    print(f"bronze_html   {bronze_html('detik', '2026-08')}")
    print(f"bronze_search {bronze_search('detik', '2026-08')}")
    print(f"manifest      {MANIFEST}")
    print(f"silver        {silver('detik', '2026-01')}")
    print(f"quarantine    {quarantine('detik', bulan_dari(''))}")
    print(f"images        {images('detik')}")
    print(f"reviews       {reviews('detik', '2026-01')}")
    print(f"gold_csv      {gold_csv('detik', '2026-01')}")
    print(f"duplicates    {duplicates_json('detik', '2026-01')}")
    print(f"clean_csv     {clean_csv('detik', '2026-01')}")
    print(f"dataset_csv   {dataset_csv('detik', '2026-01')}")
    print()
    print(f"bulan_dari('2026-01-31T19:12:28+07:00') -> {bulan_dari('2026-01-31T19:12:28+07:00')}")
    print(f"bulan_dari('')                          -> {bulan_dari('')}")
