// Menonaktifkan menu klik kanan hanya pada elemen <video> (mengurangi unduh tak sengaja).
// Berkas terpisah agar CSP tetap `script-src 'self'` tanpa 'unsafe-inline'.
document.addEventListener("contextmenu", function (e) {
  if (e.target instanceof HTMLVideoElement) e.preventDefault();
});
