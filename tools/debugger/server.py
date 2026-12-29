"""The Dev Admin's backend (35.18b - files/spec/171-DevAdmin.md sections 5 and 9, D.409).

HTTP on 127.0.0.1 only, with a token made at each start. Any front - the Dev Admin's window, a browser, a VS Code
panel, a developer's own page - asks it for data and for commands from the fixed table (runs.py).

Security (Rule 0, spec section 9):
- bound to 127.0.0.1, never another address; the Host header must be 127.0.0.1:<port> or localhost:<port>, so a
  web page elsewhere can't reach it by renaming itself (DNS rebinding)
- every /api ask carries the token (header X-Admin-Token), compared in constant time; a POST must be JSON, so a
  plain form on another site can't send one
- the token is written only to <data folder>/admin.token, readable by this user only - never to a log, the repo or
  the page's address the server sees (the page gets it in the part after #, which a browser never sends)
- the pages and their CSS / JS hold no data: they are served without the token and ask /api for everything
"""
import hmac
import json
import os
import re
import secrets
import stat
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from tools.debugger import footprint, runs as runs_module, sources

PAGE = Path(__file__).resolve().parent / 'page'
TYPES = {'.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8',
         '.js': 'text/javascript; charset=utf-8', '.svg': 'image/svg+xml'}
MAX_BODY = 64 * 1024


def write_token(folder: Path, token: str) -> Path:
    """<data folder>/admin.token, readable by this user only.
    [OS] linux / macos / other Unix: mode 600; windows: the file sits in the user's own folder, whose access list
    is that user's (no chmod there)"""
    path = folder / 'admin.token'
    path.write_text(token, encoding='ascii')
    if os.name != 'nt':
        os.chmod(path, stat.S_IRUSR | stat.S_IWUSR)
    return path


class Admin:
    """The backend's state: the runs, the footprint watcher, the settings."""

    def __init__(self, data_folder: Path, settings: dict, table=None):
        self.data = Path(data_folder)
        self.settings = settings
        self.token = secrets.token_urlsafe(32)
        self.watcher = footprint.Watcher()
        trail = {footprint.TRAIL_ENV: str(self.data / 'memory')} if settings.get('trail', True) else {}
        self.runs = runs_module.Runs(self.data, settings.get('keep_runs', 200), table=table,
                                     peak_of=self.watcher.run_peak, env=trail)
        self.watcher.roots = self.runs.roots
        self.port = None

    # ---- the asks: (method, pattern) -> function(match, query, body)
    def routes(self):
        return [
            ('GET', r'/api/status', lambda m, q, b: {
                'stage': sources.check_stage(), 'linux': sources.linux_current(), 'refresh': self.settings.get('refresh', 2),
                'repo': sources.ROOT.name, 'data_folder': str(self.data), 'psutil': footprint.psutil is not None}),
            ('GET', r'/api/commands', lambda m, q, b: runs_module.commands(self.runs.table)),
            ('POST', r'/api/commands/([\w-]+)', lambda m, q, b: self.runs.start(m[1], b.get('options')).summary()),
            ('GET', r'/api/runs', lambda m, q, b: self.runs.list()),
            ('GET', r'/api/runs/([\w-]+)/log', self.run_log),
            ('GET', r'/api/runs/([\w-]+)/processes', lambda m, q, b: self.watcher.snapshot()['processes'].get(m[1], [])),
            ('POST', r'/api/runs/([\w-]+)/stop', lambda m, q, b: {'message': self.runs.stop(m[1])}),
            ('GET', r'/api/records', lambda m, q, b: self.runs.records()),
            ('GET', r'/api/records/([\w-]+)', lambda m, q, b: self.runs.record(m[1])),
            ('GET', r'/api/compare', lambda m, q, b: self.runs.compare(q.get('a', [''])[0], q.get('b', [''])[0])),
            ('GET', r'/api/machine', lambda m, q, b: dict(footprint.machine(self.data), tools=sources.tools())),
            ('GET', r'/api/footprint', lambda m, q, b: self.watcher.snapshot()),
            ('GET', r'/api/trail', self.trail),
            ('GET', r'/api/logs', lambda m, q, b: sources.logs()),
            ('GET', r'/api/logs/([\w-]+)', lambda m, q, b: sources.log_lines(m[1], int(q.get('lines', ['400'])[0]))),
            ('GET', r'/api/failures', lambda m, q, b: {'failures': sources.failures(),
                                                       'tests': sources.failed_tests(sources.log_lines('check', 4000))}),
            ('GET', r'/api/docker', lambda m, q, b: sources.docker()),
            ('GET', r'/api/docker/([\w-]+)/busiest', lambda m, q, b: sources.docker_busiest(m[1])),
            ('GET', r'/api/wsl', lambda m, q, b: sources.wsl()),
            ('GET', r'/api/examples', lambda m, q, b: sources.examples()),
        ]

    def run_log(self, m, q, b):
        lines, following, first = self.runs.get(m[1]).lines_from(int(q.get('from', ['0'])[0]))
        return {'lines': lines, 'next': following, 'first': first}

    def trail(self, m, q, b):
        items = footprint.read_trail(self.data / 'memory', q.get('program', [None])[0])
        return {'summary': footprint.trail_summary(items), 'items': items[-2000:]}


def handler_for(admin: Admin):
    routes = [(method, re.compile(pattern + r'\Z'), fn) for method, pattern, fn in admin.routes()]

    class Handler(BaseHTTPRequestHandler):
        server_version = 'FusionDevAdmin'
        sys_version = ''

        def log_message(self, *args):       # nothing logged - an address could hold a test name, never a token
            pass

        def send(self, code, body, kind='application/json; charset=utf-8'):
            data = body if isinstance(body, bytes) else json.dumps(body).encode('utf-8')
            self.send_response(code)
            self.send_header('Content-Type', kind)
            self.send_header('Content-Length', str(len(data)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Referrer-Policy', 'no-referrer')
            if kind.startswith('text/html'):
                self.send_header('Content-Security-Policy', "default-src 'self'; style-src 'self'; "
                                 "script-src 'self'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(data)

        def host_ok(self):
            return self.headers.get('Host', '') in (f'127.0.0.1:{admin.port}', f'localhost:{admin.port}')

        def token_ok(self):
            given = self.headers.get('X-Admin-Token', '')
            return hmac.compare_digest(given.encode(), admin.token.encode())

        def handle_any(self, method):
            if not self.host_ok():
                return self.send(403, {'error': 'wrong host'})
            url = urlparse(self.path)
            if method == 'GET' and not url.path.startswith('/api/'):
                return self.page(url.path)
            if not self.token_ok():
                return self.send(401, {'error': 'no token, or the wrong one'})
            body = {}
            if method == 'POST':
                if self.headers.get('Content-Type', '').split(';')[0].strip() != 'application/json':
                    return self.send(415, {'error': 'a POST is JSON'})
                size = int(self.headers.get('Content-Length') or 0)
                if size > MAX_BODY:
                    return self.send(413, {'error': 'too large'})
                try:
                    body = json.loads(self.rfile.read(size) or b'{}')
                except ValueError:
                    return self.send(400, {'error': 'not JSON'})
                if not isinstance(body, dict):
                    return self.send(400, {'error': 'a JSON object'})
            for verb, pattern, fn in routes:
                match = pattern.match(url.path)
                if verb == method and match:
                    try:
                        return self.send(200, fn(match, parse_qs(url.query), body))
                    except KeyError:
                        return self.send(404, {'error': 'no such run or record'})
                    except (ValueError, RuntimeError) as e:
                        return self.send(400, {'error': str(e)})
            return self.send(404, {'error': 'no such ask'})

        def page(self, path):
            name = 'index.html' if path in ('/', '') else path.lstrip('/')
            if not re.fullmatch(r'[\w-]+\.(html|css|js|svg)', name):
                return self.send(404, {'error': 'no such page'})
            file = PAGE / name
            if not file.is_file():
                return self.send(404, {'error': 'no such page'})
            return self.send(200, file.read_bytes(), TYPES[file.suffix])

        def do_GET(self):
            self.handle_any('GET')

        def do_POST(self):
            self.handle_any('POST')

    return Handler


def serve(admin: Admin, port: int = 0) -> ThreadingHTTPServer:
    """Starts the backend on 127.0.0.1 (port 0: one the system picks) in a thread; returns the server."""
    server = ThreadingHTTPServer(('127.0.0.1', port), handler_for(admin))
    server.daemon_threads = True
    admin.port = server.server_address[1]
    write_token(admin.data, admin.token)
    (admin.data / 'admin.json').write_text(json.dumps({'port': admin.port, 'pid': os.getpid()}), encoding='utf-8')
    threading.Thread(target=server.serve_forever, daemon=True, name='admin-http').start()
    return server
