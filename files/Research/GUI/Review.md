# The Fusion GUI framework proposal - reviewed (2026-12-25)

Research **R23** (files/FEATURES.md) - **for later; research only for now** (the user, 2026-12-24). Input, not
decisions (CLAUDE.md Rule 3c).

The files beside this one:
- [Fusion_GUI_Framework_Research_Proposal.md](Fusion_GUI_Framework_Research_Proposal.md) - ChatGPT's proposal: desktop
  and web apps as HTML / CSS in a small browser shell, the work in background services, four independent libraries;
  its section 19 is a review by Claude (in a chat), already part of the file
- [Fusion_Layers.svg](Fusion_Layers.svg) - the libraries in layers: Layer 0 core Fusion, Layer 1 raw libraries
  (Fusion.GUI, .Data, .Media, .Platform, .Render), Layer 2 complete kits on top (UI Kit, Data Explorer, Media Player,
  App Shell, Game Kit 2D), the application above; names provisional

![Fusion library layers](Fusion_Layers.svg)

Contents:
- [1. The user's direction](#direction)
- [2. What is right, and fits Fusion](#right)
- [3. Where it needs care](#care)
- [4. Scheduled as R23](#scheduled)

<a id="direction"></a>
## 1. The user's direction

- **HTML / CSS is the default, not the only way** (the user, 2026-12-24): the proposal says "do not require a GUI tree
  in code" - right as a default; but a developer who wants to build the interface in code can
- **Code-built UI already has its shape in Fusion:** builder blocks (72.2) - `page { }`, `section("A") { }` - build a
  tree of objects, checked by the compiler. A GUI library could take such a tree and produce the same HTML the
  default way uses, so both ways end in one page. Illustrative only:

```text
Page home = Page() {
    title = "Customers"
    section("Search") {
        input("name")
        button("Find") { onClick = find }
    }
}
```

- **The layers picture** fits how Fusion's libraries are planned: Layer 0 the language and its run-time, Layer 1
  small single-purpose modules (fusionlib, Task 43), Layer 2 ready-made kits on top - as DSL packages build on the
  core (Task 72)

<a id="right"></a>
## 2. What is right, and fits Fusion

- **The slow work off the screen's thread** - files, logs, SQL, media in their own workers: in Fusion those are
  services (Task 42), each owning its resource
- **Bounded queues and back pressure** - a fast producer must not fill memory (files/Concurrency.md); "never silently
  discard source records" is Fusion's no-silent-changes rule
- **Every resource has an owner, cleanup predictable** - windows, file handles, cursors, timers: ownership first
  (files/Ownership.md); closing a view doesn't destroy a service another window still uses
- **Nothing drawn when nothing changes** - an idle app uses no CPU; frames only while an animation or video runs
- **Virtual lists** - a million rows, only the visible ones made (the proposal's section 7) - with section 19.7's
  catch: a browser caps a scroll area's height, so the list maps the scroll position to a row
- **The browser's own media** - `<video>`, `<audio>`, Web Audio - no codecs of our own
- **The bridge between the page and Fusion is the main work** (section 19.2) - the rest is reused
- **Console apps stay first-class**; the data libraries work without a GUI - and can be tested without one
- **Security** - the page may call only what is offered to it, each call's values checked (the proposal's section 14;
  R13.2's capability permissions)

<a id="care"></a>
## 3. Where it needs care

- **Tauri is Rust** - Fusion compiles to C, so a C library for the window and its web view fits better: the system
  web views have C or C-callable interfaces (WebView2 on Windows, WebKitGTK on Linux, WKWebView through Objective-C on
  macOS), and small C / C++ libraries wrap all three - to study, licences checked first
- **"JavaScript or Fusion for behaviour"** - section 19.4's suggestion is right for a first version: JavaScript in the
  page, Fusion in the services; Fusion in the page later needs a WebAssembly or JavaScript backend (Task 40, "Build
  kinds")
- **The web target** - files and SQL can't run in a browser as on a desktop; they need a server, the same call made
  local or remote (section 19.4)
- **Games** - the proposal excludes a game engine; the layers picture has a Game Kit 2D: 2D games on a canvas with a
  frame loop only while playing fits both (section 19.3); ECS (R19) is the larger answer
- **A visual editor** - live reload first (a saved change shows in under a second), existing tools for the rest;
  Fusion's own designer only if they fall short (section 19.5)
- **It waits for a lot:** services (Task 42), files and networking (Task 43), calling C libraries (extern, 60.1) - so
  nothing here can start before those

<a id="scheduled"></a>
## 4. Scheduled as R23

- **R23.1** The direction: HTML / CSS by default; a code-built interface with builder blocks as an option, both making
  the same page (the user, 2026-12-24)
- **R23.2** The window and web view through C - the system web views and the small C libraries over them compared
  with Tauri / Electron: size, start time, differences between systems (Linux's WebKitGTK tested from the start)
- **R23.3** The bridge: a page calling a Fusion service, the call made off the screen's thread, only the visible data
  sent back - the main work
- **R23.4** The first proof (the proposal's): a log viewer opening a file of several GB, searching it in a service,
  showing it in a virtual list - after Tasks 42 and 43
- **R23.5** The libraries in layers (the SVG): four Layer 1 libraries to start (GUI, Data, Media, Platform), split
  only when a real dependency problem shows (section 19.2); Layer 2 kits after
- **R23.6** The proposal's 15 open questions (its section 17) - settled when the GUI is built (D.161)
