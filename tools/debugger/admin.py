"""The Dev Admin (35.18): python tools/debugger/admin.py [--no-window] [--browser] [--port N]

Starts the backend on 127.0.0.1 (server.py) and shows its pages in a window of the system's own web view
(pywebview - D.408), or in the browser when pywebview isn't there (--browser asks for it). Closing the window stops
the backend; a run still going is stopped first (the run, never a container). How to use it: tools/debugger/README.md

  --no-window   the backend only, for another front (a browser, VS Code, a developer's own page): the port is in
                <data folder>/admin.json and the token in admin.token there - Ctrl+C ends it
  --browser     the pages in the browser instead of a window
  --port N      a fixed port (default: one the system picks)
"""
import json
import sys
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.debugger import config  # noqa: E402
from tools.debugger.server import Admin, serve  # noqa: E402


def window_size(webview, folder: Path):
    """The window's size: the one it was left at (window.json in the data folder), else most of the screen -
    90% of it, at least 1400 x 900 where the screen has room (user, 2026-12-29)."""
    try:
        saved = json.loads((folder / 'window.json').read_text(encoding='utf-8'))
        if saved['width'] >= 900 and saved['height'] >= 600:
            return int(saved['width']), int(saved['height'])
    except (OSError, ValueError, KeyError, TypeError):
        pass
    try:
        screen = webview.screens[0]
        return (min(screen.width, max(1400, int(screen.width * 0.9))),
                min(screen.height - 40, max(900, int(screen.height * 0.9))))
    except Exception:
        return 1600, 1000


def remember_size(folder: Path, width, height):
    if width >= 900 and height >= 600:
        try:
            (folder / 'window.json').write_text(json.dumps({'width': width, 'height': height}), encoding='utf-8')
        except OSError:
            pass


def main(argv) -> int:
    settings = config.load()
    try:
        folder = config.data_folder(settings)
    except ValueError as e:
        print(f'[FAIL] {e}')
        return 1
    port = int(argv[argv.index('--port') + 1]) if '--port' in argv else 0
    admin = Admin(folder, settings)
    server = serve(admin, port)
    admin.watcher.start()
    # the token goes in the part after #, which the browser keeps to itself - the server never sees it in an address
    url = f'http://127.0.0.1:{admin.port}/#token={admin.token}'
    print(f'[OK] Dev Admin on http://127.0.0.1:{admin.port}/ - data folder {folder}', flush=True)
    try:
        if '--no-window' in argv:
            print('     the backend only: the token is in ' + str(folder / 'admin.token') + ' - Ctrl+C ends it', flush=True)
            while True:
                time.sleep(1)
        window = None
        if '--browser' not in argv:
            try:
                import webview
                window = webview
            except ImportError:
                print('[WARN] pywebview is not installed (pip install -r tools/debugger/requirements.txt) - '
                      'opening the browser instead', flush=True)
        if window is not None:
            try:
                width, height = window_size(window, folder)
                shown = window.create_window('Fusion Dev Admin', url, width=width, height=height, min_size=(900, 600))
                shown.events.resized += lambda *size: remember_size(folder, *size[-2:])   # (width, height) last, in any version
                window.start()                   # returns when the window is closed
            except Exception as e:               # [OS] linux: no GTK / Qt web view installed, or no display
                print(f'[WARN] the window could not open ({e}) - opening the browser instead', flush=True)
                window = None
        if window is None:
            webbrowser.open(url)
            print('     shown in the browser - Ctrl+C here ends the Dev Admin', flush=True)
            while True:
                time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        admin.runs.stop_all()
        admin.watcher.stop()
        server.shutdown()
        (folder / 'admin.json').write_text('{"port": null, "stopped": true}', encoding='utf-8')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
