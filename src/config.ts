/**
 * Semua nilai yang menunggu keputusan pemilik ada di sini.
 * Cari "{{" di seluruh proyek untuk melihat placeholder lain (halaman privasi).
 */

/** Nomor WhatsApp admin, format internasional tanpa "+" atau spasi, misalnya 6281234567890. */
export const NOMOR_WA_ADMIN = "6285284555235";

/** Tautan produk Desain QR (file digital, produk utama) di Lynk.id. */
export const LINK_LYNK_DESAIN = "https://lynk.id/ripiw/olxnv5ee77rj";

/** Tautan produk stand ripiw.id (paket Basic) di Lynk.id. Isi dengan URL produk Lynk Anda. */
export const LINK_LYNK_KARTU = "https://lynk.id/ripiw/v1qp5qjnl8g0";

/** Tautan produk perpanjangan Plus di Lynk.id. Isi dengan URL produk Lynk Anda. */
export const LINK_LYNK_PLUS = "https://lynk.id/ripiw/x1rlzyer4gm9";

/** Harga acuan untuk teks di halaman (sesuaikan bila harga di Lynk berubah). */
export const HARGA_DESAIN = "Rp10.000";
export const HARGA_KARTU = "Rp50.000";
export const HARGA_PLUS = "Rp10.000";

/** Email kontak umum dan privasi. */
export const EMAIL_KONTAK = "ripiw.admin@gmail.com";

export const SITE_URL = "https://ripiw.id";
export const APP_URL = "https://app.ripiw.id";

const PESAN_BELI = "Halo admin ripiw.id, saya ingin membeli stand ripiw.id (QR dan NFC) untuk usaha saya.";
const PESAN_TANYA = "Halo admin ripiw.id, saya ingin bertanya tentang ripiw.id untuk usaha saya.";

/** Tautan WhatsApp ke admin dengan pesan pembuka untuk membeli. */
export const waBeli = `https://wa.me/${NOMOR_WA_ADMIN}?text=${encodeURIComponent(PESAN_BELI)}`;

/** Tautan WhatsApp ke admin dengan pesan pembuka untuk bertanya. */
export const waTanya = `https://wa.me/${NOMOR_WA_ADMIN}?text=${encodeURIComponent(PESAN_TANYA)}`;
