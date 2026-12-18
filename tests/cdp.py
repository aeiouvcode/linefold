"""Minimal Chrome DevTools Protocol client (stdlib only)."""
import base64, json, os, socket, struct, subprocess, time, urllib.request, urllib.parse, hashlib, shutil, tempfile

class WS:
    def __init__(self, url, timeout=30):
        rest = url[5:]
        hostport, path = rest.split("/", 1)
        host, port = hostport.split(":")
        self.s = socket.create_connection((host, int(port)), timeout=timeout)
        key = base64.b64encode(os.urandom(16)).decode()
        req = (f"GET /{path} HTTP/1.1\r\nHost: {hostport}\r\nUpgrade: websocket\r\n"
               f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n")
        self.s.sendall(req.encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            buf += self.s.recv(4096)
        self.buf = buf.split(b"\r\n\r\n", 1)[1]

    def _recv(self, n):
        while len(self.buf) < n:
            d = self.s.recv(65536)
            if not d:
                raise IOError("closed")
            self.buf += d
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def send(self, obj):
        data = json.dumps(obj).encode()
        hdr = bytearray([0x81])
        n = len(data)
        if n < 126:
            hdr.append(0x80 | n)
        elif n < 65536:
            hdr.append(0x80 | 126); hdr += struct.pack(">H", n)
        else:
            hdr.append(0x80 | 127); hdr += struct.pack(">Q", n)
        mask = os.urandom(4)
        hdr += mask
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(data))
        self.s.sendall(bytes(hdr) + masked)

    def recv(self):
        b0, b1 = self._recv(2)
        n = b1 & 0x7F
        if n == 126:
            n = struct.unpack(">H", self._recv(2))[0]
        elif n == 127:
            n = struct.unpack(">Q", self._recv(8))[0]
        payload = self._recv(n)
        if b0 & 0x0F == 0x8:
            raise IOError("ws close")
        return json.loads(payload.decode())


class Chrome:
    def __init__(self, width=390, height=844, dpr=2, mobile=True, port=9333, extra_args=None, webgl=True):
        self.prof = tempfile.mkdtemp(prefix="chprof")
        args = ["google-chrome", "--headless=new", "--no-sandbox", "--no-first-run",
                "--disable-dev-shm-usage", "--hide-scrollbars", "--mute-audio",
                f"--remote-debugging-port={port}", f"--user-data-dir={self.prof}",
                f"--window-size={width},{height}"]
        if webgl:
            args += ["--enable-unsafe-swiftshader", "--use-gl=angle", "--use-angle=swiftshader",
                     "--enable-webgl", "--ignore-gpu-blocklist"]
        else:
            args += ["--disable-gpu"]
        if extra_args:
            args += extra_args
        self.proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.port = port
        for _ in range(100):
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{port}/json/version", timeout=0.5).read()
                break
            except Exception:
                time.sleep(0.1)
        else:
            raise RuntimeError("chrome did not start")
        self.ws = None
        self.msg_id = 0
        self.events = []
        self.new_tab()
        self.set_metrics(width, height, dpr, mobile)

    def new_tab(self, url="about:blank"):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/json/new?{urllib.parse.quote(url, safe=':/?&=')}",
            data=b"", method="PUT")
        r = json.loads(urllib.request.urlopen(req, timeout=10).read())
        self.ws = WS(r["webSocketDebuggerUrl"])
        self.cmd("Page.enable")
        self.cmd("Runtime.enable")
        self.cmd("Log.enable")
        self.cmd("Network.enable")

    def set_metrics(self, width, height, dpr=2, mobile=True):
        self.cmd("Emulation.setDeviceMetricsOverride", {
            "width": width, "height": height, "deviceScaleFactor": dpr, "mobile": mobile,
            "screenWidth": width, "screenHeight": height})
        self.cmd("Emulation.setTouchEmulationEnabled", {"enabled": mobile, "maxTouchPoints": 5})

    def cmd(self, method, params=None, timeout=60):
        self.msg_id += 1
        mid = self.msg_id
        self.ws.send({"id": mid, "method": method, "params": params or {}})
        t0 = time.time()
        while time.time() - t0 < timeout:
            msg = self.ws.recv()
            if msg.get("id") == mid:
                if "error" in msg:
                    raise RuntimeError(f"{method}: {msg['error']}")
                return msg.get("result", {})
            else:
                self.events.append(msg)
        raise TimeoutError(method)

    def goto(self, url, wait=2.0):
        self.cmd("Page.navigate", {"url": url})
        time.sleep(wait)

    def eval(self, expr, timeout=60):
        r = self.cmd("Runtime.evaluate", {"expression": expr, "returnByValue": True,
                                          "awaitPromise": True, "userGesture": True}, timeout=timeout)
        if "exceptionDetails" in r:
            raise RuntimeError(json.dumps(r["exceptionDetails"])[:800])
        return r.get("result", {}).get("value")

    def shot(self, path, full=False):
        r = self.cmd("Page.captureScreenshot", {"format": "png", "captureBeyondViewport": full})
        d = base64.b64decode(r["data"])
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "wb").write(d)
        return len(d)

    def touch(self, x, y, kind="tap", hold=0.05):
        pt = [{"x": x, "y": y, "id": 1, "radiusX": 2, "radiusY": 2, "force": 1}]
        if kind == "tap":
            self.cmd("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": pt})
            time.sleep(hold)
            self.cmd("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
        elif kind == "down":
            self.cmd("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": pt})
        elif kind == "up":
            self.cmd("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})

    def drag(self, x0, y0, x1, y1, steps=12, dt=0.016):
        self.cmd("Input.dispatchTouchEvent", {"type": "touchStart",
                 "touchPoints": [{"x": x0, "y": y0, "id": 1, "force": 1}]})
        for i in range(1, steps + 1):
            x = x0 + (x1 - x0) * i / steps
            y = y0 + (y1 - y0) * i / steps
            self.cmd("Input.dispatchTouchEvent", {"type": "touchMove",
                     "touchPoints": [{"x": x, "y": y, "id": 1, "force": 1}]})
            time.sleep(dt)
        self.cmd("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})

    def mouse(self, x, y, kind="click"):
        if kind == "click":
            self.cmd("Input.dispatchMouseEvent", {"type": "mousePressed", "x": x, "y": y, "button": "left", "clickCount": 1})
            time.sleep(0.05)
            self.cmd("Input.dispatchMouseEvent", {"type": "mouseReleased", "x": x, "y": y, "button": "left", "clickCount": 1})

    def console(self):
        out = []
        for e in self.events:
            if e.get("method") == "Runtime.consoleAPICalled":
                out.append(" ".join(str(a.get("value", a.get("description", ""))) for a in e["params"]["args"]))
            if e.get("method") == "Log.entryAdded":
                out.append(e["params"]["entry"].get("text", ""))
            if e.get("method") == "Runtime.exceptionThrown":
                out.append("EXC " + json.dumps(e["params"]["exceptionDetails"])[:400])
        return out

    def close(self):
        try:
            self.cmd("Browser.close", timeout=5)
        except Exception:
            pass
        try:
            self.proc.kill()
        except Exception:
            pass
        shutil.rmtree(self.prof, ignore_errors=True)


def png_pixels(path):
    """Decode a PNG to (w,h,list of (r,g,b) rows). Handles 8-bit RGB/RGBA, no interlace."""
    import zlib
    d = open(path, "rb").read()
    pos = 8
    idat = b""
    w = h = ct = bd = None
    while pos < len(d):
        ln = struct.unpack(">I", d[pos:pos+4])[0]
        typ = d[pos+4:pos+8]
        data = d[pos+8:pos+8+ln]
        if typ == b"IHDR":
            w, h, bd, ct = struct.unpack(">IIBB", data[:10])
            if bd != 8 or ct not in (2, 6):
                raise ValueError(f"unsupported png bd={bd} ct={ct}")
        elif typ == b"IDAT":
            idat += data
        pos += 12 + ln
    raw = zlib.decompress(idat)
    bpp = 4 if ct == 6 else 3
    stride = w * bpp
    rows = []
    prev = bytearray(stride)
    i = 0
    for y in range(h):
        f = raw[i]; i += 1
        line = bytearray(raw[i:i+stride]); i += stride
        if f == 1:
            for x in range(bpp, stride):
                line[x] = (line[x] + line[x-bpp]) & 255
        elif f == 2:
            for x in range(stride):
                line[x] = (line[x] + prev[x]) & 255
        elif f == 3:
            for x in range(stride):
                a = line[x-bpp] if x >= bpp else 0
                line[x] = (line[x] + ((a + prev[x]) >> 1)) & 255
        elif f == 4:
            for x in range(stride):
                a = line[x-bpp] if x >= bpp else 0
                b = prev[x]
                c = prev[x-bpp] if x >= bpp else 0
                p = a + b - c
                pa, pb, pc = abs(p-a), abs(p-b), abs(p-c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[x] = (line[x] + pr) & 255
        rows.append(bytes(line))
        prev = line
    return w, h, bpp, rows


def region_stats(path, x0, y0, x1, y1, lum=True):
    """mean, sd, mean|grad| (per 2px step horizontally and vertically) over a pixel region."""
    w, h, bpp, rows = png_pixels(path)
    x1 = min(x1, w); y1 = min(y1, h)
    vals = []
    grid = {}
    for y in range(y0, y1):
        row = rows[y]
        for x in range(x0, x1):
            r, g, b = row[x*bpp], row[x*bpp+1], row[x*bpp+2]
            v = 0.2126*r + 0.7152*g + 0.0722*b
            grid[(x, y)] = v
            vals.append(v)
    n = len(vals)
    mean = sum(vals)/n
    sd = (sum((v-mean)**2 for v in vals)/n) ** 0.5
    tot = 0.0
    cnt = 0
    for y in range(y0, y1, 2):
        for x in range(x0, x1, 2):
            if (x+2, y) in grid:
                tot += abs(grid[(x+2, y)] - grid[(x, y)]); cnt += 1
            if (x, y+2) in grid:
                tot += abs(grid[(x, y+2)] - grid[(x, y)]); cnt += 1
    return mean, sd, tot/max(cnt, 1)


def diff_ratio(a, b, x0=None, y0=None, x1=None, y1=None, thr=8):
    w, h, bpp, ra = png_pixels(a)
    w2, h2, bpp2, rb = png_pixels(b)
    x0 = 0 if x0 is None else x0
    y0 = 0 if y0 is None else y0
    x1 = min(w, w2) if x1 is None else x1
    y1 = min(h, h2) if y1 is None else y1
    changed = 0
    total = 0
    for y in range(y0, y1):
        for x in range(x0, x1):
            i, j = x*bpp, x*bpp2
            d = abs(ra[y][i]-rb[y][j]) + abs(ra[y][i+1]-rb[y][j+1]) + abs(ra[y][i+2]-rb[y][j+2])
            total += 1
            if d > thr:
                changed += 1
    return changed, total
