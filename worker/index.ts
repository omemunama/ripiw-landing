// Worker tipis di depan aset statis: www.ripiw.id dialihkan permanen ke ripiw.id,
// semua yang lain diteruskan ke aset hasil build (header dari dist/_headers tetap berlaku).
type Env = { ASSETS: { fetch(request: Request): Promise<Response> } };

/**
 * Aset statis tidak menjawab permintaan Range, padahal Safari/iOS menolak memutar video tanpa itu
 * dan peramban lain membutuhkannya untuk melompat posisi. Untuk file video (kecil, sekitar 10 MB),
 * Worker mengambil file utuh lalu memotong sesuai Range yang diminta.
 */
async function serveVideo(request: Request, env: Env): Promise<Response> {
  const full = await env.ASSETS.fetch(new Request(request.url, { method: "GET" }));
  const range = request.headers.get("Range");
  if (!full.ok || !range) {
    const headers = new Headers(full.headers);
    headers.set("Accept-Ranges", "bytes");
    return new Response(request.method === "HEAD" ? null : full.body, { status: full.status, headers });
  }

  const buf = await full.arrayBuffer();
  const total = buf.byteLength;
  const m = /^bytes=(\d*)-(\d*)$/.exec(range.trim());
  let start = m && m[1] !== "" ? Number(m[1]) : NaN;
  let end = m && m[2] !== "" ? Number(m[2]) : NaN;
  if (m && Number.isNaN(start) && !Number.isNaN(end)) {
    start = Math.max(0, total - end); // "bytes=-N": N byte terakhir
    end = total - 1;
  } else if (m && !Number.isNaN(start) && Number.isNaN(end)) {
    end = total - 1;
  }
  if (!m || Number.isNaN(start) || Number.isNaN(end) || start > end || start >= total) {
    return new Response(null, { status: 416, headers: { "Content-Range": `bytes */${total}` } });
  }
  end = Math.min(end, total - 1);

  const headers = new Headers(full.headers);
  headers.set("Accept-Ranges", "bytes");
  headers.set("Content-Range", `bytes ${start}-${end}/${total}`);
  headers.set("Content-Length", String(end - start + 1));
  return new Response(request.method === "HEAD" ? null : buf.slice(start, end + 1), { status: 206, headers });
}

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const url = new URL(request.url);
    if (url.hostname === "www.ripiw.id") {
      url.hostname = "ripiw.id";
      return Response.redirect(url.toString(), 301);
    }
    if (url.pathname.endsWith(".mp4") && (request.method === "GET" || request.method === "HEAD")) {
      return serveVideo(request, env);
    }
    return env.ASSETS.fetch(request);
  },
};
