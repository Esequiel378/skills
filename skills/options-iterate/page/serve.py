"""The options-iterate review page: served on this PC, or as one file for an Artifact.

serve.py <folder> [port]    serves the page at http://127.0.0.1:<port>/ (8765, or the next free one) and saves every pick
serve.py <folder> --wait    waits until the user says they are done, then prints their feedback
serve.py <folder> --static  writes <folder>/index.html, which works with no server
serve.py <folder> --check   only checks page.json

<folder>/page.json says what is up. The picks land in <folder>/feedback.txt, in SKILL.md's feedback format,
and in <folder>/picks.json, which the page reads back.
"""
import json, mimetypes, os, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from urllib.parse import parse_qs, urlsplit

HERE, LOCK = Path(__file__).parent, Lock()
TYPES = {".flac": "audio/flac", ".m4a": "audio/mp4", ".ogg": "audio/ogg", ".opus": "audio/ogg", ".wav": "audio/wav", ".webp": "image/webp",
         ".avif": "image/avif", ".mp4": "video/mp4", ".webm": "video/webm", ".html": "text/html; charset=utf-8"}


def read(folder, name, empty):
    p = folder / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else empty


def write(folder, name, value):
    tmp = folder / (name + ".part")
    tmp.write_text(json.dumps(value, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, folder / name)


def assets(page):
    return [a for g in page["groups"] for a in g["assets"]]


def lanes(a):
    return ([a["now"]] if a.get("now") else []) + a["candidates"]


def paths(page):
    return {f["path"] for a in assets(page) for c in lanes(a) for f in c.get("files", [])}


def inside(folder, p):
    f = (folder / p).resolve()
    return folder.resolve() in f.parents and f.is_file()


def problems(folder, page):
    seen, out = set(), []
    for a in assets(page):
        if a["id"] in seen:
            out.append(f"{a['id']}: the id is used twice")
        seen.add(a["id"])
        ids = [c["id"] for c in a["candidates"]]
        if not ids or len(ids) != len(set(ids)):
            out.append(f"{a['id']}: needs candidates, each with its own id")
        for c in a["candidates"]:
            if not c.get("files") and c.get("text") is None:
                out.append(f"{a['id']} {c['id']}: has no files and no text")
    return out + [f"{p}: is not a file inside {folder}" for p in sorted(paths(page)) if not inside(folder, p)]


class Server(ThreadingHTTPServer):
    # on Windows this would let two servers share one port, and the browser would reach either
    allow_reuse_address = os.name != "nt"


def serve(folder, port):
    for p in range(port, port + 20) if port else [0]:
        try:
            server = Server(("127.0.0.1", p), Page)
        except OSError:
            continue
        server.folder = folder
        return server
    sys.exit(f"no free port from {port} on")


class Page(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def send(self, body, kind="application/json; charset=utf-8", status=200, more=()):
        body = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        for k, v in (("Content-Type", kind), ("Content-Length", str(len(body))), ("Cache-Control", "no-store"), ("X-Content-Type-Options", "nosniff"), *more):
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def local(self):
        return self.headers.get("Host") in {f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}"}

    def do_GET(self):
        if not self.local():
            return self.send({"error": "wrong host"}, status=403)
        folder, url = self.server.folder, urlsplit(self.path)
        if url.path == "/":
            return self.send((HERE / "index.html").read_bytes(), "text/html; charset=utf-8")
        if url.path == "/page.json":
            return self.send(read(folder, "page.json", {"title": "Options", "groups": []}))
        if url.path == "/picks.json":
            return self.send(read(folder, "picks.json", {}))
        if url.path == "/file":
            p = (parse_qs(url.query).get("p") or [""])[0]
            # only what page.json names, and only inside the folder, can be read
            if p in paths(read(folder, "page.json", {"groups": []})) and inside(folder, p):
                return self.media(folder / p)
        self.send({"error": "not found"}, status=404)

    def media(self, f):
        kind = TYPES.get(f.suffix.lower()) or mimetypes.guess_type(f.name)[0] or "application/octet-stream"
        # a candidate's page runs apart from this one: it can't read or change the picks
        more = [("Content-Security-Policy", "sandbox allow-scripts")] if kind.startswith("text/html") or f.suffix.lower() == ".svg" else []
        body, r = f.read_bytes(), self.headers.get("Range", "")
        if r.startswith("bytes=") and "," not in r:
            a, _, b = r[6:].partition("-")
            first = int(a) if a else max(0, len(body) - int(b))
            last = min(int(b), len(body) - 1) if a and b else len(body) - 1
            if first <= last:
                return self.send(body[first:last + 1], kind, 206, [*more, ("Content-Range", f"bytes {first}-{last}/{len(body)}")])
        self.send(body, kind, more=[*more, ("Accept-Ranges", "bytes")])

    def do_POST(self):
        if not self.local() or self.headers.get("Origin", "") != "http://" + self.headers["Host"] or not self.headers.get("Content-Type", "").startswith("application/json"):
            return self.send({"error": "refused"}, status=403)
        n = int(self.headers.get("Content-Length", 0))
        if n > 1_000_000:
            self.close_connection = True
            return self.send({"error": "too long"}, status=413)
        try:
            m = json.loads(self.rfile.read(n) or b"{}")
        except ValueError:
            return self.send({"error": "not JSON"}, status=400)
        folder = self.server.folder
        with LOCK:
            if self.path == "/pick":
                a = next((a for a in assets(read(folder, "page.json", {"groups": []})) if a["id"] == m.get("id")), None)
                if not a or m.get("round") != a["round"] or m.get("pick") not in [None, "now"] + [c["id"] for c in a["candidates"]]:
                    return self.send({"error": "unknown asset, round or candidate"}, status=400)
                picks = read(folder, "picks.json", {})
                picks[a["id"]] = {"round": a["round"], "pick": m["pick"], "note": str(m.get("note", "")).strip()}
                write(folder, "picks.json", picks)
            elif self.path != "/done":
                return self.send({"error": "not found"}, status=404)
            (folder / "feedback.txt").write_text(str(m.get("feedback", "")) + "\n", encoding="utf-8")
            if self.path == "/done":
                (folder / "done").touch()
        self.send({"saved": True})


def static(folder, page):
    slot = '<script type="application/json" id="data"></script>'
    html = (HERE / "index.html").read_text(encoding="utf-8")
    assert slot in html
    data = json.dumps(page, ensure_ascii=False).replace("<", "\\u003c")
    (folder / "index.html").write_text(html.replace(slot, slot.replace("></", f">{data}</")), encoding="utf-8")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    folder, how = Path(sys.argv[1]), (sys.argv[2:] or ["8765"])[0]
    page = read(folder, "page.json", None)
    if page is None:
        sys.exit(f"{folder / 'page.json'} is missing")
    bad = problems(folder, page)
    if bad:
        sys.exit("\n".join(bad))
    if how == "--static":
        static(folder, page)
        print(folder / "index.html", "and the files it names:", *sorted(paths(page)), sep="\n")
    elif how == "--wait":
        while not (folder / "done").exists():
            time.sleep(1)
        # gone once read, so a press between two waits is not lost
        (folder / "done").unlink()
        print((folder / "feedback.txt").read_text(encoding="utf-8"))
    elif how == "--check":
        print(len(assets(page)), "assets,", len(paths(page)), "files, all there")
    else:
        server = serve(folder, int(how))
        print(f"http://127.0.0.1:{server.server_port}/", flush=True)
        server.serve_forever()
