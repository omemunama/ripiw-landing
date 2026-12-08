/**
 * Pola mirip QR untuk ilustrasi saja (bukan kode yang bisa dipindai).
 * Deterministik, dibuat saat build, dikembalikan sebagai satu path SVG.
 */
export function fauxQr(size = 25, seed = 7): string {
  let s = seed;
  const rnd = () => ((s = (s * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff);
  const finder = (x: number, y: number) => x < 8 && y < 8;
  const inFinder = (x: number, y: number) =>
    finder(x, y) || finder(size - 1 - x, y) || finder(x, size - 1 - y);
  let d = "";
  const sq = (x: number, y: number, w: number) => (d += `M${x} ${y}h${w}v${w}h-${w}z`);
  for (let y = 0; y < size; y++)
    for (let x = 0; x < size; x++) if (!inFinder(x, y) && rnd() > 0.52) sq(x, y, 1);
  for (const [fx, fy] of [[0, 0], [size - 7, 0], [0, size - 7]]) {
    d += `M${fx} ${fy}h7v7h-7zM${fx + 1} ${fy + 1}v5h5v-5z`;
    sq(fx + 2, fy + 2, 3);
  }
  return d;
}
