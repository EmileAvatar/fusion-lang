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
import os
import sys
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.debugger import config  # noqa: E402
from tools.debugger.server import Admin, serve  # noqa: E402


# [OS] Room the taskbar or menu bar takes - windows: the taskbar (about 48 px at the bottom); macos: the menu bar and
# the Dock; linux / other: a panel - pywebview gives the whole screen, not the free part, so kept free on every system
SCREEN_EDGE = 60


def window_place(webview, folder: Path):
    """The window's size and place (width, height, x, y) - never past the screen's edge (user, 2026-12-30): the size
    it was left at (window.json in the data folder) or 90% of the screen, cut to what the screen holds; then in the
    centre, or in the top-left corner when it takes almost the whole screen."""
    width, height = 1600, 1000
    try:
        saved = json.loads((folder / 'window.json').read_text(encoding='utf-8'))
        if saved['width'] >= 900 and saved['height'] >= 600:
            width, height = int(saved['width']), int(saved['height'])
        saved = True
    except (OSError, ValueError, KeyError, TypeError):
        saved = False
    try:
        screen = webview.screens[0]
        room_w, room_h = int(screen.width), int(screen.height) - SCREEN_EDGE
        origin_x, origin_y = int(getattr(screen, 'x', 0) or 0), int(getattr(screen, 'y', 0) or 0)
    except Exception:
        return width, height, None, None             # no screen known - the system places it
    if not saved:
        width, height = int(room_w * 0.9), int(room_h * 0.9)
    width, height = min(width, room_w), min(height, room_h)
    if width >= room_w * 0.95 or height >= room_h * 0.95:
        return width, height, origin_x, origin_y     # almost the whole screen - in the corner
    return width, height, origin_x + (room_w - width) // 2, origin_y + (room_h - height) // 2


def remember_size(folder: Path, width, height):
    if width >= 900 and height >= 600:
        try:
            (folder / 'window.json').write_text(json.dumps({'width': width, 'height': height}), encoding='utf-8')
        except OSError:
            pass


ALREADY_RUNNING = 3          # the exit code when a Dev Admin is open already - the VS Code button reads it


def running_copy(folder: Path):
    """The pid of a Dev Admin running already (admin.json in the data folder names it), or None - a pid the system
    gave to another program since is not it: the process must be a Python running admin.py."""
    try:
        pid = json.loads((folder / 'admin.json').read_text(encoding='utf-8')).get('pid')
        if not isinstance(pid, int) or pid == os.getpid():
            return None
        import psutil
        command = ' '.join(psutil.Process(pid).cmdline()).replace('\\', '/')
        return pid if 'debugger/admin.py' in command else None
    except Exception:                    # no file, no psutil, no such process, no access - none running
        return None


def main(argv) -> int:
    settings = config.load()
    try:
        folder = config.data_folder(settings)
    except ValueError as e:
        print(f'[FAIL] {e}')
        return 1
    other = running_copy(folder)
    if other is not None:                # one copy only (user, 2026-12-30)
        print(f'[OK] the Dev Admin is open already (process {other}) - not starting a second copy', flush=True)
        return ALREADY_RUNNING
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
                width, height, x, y = window_place(window, folder)
                shown = window.create_window('Fusion Dev Admin', url, width=width, height=height, x=x, y=y,
                                             min_size=(900, 600))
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
