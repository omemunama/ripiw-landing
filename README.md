# ripiw-landing

Situs statis `ripiw.id`: landing page (`/`) dan kebijakan privasi (`/privasi`). Astro, CSS biasa (animasi juga CSS murni), hanya satu skrip kecil milik sendiri (`public/video-guard.js`, menonaktifkan klik kanan pada video), tanpa font atau skrip pihak ketiga, tanpa cookie.

Aplikasinya (Worker, dasbor, basis data) ada di repo terpisah `../ripiw`.

## Menjalankan lokal

```bash
pnpm install
pnpm dev            # http://localhost:4321
pnpm build          # hasil di dist/
pnpm preview        # menyajikan dist/
pnpm og             # membuat ulang public/og.png (1200×630) bila judul/kartu berubah
```

## Struktur

```
src/
  config.ts              nomor WA admin, email kontak, URL aplikasi (placeholder ada di sini)
  styles/global.css      token warna & tipografi (satu keluarga dengan dasbor)
  layouts/Base.astro     <head>, SEO, Open Graph, JSON-LD, header, footer
  layouts/Prose.astro    tata letak teks panjang untuk halaman Markdown
  components/            Header, Footer, Hero (kartu + ponsel), PricingTable, Faq, Icon
  pages/index.astro      landing page
  pages/privasi.md       kebijakan privasi (edit langsung di Markdown)
  assets/                logo (dikonversi otomatis ke WebP saat build)
public/
  _headers               header keamanan + CSP ketat (tanpa 'unsafe-inline')
  robots.txt, sitemap.xml, og.png, favicon & ikon
scripts/og.mjs           pembuat gambar Open Graph
```

## Placeholder yang harus diisi pemilik

Cari `{{` di seluruh proyek.

| Placeholder | Tempat | Isi |
|---|---|---|
| `{{NOMOR_WA_ADMIN}}` | `src/config.ts` | Nomor WA admin, format `628…` tanpa `+`/spasi. Dipakai semua tombol "Hubungi untuk beli". |
| `{{EMAIL_KONTAK}}` | `src/config.ts`, `src/pages/privasi.md` (2×) | Email kontak umum dan privasi. Juga tampil di footer dan JSON-LD. |
| `{{NAMA_PENGELOLA}}` | `src/pages/privasi.md` | Nama orang/badan penyelenggara ripiw.id. |
| `{{LINK_LYNK_KARTU}}`, `{{LINK_LYNK_PLUS}}` | `src/config.ts` | URL produk kartu dan perpanjangan Plus di Lynk.id. |
| `{{LAMA_PENYIMPANAN}}` | `src/pages/privasi.md`, bagian "Berapa lama data disimpan" | **Keputusan belum ada.** Sistem saat ini belum punya penghapusan otomatis: masukan tersimpan selama kartu ada (Basic hanya menampilkan 7 hari terakhir, data lebih lama disembunyikan, tidak dihapus). Isi dengan lama penyimpanan setelah kartu tidak dipakai. Putuskan kebijakannya, dan bila perlu buat penghapusan otomatis di aplikasi, sebelum halaman diterbitkan. |
| `{{TANGGAL}}` | `src/pages/privasi.md` (frontmatter `updated` dan paragraf terakhir) | Tanggal berlaku kebijakan. |

Kebijakan privasi ini bukan nasihat hukum. Tinjau ulang terhadap UU Pelindungan Data Pribadi (UU No. 27/2022) sebelum terbit.

## Deploy (dikerjakan nanti, di sesi aplikasi `ripiw`)

1. Isi semua placeholder, jalankan `pnpm build`.
2. Unggah `dist/` sebagai Cloudflare Workers dengan static assets, domain kustom `ripiw.id`. `dist/_headers` sudah berisi header keamanan; pastikan didukung oleh mode static assets yang dipakai.
3. Tambahkan pengalihan `www.ripiw.id` → `https://ripiw.id` (301).
4. URL final halaman privasi, `https://ripiw.id/privasi`, dipasang sebagai `PRIVACY_URL` di Worker aplikasi.
5. Periksa dengan Lighthouse mobile (target ≥ 90 untuk Performance, Accessibility, SEO).

## Batas isi

Teks mengikuti `docs/landing-page-brief.md` bagian 6 di repo aplikasi: tanpa janji rating/bintang, tanpa menyiratkan penyaringan pelanggan, tanpa imbalan untuk ulasan, tanpa testimoni atau angka pengguna. Mockup di halaman bertanda "Contoh tampilan" dan memakai data rekaan.
