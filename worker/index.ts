// Worker tipis di depan aset statis: www.ripiw.id dialihkan permanen ke ripiw.id,
// semua yang lain diteruskan ke aset hasil build (header dari dist/_headers tetap berlaku).
type Env = { ASSETS: { fetch(request: Request): Promise<Response> } };

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const url = new URL(request.url);
    if (url.hostname === "www.ripiw.id") {
      url.hostname = "ripiw.id";
      return Response.redirect(url.toString(), 301);
    }
    return env.ASSETS.fetch(request);
  },
};
