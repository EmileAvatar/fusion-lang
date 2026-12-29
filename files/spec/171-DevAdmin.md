[< 170 Build](170-Build.md) | [Index](index.md) | [180 StandardLibrary >](180-StandardLibrary.md) <!-- nav -->

# 171 Dev Admin - watching a Fusion build and the program it makes

**Status:** designed (the user, 2026-12-29 - D.407), not built. The first version is built for Fusion's own
development (FEATURES 35.18); the same tool then becomes part of Fusion's tooling for every developer. The name is
"Dev Admin" (`fusion admin` - D.411); in Fusion's IDE libraries (fusionlib.IDE, spec 183) it will be there as **Fusion Monitor**.

**Contents**
- [1. What it is](#1-what-it-is)
- [2. Off unless asked for](#2-off-unless-asked-for)
- [3. An independent app](#3-an-independent-app)
- [4. The tabs](#4-the-tabs)
- [5. The backend - other dashboards, VS Code, a developer's own tools](#5-the-backend---other-dashboards-vs-code-a-developers-own-tools)
- [6. A developer's own tabs](#6-a-developers-own-tabs)
- [7. Keys and passwords - never stored](#7-keys-and-passwords---never-stored)
- [8. Where its data goes](#8-where-its-data-goes)
- [9. Security](#9-security)
- [10. Every system](#10-every-system)
- [11. Settings](#11-settings)
- [12. What is built first, and what later](#12-what-is-built-first-and-what-later)
- [13. Decided](#13-decided)
- [14. Research - how others watch their programs](#14-research---how-others-watch-their-programs)

## 1. What it is

- A tool that **assists in monitoring** a Fusion build and the program it builds: what is compiling and running, its
  logs, its CPU and memory - while it happens, and over time
- For debugging and development only - never part of a program a developer ships
- **Optional:** not every developer will use it; many have their own tools. Fusion never assumes what a developer
  wants (D.406) - the Dev Admin is there for those who turn it on, and its backend lets the others feed their own

## 2. Off unless asked for

- **Off by default.** A build without it is exactly as today: nothing extra runs, nothing listens, nothing is written
- Turned on when calling the compiler, or for a project in its settings - both (D.410):

```text
fusion build app.fusion --admin          # this build reports to the Dev Admin
```

```toml
[admin]
enabled = false     # true: every build of this project reports to the Dev Admin
```

- **A build never depends on it:** if the Dev Admin isn't running, a build with `--admin` builds as normal and says so
  in one line; it never waits for it, and never fails because of it

| `--admin` or `enabled` | The Dev Admin running | What happens |
|---|---|---|
| off | no | the build as today |
| off | yes | the build as today - the Dev Admin doesn't see it |
| on | yes | the build reports to it: its stages, its logs, its processes; the program it runs is watched too |
| on | no | the build as today, and one line: "Dev Admin not running - start it with `fusion admin`" |

## 3. An independent app

- Started once and **left running** (`fusion admin`, or from the menu / start-up); builds connect to it as they come -
  it is never reopened for each build, which would annoy developers
- Closing its window keeps it running in the background (a tray icon - `[OS]` below) until it is told to quit
- Several projects and builds at once - each run in the list with its project's name
- The window and the backend are two parts: the window shows what the backend collects; the backend may run with no
  window at all (section 5)

## 4. The tabs

| Tab | Shows | Who it is for |
|---|---|---|
| 1 Build & run | Each build: what is compiling, its stages, its log as it comes, the program it built being run, its output, failures with their reason; buttons for the fixed commands (build, run, test, stop) | Fusion's own developers see **Fusion** being compiled and tested; a developer sees **their app** compiled and run |
| 2 Resources | The PC's CPU and memory, the build's (every process of it), the running program's; the last minutes as lines; the **memory trail** - each program's peak memory, run by run, so a growth shows; **the Dev Admin's own CPU and memory** (D.412) | both |
| N Own tabs | Tabs a developer adds (section 6) - the design of how they are added comes later | developers |

- The layout of tabs 1 and 2: the approved mockup, `tools/debugger/mockup.html` (35.18a)
- The tabs are **HTML, CSS and JavaScript** - the same pages in the Dev Admin's window, a browser, VS Code or another
  dashboard; each tab asks the backend for its data (section 5)
- **The window (D.408):** a small native window around the system's own web view, so the same pages show on every
  system - `[OS]` windows: WebView2; macos: WebKit; linux: WebKitGTK; through pywebview in the Python version, in
  Fusion later

## 5. The backend - other dashboards, VS Code, a developer's own tools

- The backend collects everything - runs, logs, processes, CPU, memory, the trail - and answers on the local machine
  only (section 9) - **HTTP on 127.0.0.1 with a token made at each start (D.409)**; a named pipe / Unix
  socket is added later
- **Anything can be the front:** the Dev Admin's window, a browser, a VS Code panel (with Fusion's extension), a
  developer's own app, page or tool - developers choose how they want it
- What it offers (a sketch - the exact names when built):

| Ask | Answer |
|---|---|
| `runs` | the runs in progress and finished: what, where, project, started, time, stage, state |
| `runs/<id>/log` | its log so far; then each new line as it comes (a stream) |
| `runs/<id>/processes` | each of its processes: CPU, memory now, its peak |
| `machine` | the PC: system, CPU, memory, free space in the data folder |
| `trail?program=&where=` | the memory trail: each run's peak for that program |
| `commands` | the fixed list of commands this backend runs, each with its options |
| `commands/<name>` (asked to run) | starts it; answers with the new run's id |
| `runs/<id>/stop` (asked) | stops that run - the run, not its container or machine |

- **Standard formats out (D.412 - after the first version, Task 75):** a run exported as a **Chrome / Perfetto trace**
  (JSON - opened in ui.perfetto.dev or chrome://tracing, in the browser, nothing sent away); **OTLP** and a
  **Prometheus `/metrics`** answer, so Grafana and other dashboards read Fusion's data
- **Bounded (D.412 - the first version):** every log, history and list the backend keeps in memory has a fixed
  size - the oldest dropped first, the drop counted and shown; the Dev Admin never grows without end while left running
- A **debug** program built with `--admin` can also report its own state through the debug control channel (42.37c);
  a release program never has that channel (D.406)

## 6. A developer's own tabs

- A tab is a folder of HTML / CSS / JS in a **folder of its own, apart from Fusion's** - the developer's code, not
  Fusion's - named in the settings (`[admin] tabsFolder`):

```text
my-project/
    app.fusion
    fusion.toml               [admin] tabsFolder = "admin-tabs"
    admin-tabs/
        orders/               one tab
            tab.toml          its name, its order, what it may ask the backend
            index.html
            orders.css
            orders.js
```

- Its page asks the backend for the data it needs - Fusion's own (a run, the memory) or what the developer adds
- **How tabs are added, what a tab may ask for, and how a developer adds their own data: designed later** (the user,
  2026-12-29) - FEATURES 35.18 lists it

## 7. Keys and passwords - never stored

The hard rule (CLAUDE.md Rule 0) holds here too: **the Dev Admin stores no key, password or token** - not in its
settings, its data folder, its logs, a tab's folder or the trail. A tab or a command that needs one names **where it
is loaded from**, and the backend reads it only when it is used:

```toml
[admin.credentials.ordersApi]
from = "env"                          # an environment variable
name = "ORDERS_API_TOKEN"

[admin.credentials.signing]
from = "file"                         # a key file - outside the project folder, never in it
path = "~/keys/signing.key"

[admin.credentials.cloud]
from = "aws"                          # the AWS credential chain (profile, environment, instance role)
profile = "dev"
```

- Other sources the same way (a credential store, another provider) - a name and where, never the value
- A path inside the project or repo folder is refused (the key would end up in git)
- What is read is never written down, logged, shown in full or sent to a tab - a tab asks the backend to do the call;
  it never receives the key itself

## 8. Where its data goes

- The trail, the kept logs and the work folders go to a **data folder outside the project** (`[admin] dataFolder`,
  default in the user's home - `~/.fusion-admin`), never into the repo: a repo may be in Dropbox or another synced
  folder with little space (the user, 2026-12-29)
- The memory trail: JSON Lines, one file a month (`<data folder>/memory/2026-12.jsonl`), each line one run's peak for
  one program (program, project, where, when, peak, how long); exported as CSV on request
- **A run's record (D.412 - the first version):** each finished run kept as one file - what, where, when, its stages,
  its result, its processes' peaks, its log (`<data folder>/runs/2026-12/<id>.json`, the log beside it); listed in
  tab 1, opened again and two compared (time, memory, the tests that changed); old ones moved away by size or age,
  a setting
- Nothing in it is a secret (section 7)

## 9. Security

- **Local only:** the backend answers on this machine only, never on the network; only the same user may reach it - every ask carries the token
  made at its start, kept in a file only this user can read (in the data folder, never the project - D.409)
- **A fixed list of commands:** a front can ask for a command from the list, with options from their fixed set; there
  is no way to send a shell command, a path to run, or code
- A test or program name passed on is checked against the project's own files first
- A developer's tab runs in the page, not in the backend; it can ask the backend only what its `tab.toml` allows
- No keys or passwords stored or shown (section 7)
- Off by default (section 2): nothing listens until the developer starts it

## 10. Every system

Every part that differs carries an `[OS]` note in its code (CLAUDE.md Rule 0b):

- **Processes, CPU, memory, peak:** windows - the process's peak working set; linux / macos - the largest seen while
  watching, and the kernel's figure for a finished child; one library for all three (`psutil` in the first version)
- **Stopping a run:** windows - Ctrl+C / Ctrl+Break to its console, then ending it; linux / macos - SIGINT, then
  SIGTERM / SIGKILL (as `tools/linux/linux_check.py` does)
- **Running in the background:** windows - the tray; macos - the menu bar; linux - the tray where the desktop has one
- **Folders:** the home folder is the running user's, found at start - never written into the code
- **Linux in Docker or WSL:** our own test bench (35.17) - a developer needs neither

## 11. Settings

Designed, not built - in `files/fusionSettings.xml` and `files/showcase/fusion.toml` (Task 75):

| Setting | Default | What it does |
|---|---|---|
| `[admin] enabled` | `false` | Every build of this project reports to the Dev Admin (as `--admin` on each call) |
| `[admin] dataFolder` | `~/.fusion-admin` | Where the trail, kept logs and work folders go - outside the project |
| `[admin] tabsFolder` | none | The folder of the project's own tabs (section 6) |
| `[admin] trail` | `true` | Keep the memory trail of each program built and run |
| `[admin] keepRuns` | `200` | How many runs' records are kept in the data folder; older ones moved to `old/` (D.412) |
| `[admin.credentials.<name>]` | none | Where a key is loaded from - never the key (section 7) |

## 12. What is built first, and what later

1. **For Fusion's own development (35.18):** tab 1 for Fusion being compiled and tested (check.py, the examples, the
   self-hosted compiler, the Linux runs) and each run's record kept and reopened, tab 2 with the memory trail of the
   compiler and the examples and the Dev Admin's own footprint; bounded buffers; written in
   Python, as the rest of Fusion's tools; its settings in the git-ignored `tools/local/`
2. **Then part of Fusion's tooling (Task 75):** `fusion admin`, `--admin`, `[admin]` in fusion.toml - a developer's app
   compiled and run in tab 1; the backend for other fronts; the Perfetto trace, OTLP and Prometheus; the VS Code panel
3. **Later:** a developer's own tabs (section 6 - designed first); written in Fusion once Fusion can

## 13. Decided

- **D.407** What it is (sections 1-8)
- **D.408** The window: the system's own web view (Q.257 A)
- **D.409** The backend: HTTP on 127.0.0.1 with a token; a pipe / socket later (Q.258 A)
- **D.410** Turned on by `--admin` or `[admin] enabled` (Q.259 A)
- **D.411** The name: Dev Admin; Fusion Monitor in the IDE libraries (Q.260 A)
- **D.412** From the research: bounded buffers, its own footprint and kept runs first; the Perfetto trace, OTLP and
  Prometheus after (Q.261 A)

## 14. Research - how others watch their programs

The user, 2026-12-29 (research R27): before the spec is settled, what other languages, game engines and
high-performance programs use to watch a program - its debugging, monitoring, profiling and logs - and what Fusion
takes from them. Each row: the tools, how they are turned on, how a tool reaches the program, and the lesson.

#### 14.1 Programming languages

| Language | Tools | Turned on | How a tool reaches the program | The lesson for Fusion |
|---|---|---|---|---|
| Java | JDK Flight Recorder (JFR) + JDK Mission Control, `jcmd`, JMX, VisualVM, async-profiler; logs: SLF4J, Logback, Log4j2 | JFR at start (`-XX:StartFlightRecording`) or later by `jcmd <pid> JFR.start`; can stay on - a circular buffer, under 1-2% cost | `jcmd` attaches locally; JMX over the network needs its own authentication | a cheap recording kept always, dumped when asked; a recording file opened later in the viewer |
| C# / .NET | `dotnet-counters`, `dotnet-trace`, `dotnet-dump`, `dotnet-gcdump`, `dotnet-monitor` (EventPipe); Visual Studio's Diagnostic Tools (a live CPU and memory graph while debugging); PerfView; logs: ILogger, OpenTelemetry | a diagnostic port in **every** process by default (`DOTNET_EnableDiagnostics=0` turns it off); the runtime can wait at start for a tool | a named pipe (windows) / Unix socket - only the launching user; a client library to write your own tool | same-user IPC is D.409's later B; a library for your own tool is the backend (section 5); VS's live graph is tab 2. On by default there - **off** in Fusion (D.406, D.407) |
| Go | `pprof` (`net/http/pprof`, `go tool pprof`), `runtime/trace`, `expvar`, Delve; logs: `slog` | importing `net/http/pprof` adds its pages to the default web server | HTTP | a warning: an exposed pprof page is a known hole - anyone reaching it reads profiles and traces, and can slow the program (security scanners flag it). Never on by an import alone; local only, a token (section 9) |
| Rust | `tokio-console` (with `console-subscriber`), `tracing`, `cargo flamegraph`, `dhat-rs`, heaptrack, `tracy-client`; logs: `log` | at build: the `tokio_unstable` flag and one call at the top of `main` | gRPC to a terminal viewer | on only when the developer builds it in; the viewer a separate program |
| Python | `cProfile`, `py-spy` (attaches to a running process, no change to its code), `tracemalloc`, memray; logs: `logging` | py-spy from outside; tracemalloc in the code | the system's own attach | watching without a restart (Fusion: later, through the debug channel - 42.37c) |
| JavaScript / Node.js | `--inspect` (the Chrome DevTools Protocol): breakpoints, CPU profiles, heap snapshots; clinic.js; logs: pino | a flag; listens on 127.0.0.1:9229 by default | WebSocket | local by default; widening it (0.0.0.0) is warned against as remote code execution - an SSH tunnel advised instead |
| Erlang / Elixir | `observer` (a window: processes, memory, load), recon, Phoenix LiveDashboard (in the browser; **own pages** through PageBuilder), telemetry | a library added to the program | Erlang's distribution / the web | a developer's own pages beside the built-in ones - section 6 (tab N) |
| C / C++ | gdb, lldb; Valgrind (Massif, DHAT), heaptrack, perf, the sanitizers (ASan, LSan), Intel VTune, AMD uProf, Windows Performance Recorder / Analyzer (ETW), Visual Studio's profiler; logs: spdlog, quill (low-latency) | outside tools, or compiled in (sanitizers) | the system (ptrace, ETW, perf events) | Massif makes a program about 20 times slower, heaptrack far less: measure the **peak** cheaply always (the trail), the deep tools only when asked |
| Zig | the General Purpose Allocator's leak report; Tracy | the allocator chosen in the code | - | the allocator itself reports - Fusion's leak check is the same idea |
| Swift / Apple | Instruments (Allocations, Leaks, Time Profiler), `os_signpost`, Xcode's memory graph | from Xcode | the system | a signpost - a named stretch of time shown on the timeline |
| Kotlin / Android | Android Studio's Profiler; Perfetto system traces | from the IDE | adb | - |

#### 14.2 Game engines and game tools

| Engine / tool | What it shows | Turned on | How it reaches the program | The lesson for Fusion |
|---|---|---|---|---|
| Unity | the Profiler (CPU, memory, rendering - frame by frame), the Memory Profiler package, the Frame Debugger | **only in a Development Build**; "Autoconnect Profiler" writes the editor's address into the build | TCP over the network or a cable (ports 54998-55511 opened) | a debug build only (D.406); a running build found and connected to; a frame-by-frame view |
| Unreal Engine | Unreal Insights - a **standalone app** (the Session Browser) left running; live sessions marked LIVE; `.utrace` files kept and reopened; a trace server; `stat` commands | `-trace=<channels>` on the command line | the trace server over TCP | the closest to the Dev Admin: an independent app, a list of runs live and past, records reopened later (sections 3, 8) |
| Godot | the debugger panel, **Monitors**, `Performance.add_custom_monitor("game/enemies", get_enemy_count)` - a developer's own values shown beside the built-in ones by category; remote debugging; Tracy | a run from the editor | TCP | a developer's own values by a single call - section 6, a simple "add a monitor" later |
| Tracy | a frame and sampling profiler, to nanoseconds; memory - a graph, leaks still alive at exit, rewinding to any point; locks, context switches | compiled in; `TRACY_ON_DEMAND` collects only once the viewer connects | the program the client, the viewer the server, over TCP | collect only when watched; a warning in its docs: buffering with no viewer grows the program's memory - the Dev Admin's buffers are bounded |
| Remotery | CPU and GPU timings; one C file | compiled in | a WebSocket to a viewer in a **web browser** | an HTML viewer is enough - D.408's choice |
| Superluminal, Optick, PIX (DirectX, Xbox), NVIDIA Nsight Systems / Graphics, RenderDoc | frame timing, CPU sampling, GPU work and shaders | outside tools | the system and the graphics driver | GPU tools later, with graphics (HIDL) - not in the first version |
| Dear ImGui + ImPlot | a game's own debug panels drawn inside it | compiled in | - | Fusion keeps the watching outside the program - nothing added to it unasked (D.406) |

#### 14.3 High-performance and server programs

| Tool | What it is | The lesson for Fusion |
|---|---|---|
| OpenTelemetry (OTLP) | the open standard for traces, metrics and logs, sent over HTTP or gRPC; read by Grafana (Mimir, Loki, Tempo) and many others | an OTLP export later: a developer's own dashboard reads Fusion's data without a Fusion front (section 5) |
| Prometheus + Grafana | a program offers `/metrics` (a text format); Prometheus collects them; Grafana draws dashboards | the same - a `/metrics` answer later |
| Perfetto | a trace viewer that runs in the browser - the trace is processed **locally** (WebAssembly), nothing sent away; opens the Chrome JSON trace format | a run saved as a Chrome / Perfetto trace opens in ui.perfetto.dev - a deep timeline without writing our own |
| perf + flame graphs, eBPF (bcc, bpftrace), DTrace, ETW / WPA | the systems' own profilers - linux; macos / BSD; windows | `[OS]`: each system's deep tool, named in tab 2's help - the Dev Admin doesn't replace them |
| Pyroscope, Parca, Polar Signals | continuous profiling in production, by eBPF; vendors report a few percent of cost or less (their own measurements) | measure the Dev Admin's own cost, and show it |
| htop / btop, Task Manager / Resource Monitor / Process Explorer, Activity Monitor | each system's process monitor | tab 2 is these, for one build and its program only |
| Logging for speed (spdlog, quill, structured JSON lines, an async writer, a ring buffer) | logs that cost little on a hot path | Fusion's logs as JSON Lines (the trail already is), written off the hot path |

#### 14.4 What Fusion takes

1. **Off unless asked for** - Unity (a Development Build), Rust's `tokio_unstable`, Node's `--inspect`; .NET is on by
   default and Go's pprof turns on by an import - the two Fusion doesn't follow (D.406, D.407, section 2)
2. **An independent viewer, the program its client** - Unreal Insights, Tracy, the Unity Profiler, tokio-console
   (section 3)
3. **HTML is enough for the viewer** - Remotery, Perfetto, Phoenix LiveDashboard, Chrome DevTools (D.408)
4. **Local only, the same user, a token** - .NET's same-user port, Node's 127.0.0.1 and its warning, pprof's history
   (D.409, section 9)
5. **Cheap always, deep when asked** - JFR's always-on buffer, Tracy on demand, heaptrack against Massif: the trail
   keeps peaks only; a deep heap record only when the developer asks
6. **Standard formats out** - OTLP, Prometheus, the Chrome / Perfetto trace: a developer's own tools read Fusion's
   data (section 5)
7. **A developer's own values and pages** - Godot's custom monitors, LiveDashboard's pages, .NET's own counters
   (section 6, tab N)
8. **Records kept and reopened** - `.jfr`, `.utrace`, Tracy's files: a run kept in the data folder, opened again and
   compared (section 8)
9. **Watching without a restart** - `jcmd`, `dotnet-trace`, py-spy: later, through the debug channel (42.37c)
10. **The watcher's own cost shown** - Tracy's memory warning, continuous profiling's few percent: bounded buffers,
    and the Dev Admin's own CPU and memory in tab 2

Taken into the spec (D.412 - Q.261 A): bounded buffers, the Dev Admin's own footprint in tab 2 and a run's record
kept and reopened in the first version (sections 4, 5, 8); a Chrome / Perfetto trace, OTLP and Prometheus after it
(section 5, Task 75).

#### 14.5 Sources

- Java: [JDK Mission Control](https://www.oracle.com/java/technologies/jdk-mission-control.html),
  [Using JDK Flight Recorder (Red Hat)](https://docs.redhat.com/en/documentation/red_hat_build_of_openjdk/17/html/using_jdk_flight_recorder_with_red_hat_build_of_openjdk/openjdk-flight-recorded-overview),
  [JEP 328: Flight Recorder](https://openjdk.org/jeps/328)
- .NET: [Diagnostic port](https://learn.microsoft.com/dotnet/core/diagnostics/diagnostic-port),
  [EventPipe](https://learn.microsoft.com/dotnet/core/diagnostics/eventpipe),
  [dotnet-trace](https://learn.microsoft.com/en-us/dotNET/core/diagnostics/dotnet-trace),
  [Diagnostics client library](https://learn.microsoft.com/dotnet/core/diagnostics/diagnostics-client-library)
- Go: [the pprof default-mux issue](https://golang.org/issue/46307),
  [OWASP: observability pipeline security](https://cheatsheetseries.owasp.org/cheatsheets/Observability_and_Telemetry_Pipeline_Security_Cheat_Sheet.html)
- Rust: [console-subscriber](https://docs.rs/console-subscriber), [tracy-client](https://docs.rs/tracy-client)
- Node.js: [Debugging Node.js](https://nodejs.org/en/learn/getting-started/debugging)
- Elixir: [Phoenix LiveDashboard](https://github.com/phoenixframework/phoenix_live_dashboard/),
  [PageBuilder](https://hexdocs.pm/phoenix_live_dashboard/Phoenix.LiveDashboard.PageBuilder.html)
- C / C++: [heaptrack](https://www.github.com/KDE/heaptrack), [Valgrind DHAT](https://valgrind.org/docs/manual/dh-manual.html),
  [Massif (Red Hat)](https://docs.redhat.com/en/documentation/Red_Hat_Enterprise_Linux/6/html/performance_tuning_guide/ch05s03s03),
  [a better DHAT](https://blog.mozilla.org/nnethercote/2019/04/17/a-better-dhat/)
- Unity: [Profiling a target device](https://docs.unity.com/en-us/engine/6000.0/manual/analysis/profiler/profiling-applications/profiling-target-device)
- Unreal: [Unreal Insights](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-insights-in-unreal-engine),
  [the Session Browser](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-insights-session-browser-for-unreal-engine),
  [Trace in UE5](https://dev.epicgames.com/documentation/unreal-engine/trace-in-unreal-engine-5)
- Godot: [Custom performance monitors](https://docs.godotengine.org/en/stable/tutorials/scripting/debug/custom_performance_monitors.html),
  [Tracy in Godot](https://docs.godotengine.org/en/latest/engine_details/development/profiling/tracy.html)
- Remotery: [Remotery](https://github.com/dougbinks/Remotery)
- GPU: [Nsight Graphics](https://developer.nvidia.com/nsight-graphics)
- Perfetto: [Perfetto docs](https://docs.perfetto.dev),
  [Other trace formats](https://perfetto.dev/docs/getting-started/other-formats)
- OpenTelemetry / Grafana: [OTLP in Grafana](https://grafana.com/docs/grafana-cloud/send-data/otlp/),
  [What is OpenTelemetry?](https://grafana.com/oss/opentelemetry/)
- Continuous profiling: [Continuous profiling in production (Grafana)](https://grafana.com/blog/continuous-profiling-in-production-a-real-world-example-to-measure-benefits-and-costs),
  [Parca](https://github.com/parca-dev/parca)

[< 170 Build](170-Build.md) | [Index](index.md) | [180 StandardLibrary >](180-StandardLibrary.md) <!-- nav -->
