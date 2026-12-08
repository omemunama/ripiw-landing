// Membuat public/og.png (1200×630) dari SVG + logo. Jalankan: pnpm og
import sharp from "sharp";
import { readFile } from "node:fs/promises";

const W = 1200, H = 630;
const logo = await sharp(await readFile("src/assets/logo-white.png")).resize({ width: 260 }).toBuffer();

const svg = `
<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}">
  <rect width="100%" height="100%" fill="#faf8ff"/>
  <rect x="0" y="470" width="${W}" height="160" fill="#ededf9"/>
  <rect x="0" y="470" width="${W}" height="3" fill="#fff"/>
  <g font-family="Helvetica Neue, Arial, sans-serif" fill="#191b23">
    <text x="72" y="190" font-size="68" font-weight="800" letter-spacing="-2.5">Satu kartu di kasir.</text>
    <text x="72" y="270" font-size="68" font-weight="800" letter-spacing="-2.5">Dua cara pelanggan</text>
    <text x="72" y="350" font-size="68" font-weight="800" letter-spacing="-2.5">bersuara.</text>
    <text x="72" y="420" font-size="28" fill="#434655">Ulasan Google Maps atau masukan langsung ke pemilik.</text>
  </g>
  <g transform="translate(860 110)">
    <rect x="0" y="6" width="270" height="370" rx="22" fill="#00359a"/>
    <rect x="0" y="0" width="270" height="370" rx="22" fill="#004ac6"/>
    <rect x="65" y="118" width="140" height="140" rx="12" fill="#fff"/>
    <g fill="#14224b">
      <path d="M81 134h38v38h-38zM87 140v26h26v-26z" fill-rule="evenodd"/><rect x="93" y="146" width="14" height="14"/>
      <path d="M151 134h38v38h-38zM157 140v26h26v-26z" fill-rule="evenodd"/><rect x="163" y="146" width="14" height="14"/>
      <path d="M81 204h38v38h-38zM87 210v26h26v-26z" fill-rule="evenodd"/><rect x="93" y="216" width="14" height="14"/>
      <rect x="131" y="186" width="10" height="10"/><rect x="151" y="196" width="10" height="10"/><rect x="171" y="186" width="10" height="10"/>
      <rect x="131" y="216" width="10" height="10"/><rect x="161" y="226" width="10" height="10"/><rect x="181" y="214" width="10" height="10"/>
      <rect x="141" y="236" width="10" height="10"/><rect x="131" y="146" width="10" height="10"/><rect x="181" y="236" width="10" height="10"/>
    </g>
    <text x="135" y="300" text-anchor="middle" font-family="Helvetica Neue, Arial, sans-serif" font-size="20" font-weight="700" fill="#fff">Tempel ponsel atau pindai QR</text>
  </g>
</svg>`;

await sharp(Buffer.from(svg))
  .composite([{ input: logo, left: 860 + 5, top: 110 + 40 }])
  .png({ compressionLevel: 9 })
  .toFile("public/og.png");
console.log("public/og.png dibuat");
