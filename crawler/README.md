# Crawler Berita Bencana

Notebook untuk mengumpulkan berita bencana dari portal berita online Indonesia,
sebagai bahan **dataset multimodal (teks + gambar)** untuk penelitian klasifikasi
tingkat keparahan bencana.

## Pendekatan: Arsip via Pencarian

Alih-alih RSS (yang hanya memuat ~100 berita terbaru), crawler ini menelusuri
**halaman pencarian** portal untuk mengambil berita bencana **lampau** dalam
jumlah besar. Makin dalam halaman pencarian ditelusuri → makin lama beritanya.

Alur tiap crawler:

1. **Pencarian** — untuk tiap kata kunci (banjir, gempa, longsor, dll), telusuri
   halaman 1..N hasil pencarian → kumpulkan link artikel + tanggal.
2. **Artikel** — buka tiap link, ambil isi teks penuh, `og:image`, dan metadata.
3. **Filter** — hanya simpan artikel yang isinya benar-benar soal bencana.
4. **Simpan** — append + dedup by URL (aman dijalankan berkali-kali).

## Notebook

| Notebook | Portal | Metode |
|----------|--------|--------|
| `detik_arsip_crawler.ipynb` | Detik | pencarian / arsip |

## Kebutuhan

- Python 3
- `requests` (satu-satunya dependensi eksternal; sisanya standard library)

## Cara pakai

Buka notebook di Jupyter / VS Code, lalu jalankan sel dari atas ke bawah.
Atur volume pada sel `crawl_arsip(maksimum=..., halaman_per_kata=...)`:

- `halaman_per_kata` — kedalaman telusur (besar = gali lebih ke masa lampau)
- `maksimum` — batas total artikel yang diambil
- `KEYWORDS_CARI` — daftar kata kunci pencarian

Hasil tersimpan di `output/` sebagai CSV & JSONL (folder ini diabaikan git).

## Catatan etika

- Memakai **User-Agent jujur** berisi kontak, bukan menyamar sebagai browser.
- Menghormati `robots.txt` dan memberi jeda antar-request (rate limiting).
- Untuk portal yang melarang crawling AI (mis. Antara, Kompas), mintalah izin
  terlebih dahulu atau gunakan sumber yang mengizinkan.

## Catatan kualitas

Filter berbasis kata kunci belum sempurna — artikel yang sekadar *menyebut* kata
bencana bisa ikut tertangkap. Output ini adalah **dataset kandidat** yang masih
perlu pelabelan/penyaringan (manual atau oleh model klasifikasi).
