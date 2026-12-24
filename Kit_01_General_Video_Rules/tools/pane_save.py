# -*- coding: utf-8 -*-
"""Save files from a page in Claude's browser straight into a folder, with no "Save As" window.

Why: every normal download in the built-in browser opens a save window that Omar has to click
(Omar, 24 Dec 2026: make the no-window way the default for the whole workflow).

How it works: this script listens on 127.0.0.1 only, behind a random token, for a few minutes.
It prints a JavaScript snippet. Run the snippet once in the page (javascript_tool), then press the
site's own Download button: the finished file is posted here instead of going to the browser.

    python -I -X utf8 pane_save.py "D:/.../footage/AI" --minutes 10      # run in the background

In the page after the snippet:
    click Download once                -> saved under the name the site gives
    await __save(url, "L01.jpg")       -> save one URL under your own name (images)
    JSON.stringify(__saved)            -> what was saved, sizes and errors

A page reload removes the snippet: run it again. If a site blocks it (CSP), __saved shows
"Failed to fetch": reload the page and use the normal button once.
"""
import argparse
import http.server
import json
import os
import re
import secrets
import sys
import threading
import urllib.parse

EXT = r"jpg|jpeg|png|webp|gif|svg|mp4|mov|webm|wav|mp3|m4a|ogg|zip|pdf|srt"
MAX = 4_000_000_000

JS = """(()=>{const P='http://127.0.0.1:%(port)d/%(token)s/';window.__saved=[];
const put=async(b,n)=>{const e={name:n,size:b.size,status:'sending'};__saved.push(e);try{const r=await fetch(P+encodeURIComponent(n),{method:'POST',body:b});e.status=r.status;e.file=await r.text()}catch(x){e.status=String(x)}return e};
window.__save=async(u,n)=>{try{const r=await fetch(u);if(!r.ok)throw new Error('HTTP '+r.status);return await put(await r.blob(),n)}catch(x){const e={name:n,status:String(x)};__saved.push(e);return e}};
if(window.__paneHook)return 'updated';window.__paneHook=1;
const take=a=>{const h=a.href||'';if(!h||!(a.hasAttribute('download')||h.startsWith('blob:')))return false;window.__save(h,a.download||'file');return true};
const oc=HTMLAnchorElement.prototype.click;HTMLAnchorElement.prototype.click=function(){if(!take(this))return oc.call(this)};
document.addEventListener('click',e=>{const a=e.target&&e.target.closest&&e.target.closest('a[download]');if(a&&take(a)){e.preventDefault();e.stopImmediatePropagation()}},true);return 'ready'})()"""


def clean(name, ctype):
    name = re.sub(r"[^\w\-. ]+", "_", os.path.basename(name.replace("\\", "/"))).strip(" .") or "file"
    if not re.search(r"\.(%s)$" % EXT, name, re.I):
        guess = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp", "video/mp4": "mp4",
                 "audio/mpeg": "mp3", "audio/wav": "wav", "application/zip": "zip"}.get(ctype)
        if not guess:
            return None
        name += "." + guess
    return name[-150:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--minutes", type=float, default=10)
    ap.add_argument("--port", type=int, default=0)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    token = secrets.token_hex(12)
    lock = threading.Lock()

    class H(http.server.BaseHTTPRequestHandler):
        def reply(self, code, text=""):
            body = text.encode("utf-8")
            self.send_response(code)
            self.send_header("Access-Control-Allow-Origin", self.headers.get("Origin", "null"))
            self.send_header("Access-Control-Allow-Private-Network", "true")
            self.send_header("Access-Control-Allow-Methods", "POST")
            self.send_header("Access-Control-Allow-Headers", "content-type")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_OPTIONS(self):
            self.reply(204)

        def do_POST(self):
            parts = self.path.split("/", 2)
            size = int(self.headers.get("Content-Length") or 0)
            ctype = (self.headers.get("Content-Type") or "").split(";")[0]
            if len(parts) != 3 or not secrets.compare_digest(parts[1], token) or not 0 < size < MAX:
                self.close_connection = True
                return self.reply(403, "refused")
            name = clean(urllib.parse.unquote(parts[2]), ctype)
            if not name:
                self.close_connection = True
                return self.reply(415, "file type not allowed")
            with lock:  # never overwrite: pick a free name and reserve it
                stem, ext = os.path.splitext(name)
                n, path = 1, os.path.join(a.out, name)
                while os.path.exists(path) or os.path.exists(path + ".part"):
                    n += 1
                    path = os.path.join(a.out, "%s_%d%s" % (stem, n, ext))
                f = open(path + ".part", "wb")
            left = size
            with f:
                while left > 0:
                    chunk = self.rfile.read(min(left, 1 << 20))
                    if not chunk:
                        break
                    f.write(chunk)
                    left -= len(chunk)
            if left:
                os.remove(path + ".part")
                print("CUT", name, flush=True)
                return self.reply(400, "incomplete")
            os.replace(path + ".part", path)
            print("SAVED", size, path, flush=True)
            self.reply(200, os.path.basename(path))

        def log_message(self, *_):
            pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", a.port), H)
    t = threading.Timer(a.minutes * 60, srv.shutdown)
    t.daemon = True
    t.start()
    print(JS % {"port": srv.server_address[1], "token": token}, flush=True)
    print("LISTENING", json.dumps(os.path.abspath(a.out), ensure_ascii=False), "for", a.minutes, "min", flush=True)
    srv.serve_forever()
    print("CLOSED", flush=True)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
