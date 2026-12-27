"""Makes src/page/poster.webp, the still picture that the page shows while the 3D model loads.
Run this again after a visible change of the truck, then build the page again.
1. python src/page/assemble.py test, start the preview server and open _t.html
2. python src/tools/make_poster.py      waits for one picture on 127.0.0.1:8472
3. Run in the page: T.wholeTruck(); T.poster()"""
import http.server, pathlib
OUT = pathlib.Path(__file__).resolve().parents[1]/'page'/'poster.webp'
class Get(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        b = self.rfile.read(int(self.headers['Content-Length'])); ok = b[:4] == b'RIFF' and b[8:12] == b'WEBP'
        if ok: OUT.write_bytes(b); print('poster', len(b), 'bytes', flush=True)
        self.send_response(200 if ok else 400); self.send_header('Access-Control-Allow-Origin', '*'); self.end_headers(); self.wfile.write(b'ok' if ok else b'not webp')
    def log_message(self, *a): pass
with http.server.HTTPServer(('127.0.0.1', 8472), Get) as s: s.timeout = 300; s.handle_request()
