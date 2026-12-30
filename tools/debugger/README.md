# The Dev Admin - how to use it

The Dev Admin watches Fusion being built and tested, and the programs it builds. It shows what is running, the logs,
the failed tests, and the CPU and memory in use. Every command is a button, so you don't have to type Python commands
or open log files yourself. It is for debugging and development only, and it is off unless you start it.

- Design: [files/spec/171-DevAdmin.md](../../files/spec/171-DevAdmin.md) (D.407-D.412)
- This first version is for Fusion's own development (35.18). Task 75 in [files/FEATURES.md](../../files/FEATURES.md)
  makes it part of Fusion's tooling.

**Contents**
- [Starting it](#starting-it)
- [Page 1 - Runs & logs](#page-1---runs--logs)
- [Page 2 - PC specs & memory](#page-2---pc-specs--memory)
- [What Stop does](#what-stop-does)
- [Settings on this PC](#settings-on-this-pc)
- [Where its data goes](#where-its-data-goes)
- [Security](#security)
- [Setting up a new PC](#setting-up-a-new-pc)
- [Other fronts - a browser, your own page](#other-fronts---a-browser-your-own-page)
- [The files](#the-files)

## Starting it

```text
python tools/debugger/admin.py              # its own window
python tools/debugger/admin.py --browser    # the same pages in your browser
python tools/debugger/admin.py --no-window  # the backend only, for another front (below)
```

- The first start writes its settings file, `tools/local/debugger.toml`, with the defaults
- Close the window to end it. A run still going is stopped first: the run is stopped, never a container
- With `--browser` or `--no-window`, press Ctrl+C in its console to end it

## Changing the layout

Each of these choices is remembered for the next start:

- **Fits the window:** the page fills the window; each part scrolls inside itself
- **Window size:** the first start uses most of the screen; after that it opens at the size you left it - never past
  the screen's edge: in the centre, or in the top-left corner when it takes almost the whole screen
- **Zoom:** the - / 100% / + buttons in the top bar, Ctrl + mouse wheel, or Ctrl + plus / minus / 0
- **Fold a section:** the - button beside its heading folds it and + unfolds it (Running, Logs, Kept runs, every card on
  page 2)
- **Hide buttons:** hides the buttons on the left, so the logs get the width
- **Resize:** drag the bottom-right corner of the log area, or of a table of rows, to make it taller or shorter
- **Full screen log:** gives the log the whole window; Esc or "Back" returns. **Hide failed tests** gives the log its
  full width
- **Reading the log:** scrolling up turns Follow off, so the log stays where you are reading; scrolling back to the end
  (or **End**) turns it on again; **Top** goes to the first line

## Page 1 - Runs & logs

| Part | What it does |
|---|---|
| Top bar | When the page was last updated, how often it updates (seconds), Pause, Refresh now, the repo and the data folder |
| **This PC** | Run all checks, Quick (tests), Docs checks, Selfhost, Failures report, and Run the example (pick it in the list) |
| **Linux - Docker** | All checks, Quick and Rebuild image, through `tools/linux/linux_check.py`. Greyed out while Docker isn't running |
| **Linux - WSL** | All checks, Quick, and Set up WSL (once). Windows only, and greyed out until WSL has a distro of its own |
| **Systems** | Docker, WSL, GCC, Python, psutil - green when ready |
| **Running** | Each run started from here: where it runs, when it started, how long it has taken, check.py's stage, its state. **Stop** and **Log** on each. A Linux container in use shows its busiest processes, so a stuck run shows where it is |
| **Log tabs** | The last 6 runs, then logs/last/ (check, compile, linux, example), then the failures kept in logs/failures/. **Follow** keeps the newest lines in view; untick it to scroll back. **Search** marks every match; **Find** jumps to the first |
| **Failed tests** | The failed tests in the log shown. Click one to see its reason; tick some and **Re-run picked** on this PC or in Docker |
| **Kept runs** | Every finished run's record: time, the largest process's peak memory, how many tests failed. **Open** shows its log. Tick two and press **Compare**: the time, the peak, and which tests now fail or now pass |

## Page 2 - PC specs & memory

| Part | What it shows |
|---|---|
| Tiles | The PC's CPU and memory now, the runs' own CPU and memory (every process of each run), and the Dev Admin's own |
| CPU and memory | The last 5 minutes as lines: the whole PC, the runs, and the Dev Admin. Hover over a line to read its values |
| This PC | The system, CPU, memory, the data folder's free space, Docker, and the GCC and Python versions |
| The runs' processes | Each process of each run: CPU, memory now, and its peak |
| **Memory trail** | Each program's peak memory, run by run: the Python compiler, the self-hosted compiler and each example. Pick a program to see its line. The table shows the last peak, the one before and the change; a growth of more than 10% is marked. **Table view** lists every point; **Export CSV** saves them all |

The trail is written by the checks the Dev Admin starts:

- **Run all checks:** each example program's peak
- **Selfhost:** the compilers' peaks and the examples built by each compiler
- A check run by hand writes nothing (FUSION_MEMORY_TRAIL isn't set), so check.py never needs the Dev Admin

## What Stop does

- **A run on this PC:** an interrupt to the run, then after 20 seconds the run and every child of it are ended
  - [OS] windows: Ctrl+Break to its process group, then the process tree is ended
  - linux / macos: SIGINT to its group, then SIGTERM and SIGKILL
- **A Docker or WSL run:** the Linux runner's own stop (`linux_check.py --stop`), which sends an interrupt to check.py
  inside Linux. The container is never stopped

## Settings on this PC

`tools/local/debugger.toml` is git-ignored and belongs to this PC. It is written on the first start; edit it by hand.

| Setting | Default | What it does |
|---|---|---|
| `data_folder` | `~/.fusion-admin` | Where the trail, the runs' records and their logs go. It must be outside the repo; a start with it inside the repo stops with an error |
| `refresh` | `2` | Seconds between the page's updates (the top bar changes it for the session) |
| `keep_runs` | `200` | How many runs' records are kept; older ones are moved to `runs/old/`, never deleted |

The Linux runner's own settings (its work folder, the WSL distro) are in `tools/local/linux.toml`, as
[tools/CLAUDE.md](../CLAUDE.md) says.

## Where its data goes

All of it goes in the data folder, outside the repo. A repo in Dropbox or another synced folder may have little space.

```text
<data folder>/
    admin.token            the start's token - readable by you only, a new one at each start
    admin.json             its port, for other fronts (port null once it ends)
    runs/2026-12/<id>.json each finished run's record ...
    runs/2026-12/<id>.log  ... and its whole log
    runs/old/              records past keep_runs, moved here
    memory/2026-12.jsonl   the memory trail, one line a measurement, one file a month
```

## Security

The hard rule (CLAUDE.md Rule 0) holds here:

- **On this machine only:** it listens on 127.0.0.1 only
  - Each ask must name the host 127.0.0.1 or localhost with its port, so a web page elsewhere can't reach it under
    another name
- **A token for every ask:** a new token is made at each start and written only to `admin.token` (readable by you
  only)
  - The window gets it in the part of the address after `#`, which a browser never sends; it is never logged
- **A fixed list of commands:** nothing can send it a shell command, a path or code
  - A test name is accepted only in pytest's form (`tests/x.py::name`), and only when its file is in `tests/`
  - An example is accepted only by a name that exists in `examples/`
- **No key or password** is stored or shown

## Setting up a new PC

1. Python and GCC as in CLAUDE.md "Setting up a new machine"
2. `pip install -r tools/debugger/requirements.txt` installs psutil (CPU and memory) and pywebview (the window)
   - **[OS] windows:** the window uses WebView2, which is part of Windows 10 and 11
   - **macos:** it uses WebKit, which is built in
   - **linux:** pywebview needs GTK (`python3-gi gir1.2-webkit2-4.1`) or Qt (`pip install pywebview[qt]`); without
     them the page opens in the browser
3. Docker or WSL only for the Linux buttons - our own test bench (35.17); see [tools/CLAUDE.md](../CLAUDE.md)
4. Without psutil the page still works, without CPU and memory figures; without pywebview it opens in the browser

## Other fronts - a browser, your own page

- With `--no-window`, any page or tool on this PC can use the backend:
  - the port is in `<data folder>/admin.json`
  - the token is in `admin.token`
  - send it as the header `X-Admin-Token`
- The asks are in [files/spec/171-DevAdmin.md](../../files/spec/171-DevAdmin.md) section 5: `/api/runs`,
  `/api/runs/<id>/log?from=N`, `/api/commands`, `/api/footprint`, `/api/trail`, `/api/records`, `/api/compare?a=&b=`
  and the rest in `server.py`
- A POST must be JSON

## The files

| File | What it holds |
|---|---|
| `admin.py` | Starts it: the backend, then the window or the browser |
| `server.py` | The backend: HTTP on 127.0.0.1, the token, the asks |
| `runs.py` | The fixed command table; runs started, followed, stopped and kept |
| `sources.py` | What it reads: logs, failures, check.py's stage, Docker, WSL |
| `footprint.py` | CPU and memory, a finished program's peak, the memory trail |
| `config.py` | The settings file and the data folder |
| `page/` | The pages: `index.html`, `admin.css`, `admin.js` |
| `mockup.html` | The approved layout (35.18a), with sample data - kept as the reference |
| `requirements.txt` | psutil and pywebview |

Tests: `tests/test_dev_admin.py`.
