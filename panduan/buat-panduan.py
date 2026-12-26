"""Buat public/panduan-aktivasi.pdf (A5, 3 halaman).

Ubah teks di bagian "Isi panduan", lalu jalankan:  python3 panduan/buat-panduan.py
Butuh Pillow. Font Arial diambil dari macOS dan ditanam ke dalam PDF.
"""
import io
import pathlib
import re
import zlib

from PIL import Image, ImageFilter, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "public" / "panduan-aktivasi.pdf"
LOGO = ROOT / "src" / "assets" / "logo.png"
QR = ROOT / "panduan" / "qr-video.txt"  # pola QR menuju VIDEO
# Gambar produk: (berkas, potongan yang dipakai atau None)
FOTO = {
    "Desain": (ROOT / "src" / "assets" / "desain_qr.png", None),
    "Stand": (ROOT / "src" / "assets" / "akrilik_stand.jpeg", (340, 320, 1450, 1890)),
}

VIDEO = "https://ripiw.id/ripiwid_aktivasi.mp4"
WA = "https://wa.me/6285284555235"
PLUS = "https://lynk.id/ripiw/x1rlzyer4gm9"

W, H = 419.53, 595.28
M = 31
CW = W - 2 * M
INK, MUT, BLUE, WHITE = "191b23", "434655", "004ac6", "ffffff"
SOFT, LINE = "eef0ff", "c9d3f0"
FONT_DIR = pathlib.Path("/System/Library/Fonts/Supplemental")
FONTS = {False: ("F1", "ArialMT", FONT_DIR / "Arial.ttf"), True: ("F2", "Arial-BoldMT", FONT_DIR / "Arial Bold.ttf")}
METRICS = {bold: ImageFont.truetype(str(path), 1000) for bold, (_, _, path) in FONTS.items()}


def rgb(h):
    return " ".join(f"{int(h[i:i + 2], 16) / 255:.3f}" for i in (0, 2, 4))


def width(text, bold, size):
    return sum(METRICS[bold].getlength(ch) for ch in text) * size / 1000


class Page:
    def __init__(self):
        self.ops = []
        self.links = []

    # Semua y dihitung dari atas halaman.
    def rect(self, x, y, w, h, color, r=0, stroke=None):
        b = H - y - h
        k = r * 0.5523
        if r:
            path = (f"{x + r:.2f} {b:.2f} m {x + w - r:.2f} {b:.2f} l "
                    f"{x + w - r + k:.2f} {b:.2f} {x + w:.2f} {b + r - k:.2f} {x + w:.2f} {b + r:.2f} c "
                    f"{x + w:.2f} {b + h - r:.2f} l "
                    f"{x + w:.2f} {b + h - r + k:.2f} {x + w - r + k:.2f} {b + h:.2f} {x + w - r:.2f} {b + h:.2f} c "
                    f"{x + r:.2f} {b + h:.2f} l "
                    f"{x + r - k:.2f} {b + h:.2f} {x:.2f} {b + h - r + k:.2f} {x:.2f} {b + h - r:.2f} c "
                    f"{x:.2f} {b + r:.2f} l "
                    f"{x:.2f} {b + r - k:.2f} {x + r - k:.2f} {b:.2f} {x + r:.2f} {b:.2f} c h")
        else:
            path = f"{x:.2f} {b:.2f} {w:.2f} {h:.2f} re"
        if stroke:
            self.ops.append(f"{rgb(stroke)} RG 0.9 w {path} S")
        else:
            self.ops.append(f"{rgb(color)} rg {path} f")

    def string(self, x, baseline, text, size, bold=False, color=INK):
        safe = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        self.ops.append(f"BT /{FONTS[bold][0]} {size} Tf {rgb(color)} rg {x:.2f} {H - baseline:.2f} Td ({safe}) Tj ET")

    def text(self, x, y, w, markup, size=9.4, color=INK, bold=False, lead=1.38, draw=True):
        """Teks dengan **tebal** dan [tautan](url). Mengembalikan y di bawah teks."""
        words, glue = [], False
        for part in re.split(r"(\*\*.+?\*\*|\[.+?\]\(.+?\))", markup):
            if not part:
                continue
            b, url = bold, None
            if part.startswith("**"):
                part, b = part[2:-2], True
            elif part.startswith("["):
                part, url = re.match(r"\[(.+?)\]\((.+?)\)", part).groups()
            for i, word in enumerate(part.split(" ")):
                if word:
                    words.append((word, b, url, glue and i == 0))
                    glue = True
                if i < len(part.split(" ")) - 1:
                    glue = False
        lines, line, used = [], [], 0
        for word, b, url, stick in words:
            space = 0 if (stick or not line) else width(" ", b, size)
            need = width(word, b, size)
            if line and not stick and used + space + need > w:
                lines.append(line)
                line, used, space = [], 0, 0
            line.append((used + space, word, b, url, need))
            used += space + need
        if line:
            lines.append(line)
        step = size * lead
        for n, ln in enumerate(lines):
            base = y + n * step + size * 0.95
            if not draw:
                continue
            for dx, word, b, url, ww in ln:
                self.string(x + dx, base, word, size, b, BLUE if url else color)
            for url in dict.fromkeys(item[3] for item in ln if item[3]):
                seg = [item for item in ln if item[3] == url]
                x1, x2 = x + seg[0][0], x + seg[-1][0] + seg[-1][4]
                self.ops.append(f"{rgb(BLUE)} RG 0.5 w {x1:.2f} {H - base - 1.6:.2f} m {x2:.2f} {H - base - 1.6:.2f} l S")
                self.links.append((x1, H - base - 3, x2, H - base + size, url))
        return y + len(lines) * step

    def bullets(self, x, y, w, items, size=9.4):
        for item in items:
            self.rect(x + 1, y + size * 0.55, 3, 3, BLUE)
            y = self.text(x + 11, y, w - 11, item, size) + 2
        return y

    def header(self, label):
        lw = 92
        s = lw / 695  # titik PDF per piksel logo sumber
        self.icon(M, M, s)
        self.ops.append(f"q {(695 - WORD_X) * s:.2f} 0 0 {lw * LOGO_RATIO:.2f} {M + WORD_X * s:.2f} {H - M - lw * LOGO_RATIO:.2f} cm /Logo Do Q")
        self.string(W - M - width(label, True, 8.5), M + 14, label, 8.5, True, MUT)
        self.rect(M, M + lw * LOGO_RATIO + 8, CW, 1.6, BLUE)
        return M + lw * LOGO_RATIO + 22

    def icon(self, x, y, s):
        """Gelembung bintang sebagai vektor, supaya tetap tajam saat diperbesar."""
        def pt(u, v):  # koordinat pada kisi 640 x 640 (4x logo sumber)
            return f"{x + u * s / 4:.2f} {H - y - v * s / 4:.2f}"

        def curve(a, b, c):
            return f"{pt(*a)} {pt(*b)} {pt(*c)} c"

        bubble = " ".join([
            pt(126, 4) + " m", pt(468, 4) + " l",
            curve((537, 4), (593, 60), (593, 129)), pt(593, 384) + " l",
            curve((593, 453), (537, 509), (468, 509)), pt(278, 509) + " l",
            pt(136, 584) + " l",
            curve((120, 592), (105, 580), (108, 563)), pt(120, 501) + " l",
            curve((52, 492), (0, 444), (0, 384)), pt(0, 129) + " l",
            curve((0, 60), (57, 4), (126, 4)), "h",
        ])
        star = [(297, 91), (346, 196), (464, 209), (380, 289), (400, 408),
                (297, 354), (192, 408), (212, 290), (129, 210), (248, 195)]
        self.ops.append(f"{rgb(LOGO_BLUE)} rg {bubble} f")
        self.ops.append(f"1 1 1 rg {pt(*star[0])} m " + " ".join(pt(*q) + " l" for q in star[1:]) + " h f")

    def image(self, name, x, y, w, h):
        self.ops.append(f"q {w:.2f} 0 0 {h:.2f} {x:.2f} {H - y - h:.2f} cm /{name} Do Q")

    def footer(self, number, total):
        foot = H - M - 14
        self.rect(M, foot - 4, CW, 0.8, LINE)
        self.text(M, foot + 3, 260, f"Bantuan: [WhatsApp 0852-8455-5235]({WA})", 8.5, MUT)
        label = f"Halaman {number} dari {total}"
        self.string(W - M - width(label, False, 8.5), foot + 3 + 8.5 * 0.95, label, 8.5, False, MUT)
        return foot - 4

    def title(self, y, text):
        return self.text(M, y, CW, text, 11.5, BLUE, True) + 3

    def boxed(self, y, heading, items):
        def body(draw):
            top = y + 9
            if draw:
                top = self.text(M + 11, top, CW - 22, heading, 9.4, bold=True) + 3
                return self.bullets(M + 11, top, CW - 22, items)
            top = self.text(M + 11, top, CW - 22, heading, bold=True, draw=False) + 3
            for item in items:
                top = self.text(M + 22, top, CW - 33, item, draw=False) + 2
            return top
        end = body(False) + 6
        self.rect(M, y, CW, end - y, SOFT, r=8)
        body(True)
        return end


LOGO_BLUE, LOGO_NAVY = "1d52ec", "172449"
WORD_X = 172  # tulisan "ripiw.id" mulai di piksel ini pada logo sumber (695 x 160)
LOGO_RATIO = 160 / 695


def wordmark():
    """Potong tulisan dari logo, perbesar 4x, lalu haluskan tepinya (sumbernya bergerigi)."""
    alpha = Image.open(LOGO).convert("RGBA").getchannel("A").crop((WORD_X, 0, 695, 160))
    big = alpha.resize((alpha.width * 8, alpha.height * 8), Image.BICUBIC).filter(ImageFilter.GaussianBlur(6))
    mask = big.point(lambda v: 255 if v >= 128 else 0).resize((alpha.width * 4, alpha.height * 4), Image.LANCZOS)
    out = Image.new("RGB", mask.size, "white")
    out.paste("#" + LOGO_NAVY, mask=mask)
    return out


logo = wordmark()

# ───────────────────────── Isi panduan ─────────────────────────
def numbered(page, x, y, w, items, gap=5, radius=7):
    for n, item in enumerate(items, 1):
        page.rect(x, y, radius * 2, radius * 2, BLUE, r=radius)
        page.string(x + radius - width(str(n), True, 8) / 2, y + radius + 2.9, str(n), 8, True, WHITE)
        y = max(page.text(x + radius * 2 + 7, y + 1, w - radius * 2 - 7, item), y + radius * 2) + gap
    return y


def product(page, y, label, heading, photo, steps):
    page.rect(M, y, CW, 22, BLUE, r=6)
    page.text(M + 10, y + 5, CW - 20, f"{label}  {heading}", 10.5, WHITE, True)
    y += 30
    iw, ih = 96, 135
    page.image(photo, M, y, iw, ih)
    end = numbered(page, M + iw + 11, y, CW - iw - 11, steps)
    return max(end, y + ih)


# Halaman 1: sesuai yang dibeli
p1 = Page()
y = p1.header("Mulai di sini")
y = p1.text(M, y, CW, "Anda beli yang mana?", 17, bold=True, lead=1.2) + 3
y = p1.text(M, y, CW, "Baca bagian A atau B sesuai pembelian Anda, lalu lanjut ke halaman 2.") + 9
y = product(p1, y, "A.", "Desain QR (cetak sendiri, tanpa NFC)", "Desain", [
    "File desain dikirim lewat WhatsApp. Simpan di HP atau komputer.",
    "Cetak di percetakan: kertas, stiker, tent card, atau akrilik. Paling pas ukuran A6 (105 \u00d7 148 mm).",
    "Scan hasil cetaknya untuk memastikan terbaca.",
    "Pajang di kasir atau meja.",
]) + 12
y = product(p1, y, "B.", "Stand akrilik (QR dan NFC)", "Stand", [
    "Stand sudah jadi. NFC sudah aktif, tidak perlu diatur.",
    "Letakkan di kasir atau meja yang mudah dijangkau pelanggan.",
    "Coba scan QR dengan kamera HP.",
    "Coba NFC: dekatkan HP ke tanda **Tap NFC** di pojok kanan atas.",
]) + 6
y = p1.boxed(y, "Cara pakai NFC", [
    "**iPhone XR, XS, atau lebih baru:** layar menyala, dekatkan bagian atas HP, lalu ketuk notifikasi yang muncul.",
    "**Android:** aktifkan NFC di pengaturan, lalu dekatkan bagian belakang HP.",
])
assert y <= p1.footer(1, 3) - 4, f"Halaman 1 kepenuhan: {y:.0f}"

# Halaman 2: aktivasi, sama untuk keduanya
p2 = Page()
y = p2.header("Aktivasi")
y = p2.text(M, y, CW, "Aktifkan dalam 6 langkah", 17, bold=True, lead=1.2) + 3
y = p2.text(M, y, CW, "Sama untuk Desain QR maupun stand.") + 8
y = p2.boxed(y, "Siapkan dulu:", [
    "Kode kartu dan PIN 6 angka dari ripiw.id",
    "Usaha Anda sudah punya profil di Google Maps",
]) + 11

steps = [
    ("Salin tautan Google Maps usaha Anda",
     "Buka Google Maps, cari tempat usaha, ketuk **Bagikan**, lalu **Salin tautan**."),
    ("Buka formulir aktivasi",
     "Scan QR Anda, atau tempel HP ke stand (NFC). Bisa juga buka r.ripiw.id/KODE, ganti KODE dengan kode kartu Anda."),
    ("Isi formulir, lalu ketuk Aktifkan",
     "Tempel tautan Maps dan masukkan PIN. Nama pemilik dan WhatsApp penerima keluhan boleh dikosongkan."),
    ("Masuk ke dasbor",
     "Ketuk \u201cBuka dasbor dan lengkapi pengaturan\u201d, lalu ketik PIN. Lain kali buka [app.ripiw.id](https://app.ripiw.id)."),
    ("Lengkapi di Pengaturan",
     "Buat Nama login yang mudah diingat, tekan **Hubungkan Telegram** lalu Start di Telegram. Logo dan WhatsApp toko opsional."),
    ("Cek halaman ulasan",
     "Ketuk \u201cBuka halaman ulasan\u201d dan pastikan nama tempatnya sudah benar."),
]
for n, (head, body) in enumerate(steps, 1):
    p2.rect(M, y, 16, 16, BLUE, r=8)
    p2.string(M + 8 - width(str(n), True, 9) / 2, y + 11.2, str(n), 9, True, WHITE)
    y = p2.text(M + 24, y + 1, CW - 24, head, bold=True)
    y = p2.text(M + 24, y, CW - 24, body) + 5

box = 76
top = H - M - 14 - 4 - box - 8
assert y <= top, f"Halaman 2 kepenuhan: {y:.0f} > {top:.0f}"
p2.footer(2, 3)
p2.rect(M, top, CW, box, None, r=8, stroke=LINE)
rows = QR.read_text().split()
cell = 58 / len(rows)
for r, row in enumerate(rows):
    for c, bit in enumerate(row):
        if bit == "1":
            p2.rect(M + 10 + c * cell, top + 9 + r * cell, cell + 0.05, cell + 0.05, INK)
p2.links.append((M + 10, H - top - 67, M + 68, H - top - 9, VIDEO))
t = p2.text(M + 82, top + 17, CW - 90, "Tonton video panduannya", 11.5, bold=True) + 3
t = p2.text(M + 82, t, CW - 90, "Scan QR ini, atau buka:")
p2.text(M + 82, t, CW - 90, f"[ripiw.id/ripiwid_aktivasi.mp4]({VIDEO})")

# Halaman 3: setelah aktif
p3 = Page()
y = p3.header("Setelah aktif")
y = p3.title(y, "Isi dasbor Anda")
for name, desc in [
    ("Beranda", "Ringkasan dan hal yang perlu ditangani."),
    ("Masukan", "Pesan pelanggan, berstatus Baru, Ditangani, atau Selesai. Balas lewat WhatsApp bila pelanggan mengizinkan dihubungi."),
    ("Analitik", "Kunjungan, klik tombol ulasan, jumlah masukan, dan sumber scan."),
    ("Pengaturan", "Profil, logo, Telegram, ganti tempat, ganti PIN, dan desain QR (bisa diunduh ulang kapan saja)."),
]:
    p3.text(M, y, 70, name, bold=True)
    y = p3.text(M + 72, y, CW - 72, desc) + 2
y = p3.title(y + 7, "Pasang dasbor di layar utama HP")
y = p3.bullets(M, y, CW, [
    "**Android (Chrome):** menu titik tiga, lalu \u201cTambahkan ke layar utama\u201d.",
    "**iPhone (Safari):** tombol Bagikan, lalu \u201cTambah ke Layar Utama\u201d.",
])
y = p3.title(y + 7, "Kalau ada masalah")
y = p3.bullets(M, y, CW, [
    "**QR tidak terbaca:** bersihkan permukaannya dan cari cahaya yang cukup. Untuk cetakan sendiri, cetak ulang lebih besar.",
    "**NFC tidak bereaksi:** lepas casing tebal atau coba HP lain. QR tetap bisa dipakai.",
    "**Lupa PIN:** hubungi admin untuk dibuatkan PIN baru.",
])
y = p3.title(y + 7, "Paket Plus")
y = p3.text(M, y, CW, "Bonus 1 bulan saat aktivasi pertama: AI mengelompokkan masukan dan membuat laporan harian. "
                      "Setelah habis, akun kembali ke Basic dan QR tetap berfungsi. Perpanjang Rp10.000 per bulan di "
                      f"[lynk.id/ripiw/x1rlzyer4gm9]({PLUS}) dan tulis kode kartu di catatan pesanan.")
y = p3.boxed(y + 9, "Penting:", [
    "Simpan PIN dan jangan dibagikan.",
    "Ajak semua pelanggan memindai. Jangan menjanjikan hadiah atau diskon untuk ulasan, dan jangan meminta bintang tertentu.",
])
assert y <= p3.footer(3, 3) - 4, f"Halaman 3 kepenuhan: {y:.0f}"


# ───────────────────────── Tulis berkas PDF ─────────────────────────
def build(pages):
    objects = []

    def add(body):
        objects.append(body)
        return len(objects)

    def stream(data, extra=""):
        packed = zlib.compress(data)
        head = f"<< {extra} /Length {len(packed)} /Filter /FlateDecode >>\nstream\n".encode()
        return add(head + packed + b"\nendstream")

    catalog, tree = add(b""), add(b"")
    def font(bold):
        _, name, path = FONTS[bold]
        data = path.read_bytes()
        file = stream(data, f"/Length1 {len(data)}")
        desc = add(f"<< /Type /FontDescriptor /FontName /{name} /Flags 32 /FontBBox [-665 -325 2000 1040] /ItalicAngle 0 "
                   f"/Ascent 905 /Descent -212 /CapHeight 716 /StemV {120 if bold else 80} /FontFile2 {file} 0 R >>".encode())
        widths = " ".join(str(round(width(bytes([c]).decode("cp1252", "ignore"), bold, 1000))) for c in range(32, 256))
        return add(f"<< /Type /Font /Subtype /TrueType /BaseFont /{name} /Encoding /WinAnsiEncoding "
                   f"/FirstChar 32 /LastChar 255 /Widths [{widths}] /FontDescriptor {desc} 0 R >>".encode())

    f1, f2 = font(False), font(True)
    size = f"/Type /XObject /Subtype /Image /Width {logo.width} /Height {logo.height} /BitsPerComponent 8"
    xobjects = {"Logo": stream(logo.tobytes(), f"{size} /ColorSpace /DeviceRGB")}
    for name, (path, box) in FOTO.items():
        photo = Image.open(path).convert("RGB")
        if box:
            photo = photo.crop(box)
        photo.thumbnail((500, 700))
        jpeg = io.BytesIO()
        photo.save(jpeg, "JPEG", quality=84)
        data = jpeg.getvalue()
        xobjects[name] = add(f"<< /Type /XObject /Subtype /Image /Width {photo.width} /Height {photo.height} /ColorSpace /DeviceRGB "
                             f"/BitsPerComponent 8 /Filter /DCTDecode /Length {len(data)} >>\nstream\n".encode() + data + b"\nendstream")
    images = " ".join(f"/{name} {number} 0 R" for name, number in xobjects.items())
    kids = []
    for page in pages:
        content = stream("\n".join(page.ops).encode("cp1252"))
        annots = " ".join(
            f"{add(f'<< /Type /Annot /Subtype /Link /Border [0 0 0] /Rect [{a:.2f} {b:.2f} {c:.2f} {d:.2f}] /A << /S /URI /URI ({url}) >> >>'.encode())} 0 R"
            for a, b, c, d, url in page.links)
        kids.append(add(
            f"<< /Type /Page /Parent {tree} 0 R /MediaBox [0 0 {W} {H}] /Contents {content} 0 R /Annots [{annots}] "
            f"/Resources << /Font << /F1 {f1} 0 R /F2 {f2} 0 R >> /XObject << {images} >> >> >>".encode()))
    objects[catalog - 1] = f"<< /Type /Catalog /Pages {tree} 0 R /Lang (id) >>".encode()
    objects[tree - 1] = f"<< /Type /Pages /Count {len(kids)} /Kids [{' '.join(f'{k} 0 R' for k in kids)}] >>".encode()
    info = add(b"<< /Title (Panduan aktivasi ripiw.id) /Author (ripiw.id) >>")

    out = bytearray(b"%PDF-1.6\n%\xe2\xe3\xcf\xd3\n")
    offsets = []
    for number, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += f"{number} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode()
    out += "".join(f"{o:010d} 00000 n \n" for o in offsets).encode()
    out += f"trailer\n<< /Size {len(objects) + 1} /Root {catalog} 0 R /Info {info} 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return bytes(out)


OUT.write_bytes(build([p1, p2, p3]))
print(f"{OUT.relative_to(ROOT)}: {OUT.stat().st_size // 1024} KB")
