# Crawler Berita Bencana

Kumpulan notebook untuk mengumpulkan berita bencana dari portal berita online
Indonesia, sebagai bahan **dataset multimodal (teks + gambar)** untuk penelitian
klasifikasi tingkat keparahan bencana.

## Arsitektur

Setiap crawler bekerja dalam **2 tahap**:

1. **RSS** — membaca feed portal untuk mendapat daftar link + tanggal terbit + gambar.
2. **Artikel** — membuka tiap link untuk mengambil isi teks penuh, `og:image`, dan metadata.

Hasil difilter dengan kata kunci bencana (banjir, gempa, longsor, kebakaran, dll)
dan disimpan ke `output/` sebagai CSV & JSONL.

## Notebook yang tersedia

| Notebook | Portal | Status izin (robots.txt) |
|----------|--------|--------------------------|
| `kumparan_crawler.ipynb` | Kumparan | 🟢 eksplisit mengizinkan bot AI |
| `cnn_crawler.ipynb` | CNN Indonesia | 🟢 mengizinkan akses umum |
| `detik_crawler.ipynb` | Detik | 🟢 mengizinkan akses umum |
| `liputan6_crawler.ipynb` | Liputan6 | 🟢 mengizinkan akses umum |
| `antara_crawler.ipynb` | Antara News | ⚠️ butuh izin tertulis untuk keperluan AI |

## Kebutuhan

- Python 3
- `requests` (satu-satunya dependensi eksternal; sisanya standard library)

## Cara pakai

Buka notebook di Jupyter / VS Code, lalu jalankan sel dari atas ke bawah.
Ubah jumlah artikel pada sel `crawl(maksimum=10, delay=1.5)`.

## Catatan etika

- Crawler memakai **User-Agent jujur** berisi kontak, bukan menyamar sebagai browser.
- Menghormati `robots.txt` dan memberi jeda antar-request (rate limiting).
- Untuk portal yang melarang crawling AI (mis. Antara, Kompas), mintalah izin
  terlebih dahulu atau gunakan sumber yang mengizinkan.
