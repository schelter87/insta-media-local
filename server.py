from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse
import json, re, sys, tempfile, threading, webbrowser, zipfile
import yt_dlp

__version__ = "1.1.0"

# When packed with PyInstaller, bundled files live in sys._MEIPASS.
ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
HOST = "127.0.0.1"
DEFAULT_PORT = 8765
# Only these files are served to the browser (never the source code or bundled libraries).
STATIC_FILES = {"/": "index.html", "/index.html": "index.html",
                "/favicon.ico": "assets/icon.ico", "/assets/icon.ico": "assets/icon.ico",
                "/assets/logo.webp": "assets/logo.webp"}
# Error codes are translated in the browser (index.html); German text is the fallback.
MESSAGES = {
    "invalid_url": "Bitte einen gültigen HTTPS-Link von instagram.com verwenden.",
    "not_a_post": "Der Link muss zu einem Instagram-Beitrag oder Reel führen.",
    "too_large": "Anfrage ist zu groß.",
    "unknown_endpoint": "Unbekannter Endpunkt.",
    "bad_selection": "Bitte wähle mindestens ein Medium aus (maximal 20).",
    "no_files": "Es wurden keine Dateien geladen. Instagram könnte den Abruf blockieren oder yt-dlp benötigt ein Update.",
}

class AppError(Exception):
    def __init__(self, code):
        super().__init__(MESSAGES.get(code, code))
        self.code = code

INSTAGRAM_HOSTS = {"instagram.com", "www.instagram.com", "m.instagram.com"}

def validate_url(value):
    p = urlparse(value or "")
    host = (p.hostname or "").lower()
    if p.scheme != "https" or not (host in INSTAGRAM_HOSTS or host.endswith(".instagram.com")):
        raise AppError("invalid_url")
    if not re.match(r"^/(p|reel|reels|tv)/[A-Za-z0-9_-]+", p.path):
        raise AppError("not_a_post")
    return value

def clean_name(value, default="instagram_media"):
    name = re.sub(r"[^A-Za-z0-9._-]+", "_", value or default).strip("._")
    return (name[:100] or default)

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def send_json(self, code, payload):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length > 100_000:
            raise AppError("too_large")
        return json.loads(self.rfile.read(length) or b"{}")

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/health":
            return self.send_json(200, {"ok": True, "version": __version__})
        if path in STATIC_FILES:
            self.path = "/" + STATIC_FILES[path]
            return super().do_GET()
        self.send_error(404)

    def do_POST(self):
        try:
            body = self.read_json()
            url = validate_url(body.get("url"))
            if self.path == "/api/extract":
                return self.extract(url)
            if self.path == "/api/download":
                return self.download_selected(url, body.get("indices", []))
            self.send_json(404, {"error_code": "unknown_endpoint", "error": MESSAGES["unknown_endpoint"]})
        except AppError as e:
            self.send_json(400, {"error_code": e.code, "error": MESSAGES.get(e.code, e.code)})
        except Exception as e:
            self.send_json(400, {"error": str(e)[:500]})

    def ydl_options(self, extra=None):
        opts = {
            "quiet": True, "no_warnings": True, "noplaylist": False,
            "socket_timeout": 25, "retries": 1, "fragment_retries": 1,
            "ignoreerrors": False,
        }
        if extra:
            opts.update(extra)
        return opts

    def extract(self, url):
        with yt_dlp.YoutubeDL(self.ydl_options({"skip_download": True})) as ydl:
            info = ydl.extract_info(url, download=False)
        entries = list(info.get("entries") or []) if info.get("_type") == "playlist" else [info]
        items = []
        for entry in entries:
            if not entry:
                continue
            ext = (entry.get("ext") or "").lower()
            kind = "video" if ext in ("mp4", "mov", "webm", "mkv") or entry.get("vcodec", "none") != "none" else "image"
            thumb = entry.get("thumbnail")
            items.append({
                "kind": kind,
                "filename": clean_name(entry.get("title") or entry.get("id"), f"medium_{len(items)+1}"),
                "thumbnail": thumb,
                "duration": entry.get("duration"),
            })
        title = info.get("title") or info.get("id") or ""
        self.send_json(200, {"title": title, "items": items})

    def download_selected(self, url, indices):
        if not isinstance(indices, list) or not indices or len(indices) > 20:
            raise AppError("bad_selection")
        indices = sorted(set(int(i) for i in indices))
        if min(indices) < 0:
            raise AppError("bad_selection")
        with tempfile.TemporaryDirectory(prefix="insta_media_") as tmp:
            # yt-dlp's playlist_items selects individual carousel entries where supported.
            files = []
            for idx in indices:
                opts = self.ydl_options({
                    "outtmpl": str(Path(tmp) / f"medium_{idx+1}.%(ext)s"),
                    "format": "best",
                    "playlist_items": str(idx + 1),
                    "noplaylist": False,
                    "overwrites": True,
                })
                with yt_dlp.YoutubeDL(opts) as ydl:
                    ydl.download([url])
                candidates = [p for p in Path(tmp).glob(f"medium_{idx+1}.*") if p.is_file()]
                # Fallback naming used by some extractor versions.
                if not candidates:
                    candidates = [p for p in Path(tmp).iterdir() if p.is_file() and p not in files]
                if candidates:
                    files.append(candidates[0])
            if not files:
                raise AppError("no_files")
            if len(files) == 1:
                data = files[0].read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "application/octet-stream")
                self.send_header("Content-Disposition", f'attachment; filename="{files[0].name}"')
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return
            zip_path = Path(tmp) / "instagram_medien.zip"
            with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
                for f in files:
                    z.write(f, f.name)
            data = zip_path.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "application/zip")
            self.send_header("Content-Disposition", 'attachment; filename="instagram_medien.zip"')
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    def log_message(self, fmt, *args):
        print("[InstaMedia] " + (fmt % args))

def make_server():
    """Use port 8765; if it is busy, let the OS pick a free one."""
    try:
        return ThreadingHTTPServer((HOST, DEFAULT_PORT), Handler)
    except OSError:
        return ThreadingHTTPServer((HOST, 0), Handler)

if __name__ == "__main__":
    server = make_server()
    url = f"http://{HOST}:{server.server_address[1]}"
    print(f"Insta Media Local {__version__} läuft unter / is running at {url}")
    print("Zum Beenden dieses Fenster schließen oder Strg+C drücken.")
    print("To quit, close this window or press Ctrl+C.")
    if "--no-browser" not in sys.argv:
        threading.Timer(0.8, webbrowser.open, args=(url,)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
