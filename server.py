"""SignalWalk helper.

Serves the SignalWalk page to this computer only (127.0.0.1) and reads the
current Wi-Fi signal from Windows (`netsh wlan show interfaces`), because a
web page on its own is not allowed to see Wi-Fi strength.

Standard library only. Windows only (it relies on netsh).

Run:  python server.py                 (opens your browser)
      python server.py --port 8780     (use another port)
      python server.py --no-browser
"""

import json
import os
import re
import subprocess
import sys
import time
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

APP = "signalwalk"
HERE = os.path.dirname(os.path.abspath(__file__))
HOST = "127.0.0.1"
DEFAULT_PORT = 8765

# The only files the helper will ever hand out. Anything else in the folder stays private.
FILES = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/my-home.json": ("my-home.json", "application/json"),  # optional, see README
}
# Files that may simply not exist: answered with "204 No Content" instead of an error.
OPTIONAL = {"/my-home.json"}

# The page may only talk to this helper, and may not be shown inside other sites.
CSP = (
    "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
    "img-src 'self' data: blob:; connect-src 'self'; base-uri 'none'; "
    "form-action 'none'; frame-ancestors 'none'"
)

PCT_RE = re.compile(r"^(\d{1,3})\s*%$")
DBM_RE = re.compile(r"^-\d{2,3}$")


def run_netsh() -> str:
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    out = subprocess.run(
        ["netsh", "wlan", "show", "interfaces"],
        capture_output=True,
        timeout=6,
        creationflags=flags,
    )
    data = out.stdout or b""
    for enc in ("utf-8", "oem", "mbcs"):
        try:
            return data.decode(enc)
        except (UnicodeDecodeError, LookupError):
            continue
    return data.decode("latin-1", errors="replace")


def split_blocks(text: str):
    """One dict per Wi-Fi adapter. A repeated key starts the next adapter,
    which keeps this working when Windows prints the labels in another language."""
    blocks, cur = [], {}
    for line in text.splitlines():
        if ":" not in line:
            continue
        key, _, val = line.partition(":")
        key, val = key.strip(), val.strip()
        if not key or not val:
            continue
        if key.lower() in (k.lower() for k in cur):
            blocks.append(cur)
            cur = {}
        cur[key] = val
    if cur:
        blocks.append(cur)
    return blocks


def pick(block, *names):
    for name in names:
        for k, v in block.items():
            if k.lower() == name:
                return v
    return None


def to_float(v):
    try:
        return float(str(v).replace(",", "."))
    except (TypeError, ValueError):
        return None


def read_signal() -> dict:
    try:
        text = run_netsh()
    except Exception as exc:  # netsh missing, timeout, ...
        return {"ok": False, "error": f"Could not ask Windows for the Wi-Fi signal ({exc})."}

    for block in split_blocks(text):
        pct_raw = pick(block, "signal")
        if pct_raw is None:
            pct_raw = next((v for v in block.values() if PCT_RE.match(v)), None)
        match = PCT_RE.match(pct_raw) if pct_raw else None
        if not match:
            continue
        pct = int(match.group(1))

        rssi_raw = pick(block, "rssi")
        if rssi_raw is None:
            rssi_raw = next((v for v in block.values() if DBM_RE.match(v)), None)
        estimated = rssi_raw is None
        # Windows maps 0-100% roughly linearly onto -100..-50 dBm.
        rssi = int(rssi_raw) if rssi_raw is not None else round(pct / 2 - 100)

        bssid = next((v for k, v in block.items() if "bssid" in k.lower()), None)
        return {
            "ok": True,
            "rssi": rssi,
            "rssi_estimated": estimated,
            "pct": pct,
            "ssid": pick(block, "ssid"),
            "bssid": bssid,
            "band": pick(block, "band"),
            "channel": pick(block, "channel"),
            "radio": pick(block, "radio type"),
            "rx_mbps": to_float(pick(block, "receive rate (mbps)")),
            "tx_mbps": to_float(pick(block, "transmit rate (mbps)")),
            "time": time.time(),
        }

    low = text.lower()
    if "location" in low and ("permission" in low or "privacy" in low):
        return {
            "ok": False,
            "error": "Windows blocks Wi-Fi details until Location is allowed: Settings > "
            "Privacy & security > Location > turn on Location services and "
            "'Let desktop apps access your location'.",
        }
    if "there is no wireless interface" in low or not text.strip():
        return {"ok": False, "error": "No Wi-Fi adapter found on this computer."}
    return {"ok": False, "error": "Wi-Fi is not connected. Connect to your network and try again."}


class Handler(BaseHTTPRequestHandler):
    server_version = "SignalWalk"
    sys_version = ""

    def log_message(self, *args):  # keep the console quiet
        pass

    def send(self, code: int, body: bytes, ctype: str):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", CSP)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        # Only answer pages opened as 127.0.0.1 / localhost. This stops other websites from
        # reaching the helper through DNS tricks.
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
        if host not in ("127.0.0.1", "localhost"):
            self.send(403, b"Forbidden", "text/plain; charset=utf-8")
            return
        path = urlsplit(self.path).path
        if path == "/api/signal":
            data = read_signal()
            data["app"] = APP
            self.send(200, json.dumps(data).encode("utf-8"), "application/json")
            return
        if path in FILES:
            name, ctype = FILES[path]
            try:
                with open(os.path.join(HERE, name), "rb") as f:
                    body = f.read()
            except OSError:
                if path in OPTIONAL:
                    self.send(204, b"", "text/plain; charset=utf-8")
                else:
                    self.send(404, b"Not found", "text/plain; charset=utf-8")
                return
            self.send(200, body, ctype)
            return
        self.send(404, b"Not found", "text/plain; charset=utf-8")


class Server(ThreadingHTTPServer):
    # On Windows SO_REUSEADDR would let two copies share one port.
    allow_reuse_address = False
    daemon_threads = True


def already_running(port: int) -> bool:
    """True if SignalWalk itself is already answering on this port."""
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(f"http://{HOST}:{port}/api/signal", timeout=3) as r:
            return json.loads(r.read().decode("utf-8")).get("app") == APP
    except Exception:
        return False


def main():
    args = sys.argv[1:]
    open_browser = "--no-browser" not in args
    port = DEFAULT_PORT
    if "--port" in args:
        try:
            port = int(args[args.index("--port") + 1])
        except (IndexError, ValueError):
            print("Use it like this: python server.py --port 8780")
            sys.exit(2)
    url = f"http://{HOST}:{port}/"

    try:
        httpd = Server((HOST, port), Handler)
    except OSError:
        if already_running(port):
            print("SignalWalk is already running. Opening it in your browser.")
            if open_browser:
                webbrowser.open(url)
            return
        print(f"Port {port} is used by another program (maybe an older copy of this app is still open).")
        print("Close that program and start SignalWalk again, or pick another port:")
        print("    python server.py --port 8780")
        print("Note: maps are saved per port, so keep using the same one.")
        sys.exit(1)

    print("SignalWalk is running at", url)
    print("Keep this window open while you use it. Close it to stop.")
    if open_browser:
        webbrowser.open(url)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
