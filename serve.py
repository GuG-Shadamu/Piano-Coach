"""Piano practice page: serves this folder to this computer, and passes the keys played on the piano on to an iPad.

This computer: http://127.0.0.1:8750/        iPad on the home network: http://<this computer>:8751/<key>/
The iPad side only gets the page, the song files and the key presses, and only with the key in the address.
"""
import heapq, json, os, queue, secrets, socket, subprocess, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
LOCAL = int(sys.argv[1]) if len(sys.argv) > 1 else 8750
LAN = LOCAL + 1
TYPES = {'.html': 'text/html; charset=utf-8', '.txt': 'text/plain; charset=utf-8', '.m4a': 'audio/mp4', '.mp3': 'audio/mpeg', '.wav': 'audio/wav', '.ogg': 'audio/ogg'}
KEYFILE = os.path.join(HERE, 'ipad-key.txt')


def key():
    try:
        k = open(KEYFILE).read().strip()
        if len(k) >= 6 and k.isalnum():
            return k
    except OSError:
        pass
    k = ''.join(secrets.choice('abcdefghjkmnpqrstuvwxyz23456789') for _ in range(14))
    with open(KEYFILE, 'w') as f:
        f.write(k)
    return k


KEY = key()
lock = threading.Lock()
wrong = threading.Lock()    # wrong addresses are answered one at a time, so the key cannot be guessed quickly
pads, hosts = set(), set()  # one queue per iPad, and one per page open on this computer
piano = False               # is the piano connected through a page on this computer?
link = None                 # name of the piano when piano-link.exe has it
sound = False               # can piano-link.exe play on the piano?


class Player:
    """Plays notes on the piano at the right moment. A page sends them a little ahead, timed by its own clock."""

    def __init__(self):
        self.ready = threading.Condition()
        self.pipe = None    # input of piano-link.exe
        self.sid = None     # the demonstration being played; a newer one replaces it
        self.base = None    # our clock minus the page's clock
        self.todo, self.sounding, self.count = [], set(), 0
        threading.Thread(target=self.run, daemon=True).start()

    def write(self, s, n, v):
        if self.pipe:
            try:
                self.pipe.write(b'%d %d %d\n' % (s, n, v))
                self.pipe.flush()
            except (OSError, ValueError):
                self.pipe = None

    def hush(self):
        self.todo.clear()
        for n in self.sounding:
            self.write(128, n, 0)
        self.sounding.clear()
        self.write(176, 64, 0)

    def take(self, sid, now, events, stop):
        here = time.perf_counter() * 1000
        with self.ready:
            if stop:
                if sid == self.sid:
                    self.hush()
                    self.sid = None
                return
            if sid != self.sid:
                self.hush()
                self.sid, self.base = sid, None
            d = here - now
            self.base = d if self.base is None else min(self.base, d)  # the quickest message shows the true difference
            for t, s, n, v in events:
                self.count += 1
                heapq.heappush(self.todo, (t, self.count, s, n, v))
            self.ready.notify()

    def run(self):
        try:
            import ctypes
            clock = ctypes.windll.winmm
        except (ImportError, AttributeError, OSError):
            clock = None
        with self.ready:
            while True:
                while not self.todo:
                    self.ready.wait()
                if clock:
                    clock.timeBeginPeriod(1)  # exact waiting, only while something plays
                while self.todo:
                    wait = self.todo[0][0] + self.base - time.perf_counter() * 1000
                    if wait > .5:
                        self.ready.wait(wait / 1000)
                        continue
                    _, _, s, n, v = heapq.heappop(self.todo)
                    if s == 144:
                        self.sounding.add(n)
                    elif s == 128:
                        self.sounding.discard(n)
                    self.write(s, n, v)
                if clock:
                    clock.timeEndPeriod(1)


player = Player()


def play(raw):
    """A page asks for notes: {sid, now, ev: [[time in ms, 144|128|176, note, strength], ...]} or {sid, stop: true}."""
    try:
        d = json.loads(raw)
        ev = [(float(t), int(s), int(n), int(v)) for t, s, n, v in d.get('ev', [])]
        sid, now = str(d['sid'])[:40], float(d.get('now', 0))
    except (ValueError, TypeError, AttributeError, KeyError):
        return False
    if any(s not in (144, 128, 176) or not 0 <= n < 128 or not 0 <= v < 128 or (s == 176 and n != 64) or not now - 1000 < t < now + 60000 for t, s, n, v in ev):
        return False
    player.take(sid, now, ev, bool(d.get('stop')))
    return True


def tell(msg, to=None):
    with lock:
        for q in pads if to is None else to:
            q.put(msg)


def listen_to_piano(cmd):
    """Run piano-link.exe and pass on what it hears; start it again if it stops."""
    global link, sound
    while True:
        try:
            p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
            player.pipe = p.stdin
            for line in p.stdout:
                w = line.decode('utf-8', 'replace').split()
                if len(w) == 4 and w[0] == 'k':
                    msg = {'keys': [[int(x) & 255 for x in w[1:]]]}
                    tell(msg)
                    tell(msg, hosts)
                elif len(w) == 2 and w[0] == 'out':
                    sound = w[1] == '1'
                    tell({'out': sound})
                    tell({'out': sound}, hosts)
                elif w and w[0] in ('on', 'off'):
                    link = ' '.join(w[1:]) or 'piano' if w[0] == 'on' else None
                    tell({'piano': bool(link) or piano})
                    tell({'link': link}, hosts)
            p.wait()
        except (OSError, ValueError):
            pass
        player.pipe = None
        if sound:
            sound = False
            tell({'out': False})
            tell({'out': False}, hosts)
        if link:
            link = None
            tell({'piano': piano})
            tell({'link': None}, hosts)
        time.sleep(3)


def stay_awake():
    """Keep Windows from going to sleep while an iPad is following; the screen may still turn off."""
    try:
        import ctypes
        while True:
            ctypes.windll.kernel32.SetThreadExecutionState(0x80000001 if pads else 0x80000000)
            time.sleep(5)
    except (ImportError, AttributeError, OSError):
        pass


def address():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('192.0.2.1', 9))  # sends nothing; only asks which network card would be used
        return s.getsockname()[0]
    except OSError:
        return None
    finally:
        s.close()


class Base(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def reply(self, code, body=b'', kind='text/plain; charset=utf-8'):
        self.send_response(code)
        self.send_header('Content-Type', kind)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)

    def file(self, name):
        name = name or 'index.html'
        ext = os.path.splitext(name)[1].lower()
        ok = name == 'index.html' or (ext in TYPES and ext != '.html' and name.lower() != 'ipad-key.txt' and '/' not in name and '\\' not in name and ':' not in name and not name.startswith('.'))
        path = os.path.join(HERE, name)
        if not ok or not os.path.isfile(path):
            return self.reply(404)
        with open(path, 'rb') as f:
            self.reply(200, f.read(), TYPES[ext])

    def stream(self, q):
        """Keep the connection open and send every message in q as it comes."""
        self.connection.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.send_response(200)
        self.send_header('Content-Type', 'text/event-stream')
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        while True:
            try:
                out = 'data: ' + json.dumps(q.get(timeout=2)) + '\n\n'
            except queue.Empty:
                out = ': still here\n\n'
            self.wfile.write(out.encode())
            self.wfile.flush()


class Local(Base):
    def mine(self):  # refuse other web sites that try to reach this server through the browser
        names = {f'127.0.0.1:{LOCAL}', f'localhost:{LOCAL}'}
        o = self.headers.get('Origin')
        return self.headers.get('Host') in names and (not o or o in {'http://' + n for n in names})

    def do_GET(self):
        global piano
        if not self.mine():
            return self.reply(403)
        p = self.path.split('?')[0].lstrip('/')
        if p == 'relay/info':
            ip = address()
            return self.reply(200, json.dumps({'role': 'host', 'url': f'http://{ip}:{LAN}/{KEY}/' if ip else None, 'pads': len(pads)}).encode(), 'application/json')
        if p == 'relay/host':
            q = queue.Queue()
            with lock:
                q.put({'link': link, 'out': sound})
                hosts.add(q)
            try:
                self.stream(q)
            except OSError:
                pass
            finally:
                with lock:
                    hosts.discard(q)
                    gone = not hosts and piano
                    if gone:
                        piano = False
                if gone:
                    tell({'piano': bool(link)})
            return
        self.file(p)

    def do_POST(self):
        global piano
        n = int(self.headers.get('Content-Length') or 0)
        if not self.mine() or self.path not in ('/relay/send', '/relay/play') or not 0 < n < 20000:
            return self.reply(403)
        if self.path == '/relay/play':
            return self.reply(204 if play(self.rfile.read(n)) else 400)
        try:
            d = json.loads(self.rfile.read(n))
            keys = [[int(x) & 255 for x in k[:3]] for k in d.get('keys', [])]
        except (ValueError, TypeError, AttributeError):
            return self.reply(400)
        if isinstance(d.get('piano'), bool):
            piano = d['piano']
            tell({'piano': piano or bool(link)})
        if keys and not link:
            tell({'keys': keys})
        self.reply(204)


class Lan(Base):
    def do_POST(self):
        n = int(self.headers.get('Content-Length') or 0)
        if not secrets.compare_digest(self.path.encode(), f'/{KEY}/relay/play'.encode()) or not 0 < n < 20000:
            with wrong:
                time.sleep(.5)
            return self.reply(404)
        self.reply(204 if play(self.rfile.read(n)) else 400)

    def do_GET(self):
        p = self.path.split('?')[0].lstrip('/')
        k, _, rest = p.partition('/')
        if not secrets.compare_digest(k.encode(), KEY.encode()):
            with wrong:
                time.sleep(.5)
            return self.reply(404)
        if '/' not in p:
            self.send_response(301)
            self.send_header('Location', f'/{KEY}/')
            self.send_header('Content-Length', '0')
            return self.end_headers()
        if rest == 'relay/info':
            return self.reply(200, b'{"role":"pad"}', 'application/json')
        if rest == 'relay/listen':
            q = queue.Queue()
            with lock:
                q.put({'piano': piano or bool(link), 'out': sound})
                pads.add(q)
            try:
                self.stream(q)
            except OSError:
                pass
            finally:
                with lock:
                    pads.discard(q)
            return
        self.file(rest)


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = False

    def handle_error(self, request, client_address):
        if not isinstance(sys.exc_info()[1], OSError):
            super().handle_error(request, client_address)


if __name__ == '__main__':
    here = Server(('127.0.0.1', LOCAL), Local)
    threading.Thread(target=stay_awake, daemon=True).start()
    try:
        home = Server(('0.0.0.0', LAN), Lan)
        threading.Thread(target=home.serve_forever, daemon=True).start()
        print(f'iPad: http://{address()}:{LAN}/{KEY}/')
    except OSError as e:
        print('The iPad address could not be opened:', e)
    print(f'This computer: http://127.0.0.1:{LOCAL}/', flush=True)
    exe = os.path.join(HERE, 'piano-link.exe')
    cmd = [sys.executable, sys.argv[2]] if len(sys.argv) > 2 else [exe] if os.name == 'nt' and os.path.exists(exe) else None  # a second argument is a stand-in piano for tests
    if cmd:
        threading.Thread(target=listen_to_piano, args=(cmd,), daemon=True).start()
    here.serve_forever()
