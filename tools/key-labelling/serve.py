#!/usr/bin/env python3
"""The key-labelling page on this computer only (127.0.0.1). Standard library only.

  python3 serve.py --audio <folder of songs> --list <list.csv: id,file> --labeller <name> [--out <folder>] [--port 8765]

Then open http://127.0.0.1:8765/ in a browser. Every answer is appended to <out>/labels-<name>.csv the moment it is
saved; the last line for a song is its answer. Stop with Ctrl-C at any time and start again with the same command to
carry on where you stopped."""
import argparse, csv, http.server, io, json, os, re

FIELDS = ["labeller", "id", "answer", "home", "mode", "third", "mode_name", "home2", "mode2", "reason", "confidence",
          "style_heard", "note", "seconds", "listened_seconds", "saved_at"]
HERE = os.path.dirname(os.path.abspath(__file__))
a = argparse.ArgumentParser(); a.add_argument("--audio", required=True); a.add_argument("--list", required=True)
a.add_argument("--labeller", required=True); a.add_argument("--out", default="."); a.add_argument("--port", type=int, default=8765)
a = a.parse_args()
name = re.sub(r"[^A-Za-z0-9_-]+", "-", a.labeller).strip("-") or "labeller"
out = os.path.join(a.out, f"labels-{name}.csv")
songs = [{"id": r["id"], "file": r["file"]} for r in csv.DictReader(open(a.list, newline="", encoding="utf-8"))]   # id and file only: nothing else reaches the page
files = {s["file"] for s in songs}

def done():
    if not os.path.exists(out): return {}
    return {r["id"]: r for r in csv.DictReader(open(out, newline="", encoding="utf-8"))}

class H(http.server.BaseHTTPRequestHandler):
    def send(self, body, kind, code=200):
        self.send_response(code); self.send_header("Content-Type", kind); self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        p = self.path.split("?")[0]
        if p in ("/", "/index.html"): return self.send(open(os.path.join(HERE, "index.html"), "rb").read(), "text/html; charset=utf-8")
        if p == "/labeller.js": return self.send(open(os.path.join(HERE, "labeller.js"), "rb").read(), "text/javascript; charset=utf-8")
        if p == "/session": return self.send(json.dumps({"labeller": name, "file": os.path.basename(out), "songs": songs, "done": done()}).encode(), "application/json")
        if p.startswith("/audio/"):
            f = os.path.basename(p[7:])
            if f in files and os.path.exists(os.path.join(a.audio, f)): return self.send(open(os.path.join(a.audio, f), "rb").read(), "audio/mpeg")
        self.send(b"not found", "text/plain", 404)
    def do_POST(self):
        if self.path != "/save": return self.send(b"not found", "text/plain", 404)
        row = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if row.get("id") not in {s["id"] for s in songs}: return self.send(b"unknown song", "text/plain", 400)
        row["labeller"] = name; new = not os.path.exists(out)
        with open(out, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, FIELDS, extrasaction="ignore")
            if new: w.writeheader()
            w.writerow(row); f.flush(); os.fsync(f.fileno())
        self.send(json.dumps({"saved": len(done())}).encode(), "application/json")
    def log_message(self, *x): pass

print(f"{len(songs)} songs, {len(done())} already labelled; answers go to {out}\nopen http://127.0.0.1:{a.port}/  (Ctrl-C to stop)")
http.server.ThreadingHTTPServer(("127.0.0.1", a.port), H).serve_forever()
