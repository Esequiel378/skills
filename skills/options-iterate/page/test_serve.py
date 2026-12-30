"""python test_serve.py: starts serve.py on a scratch folder and checks what it lets in and out."""
import http.client, json, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).parent


def run(*args):
    return subprocess.run([sys.executable, HERE / "serve.py", *args], capture_output=True, text=True, encoding="utf-8")


with tempfile.TemporaryDirectory() as t:
    top = Path(t)
    folder = top / "page"
    folder.mkdir()
    (top / "secret.txt").write_text("secret")
    (folder / "a.html").write_text("<p>hi</p>")
    page = {"title": "T </script>", "groups": [{"name": "", "assets": [{"id": "x", "round": 2, "candidates": [{"id": "r2-a", "files": [{"path": "a.html"}]}, {"id": "r2-b", "text": "b"}]}]}]}
    save = lambda p: (folder / "page.json").write_text(json.dumps(p), encoding="utf-8")
    save({**page, "groups": [{"name": "", "assets": [{"id": "x", "round": 1, "candidates": [{"id": "r1-a", "files": [{"path": "../secret.txt"}]}]}]}]})
    assert "not a file inside" in run(folder, "--check").stderr
    save(page)
    assert run(folder, "--check").returncode == 0
    run(folder, "--static")
    assert "T \\u003c/script>" in (folder / "index.html").read_text(encoding="utf-8")

    start = lambda port: subprocess.Popen([sys.executable, HERE / "serve.py", folder, port], stdout=subprocess.PIPE, text=True)
    server = start("0")
    try:
        host = server.stdout.readline().strip()[len("http://"):-1]
        second = start(host.split(":")[1])
        other = second.stdout.readline().strip()
        second.kill()
        second.wait()
        assert other and host not in other, "two servers share a port"

        def ask(method, path, body=None, **headers):
            c = http.client.HTTPConnection(host, timeout=10)
            c.request(method, path, None if body is None else json.dumps(body), {"Host": host, "Origin": "http://" + host, "Content-Type": "application/json", **headers})
            r = c.getresponse()
            return r.status, r.read().decode(), r.headers

        pick = {"id": "x", "round": 2, "pick": "r2-b", "note": "more", "feedback": "r2-b: close — more"}
        assert ask("GET", "/")[0] == 200
        assert ask("GET", "/", Host="evil.example")[0] == 403
        assert ask("GET", "/file?p=a.html")[2]["Content-Security-Policy"] == "sandbox allow-scripts"
        assert ask("GET", "/file?p=a.html", Range="bytes=1-3")[:2] == (206, "p>h")
        assert ask("GET", "/file?p=../secret.txt")[0] == 404
        assert ask("GET", "/file?p=page.json")[0] == 404
        assert ask("POST", "/pick", pick, Origin="http://evil.example")[0] == 403
        assert ask("POST", "/pick", {**pick, "pick": "r1-a"})[0] == 400
        assert ask("POST", "/pick", {**pick, "round": 1})[0] == 400
        assert not (folder / "picks.json").exists()
        assert ask("POST", "/pick", pick)[0] == 200
        assert json.loads(ask("GET", "/picks.json")[1]) == {"x": {"round": 2, "pick": "r2-b", "note": "more"}}
        assert ask("POST", "/done", {"feedback": "r2-b: close — more"})[0] == 200
        assert run(folder, "--wait").stdout.strip() == "r2-b: close — more"
        assert not (folder / "done").exists()
    finally:
        server.kill()
        server.wait()
print("ok")
