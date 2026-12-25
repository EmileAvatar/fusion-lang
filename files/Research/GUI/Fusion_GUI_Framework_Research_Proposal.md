# Fusion GUI Framework
## Research Proposal and Architecture Direction

**Status:** Research and design proposal  
**Project:** Fusion language  
**Scope:** Desktop applications, web applications, data-heavy interfaces, and audio/video playback  
**Primary design preference:** HTML/CSS for the interface, JavaScript or Fusion code for behaviour, with specialised workers and independent modular libraries.

---

# 1. Executive summary

Fusion should provide a cross-platform application framework that can create:

- Desktop applications with a browser-like interface.
- Websites and browser applications.
- Text-oriented console applications.
- Data-heavy applications such as log viewers, SQL explorers and dashboards.
- Media applications that play audio and video, including fullscreen playback.

This is **not** a proposal to build a game engine. Ordinary desktop applications should not continuously render at game frame rates. Rendering should be event-driven when the interface is static, with scheduled updates only for active animations or media presentation.

The user's preferred development model is:

1. **HTML** describes the interface structure.
2. **CSS** controls layout, styling and responsive behaviour.
3. **JavaScript or Fusion code** implements application behaviour.
4. **Dedicated workers/services** handle expensive or continuous work such as file loading, log processing, SQL requests, audio and video.
5. **Independent libraries** provide the four main capability areas: GUI/presentation, data processing, media, and platform integration.

The desktop application should behave like a small, controlled browser shell: it hosts the HTML/CSS UI and connects it to Fusion services. The web target should use the actual browser environment rather than attempting to emulate a desktop window inside a canvas.

The guiding principle:

> Keep the interface declarative and visible in a WYSIWYG editor. Keep behaviour separate. Keep expensive work out of the UI thread. Load only the modules an application needs.

---

# 2. Scope and non-goals

## 2.1 In scope

- Desktop GUI on Windows, macOS and Linux.
- Web UI and WebAssembly integration.
- HTML/CSS-based interface authoring.
- JavaScript and Fusion behaviour.
- WYSIWYG visual editor and live preview.
- Native desktop window management.
- Worker-based background processing.
- Large text files, logs, tables and SQL datasets.
- Audio/video playback and streaming.
- Accessibility, input, themes, packaging and diagnostics.
- Modular libraries that can be included independently.

## 2.2 Not the primary target

- A game-engine rendering loop.
- A GUI defined primarily through nested code.
- A requirement that every control be custom-drawn by Fusion.
- A requirement that all application data be loaded into memory.
- A single monolithic GUI library containing every feature.
- A custom video codec or DRM implementation when mature platform/browser facilities already exist.

Fusion may later support custom graphics and game-like rendering, but that should be a separate specialist capability rather than the default GUI architecture.

---

# 3. Preferred developer experience

## 3.1 HTML/CSS for structure and appearance

The interface should be authored in HTML and CSS because:

- Developers can see the structure directly.
- Existing editors understand HTML and CSS.
- Browser developer tools and design tools are mature.
- CSS already provides layout, responsive design, typography, themes and visual states.
- A WYSIWYG editor can show the actual result while the developer edits it.
- Designers and developers can work on presentation without rewriting application logic.

Avoid inventing a large Fusion-only markup language that duplicates HTML and CSS.

Fusion should extend the web platform where necessary, not replace it without a strong reason.

## 3.2 JavaScript or Fusion code for behaviour

Behaviour should be separate from the markup.

Possible arrangement:

```text
CustomerApp/
├── app.html
├── styles/
│   ├── base.css
│   ├── layout.css
│   └── theme.css
├── scripts/
│   ├── app.js
│   ├── customers.js
│   └── navigation.js
├── workers/
│   ├── data.worker.js
│   ├── logs.worker.js
│   └── media.worker.js
└── fusion/
    └── services.fusion
```

This is an illustrative project layout. The exact file extensions and execution model need to be decided by the Fusion compiler/runtime design.

The application should be able to use JavaScript for browser-native behaviour and Fusion services for typed, compiled or performance-sensitive functionality.

Do not require developers to write a GUI tree in Fusion code when HTML is clearer and easier to preview.

## 3.3 Desktop as a mini-browser shell

A Fusion desktop application can host a web-based UI inside a native application window.

The shell should provide:

- Native window creation and lifecycle.
- A controlled HTML/CSS rendering environment.
- Access to approved Fusion services.
- File and folder dialogs.
- Clipboard integration.
- Notifications.
- Native menus and system tray integration.
- Secure communication between the UI and native services.
- Application packaging and updates.

Potential implementation references:

- Tauri: https://tauri.app/
- WebView2: https://learn.microsoft.com/en-us/microsoft-edge/webview2/
- WKWebView: https://developer.apple.com/documentation/webkit/wkwebview
- WebKit: https://webkit.org/
- Electron: https://www.electronjs.org/

**Important trade-off:** A system WebView is usually lighter than bundling a full Chromium runtime, but browser engines and versions differ across operating systems. Fusion needs a compatibility and testing policy. If identical rendering across platforms is more important than package size, bundling a browser engine may be justified for some applications.

## 3.4 Web target

For websites, Fusion should use the browser's normal facilities:

- HTML and CSS.
- DOM events.
- Browser accessibility tree.
- Native media elements.
- Web Workers.
- WebAssembly where appropriate.
- WebGPU or Canvas for specialist rendering.
- Browser storage and networking APIs.

The web target should not pretend that a browser is a native desktop window.

---

# 4. Four principal capability areas

Each major capability area should live in its own dedicated library/module. The modules should have clear interfaces and optional dependencies.

```text
Fusion Application
       |
       +-- GUI / Presentation library
       |
       +-- Data / Processing library
       |
       +-- Media library
       |
       +-- Platform / Runtime integration library
```

These are four architectural areas, not necessarily four indivisible packages. Each should be internally modular.

## 4.1 GUI / Presentation library

Responsibilities:

- HTML hosting and document lifecycle.
- CSS and layout.
- DOM and event integration.
- UI state and application navigation.
- Window-to-view integration.
- Theme and design tokens.
- Accessibility integration.
- WYSIWYG editor and preview integration.
- UI-to-service communication.
- Incremental rendering and update scheduling.

It should not perform large file reads, database queries, media decoding or other expensive operations directly.

## 4.2 Data / Processing library

Responsibilities:

- File access and streaming reads.
- Large text document handling.
- Log parsing and indexing.
- SQL/database providers.
- Data models and transformations.
- Search, filtering and sorting.
- Pagination and cursor handling.
- Bounded queues and backpressure.
- Cancellation and error handling.
- Data caching and optional disk-backed storage.

The data module should be usable without a GUI. A console application should be able to use it independently.

## 4.3 Media library

Responsibilities:

- Audio and video source management.
- Demultiplexing and decoding integration.
- Hardware acceleration where available.
- Buffering and stream management.
- Audio output.
- Video presentation surfaces.
- Audio/video synchronisation.
- Subtitles and multiple audio tracks.
- Seeking, playback speed and volume.
- Network recovery and adaptive streaming integration.

Use mature operating-system and browser media pipelines where possible. Fusion should provide a consistent API and lifecycle, not necessarily reimplement codecs.

## 4.4 Platform / Runtime integration library

Responsibilities:

- Windows, macOS and Linux window integration.
- Browser/WebAssembly integration.
- Native dialogs and menus.
- Clipboard and drag-and-drop.
- File-system permissions.
- Notifications and system tray.
- Monitor and DPI handling.
- Native accessibility bridges.
- Secure UI-to-native IPC.
- Packaging and application lifecycle.

The platform module should implement stable interfaces consumed by the other modules. The GUI core should not contain operating-system-specific code.

---

# 5. Architecture overview

```text
                 Fusion Application
                         |
             HTML / CSS presentation
                         |
              JavaScript / Fusion logic
                         |
                 UI service bridge
                         |
       +-----------------+-----------------+
       |                 |                 |
   Data services     Media services    Platform services
       |                 |                 |
   Data workers      Media workers      Native APIs
       |                 |                 |
   Files / SQL       Audio / Video      Windows / macOS /
   Logs / Streams    Decode / Buffer    Linux / Browser
       |
   Results / events / bounded messages
       |
   UI updates (small batches)
```

## 5.1 UI thread

The UI thread should be responsible for:

- Input handling.
- DOM updates.
- Layout and style recalculation.
- Accessibility updates.
- Presenting visible results.
- Short event handlers.

It should not be responsible for:

- Reading multi-gigabyte files.
- Parsing millions of log entries.
- Running long SQL queries.
- Decoding video.
- Performing large transformations.
- Waiting synchronously for network responses.

## 5.2 Workers and services

Workers should own expensive operations and their resources.

Examples:

- `LogWorker` owns the log file handle, parser and line index.
- `SqlWorker` owns the query operation and database cursor.
- `SearchWorker` owns an index or search task.
- `MediaService` owns the playback pipeline and buffers.
- `ImageWorker` handles image decoding/resizing when appropriate.

A worker should communicate with the UI using messages, events or shared-memory mechanisms where appropriate. The UI should receive compact results or batches rather than huge object graphs.

## 5.3 Worker lifecycle

Every worker/service needs:

- Start and stop.
- Cancellation.
- Timeout handling.
- Error reporting.
- Bounded input/output queues.
- Resource ownership.
- Shutdown and cleanup.
- Progress reporting.
- Health/diagnostic information.

A window closing should not automatically destroy a service if another window or application component still uses it. Ownership and lifetime need to be explicit.

---

# 6. Rendering and update behaviour

## 6.1 Event-driven rendering

Ordinary application windows should not continuously repaint.

Expected flow:

```text
UI is idle
    |
    +-- No unnecessary rendering work
    |
User changes something
    |
State / DOM changes
    |
Browser or renderer updates affected content
    |
UI returns to idle
```

For animations, schedule updates only while animation is active. For video, use the media presentation pipeline rather than asking the ordinary GUI to redraw the entire window at a fixed game-style frame rate.

## 6.2 Native WebView rendering versus custom rendering

The default desktop/web GUI should use HTML/CSS and the browser's rendering engine.

Custom rendering should be optional for specialist components such as:

- Large data visualisations.
- Charts.
- CAD-like surfaces.
- Custom diagrams.
- High-volume canvas drawing.
- GPU-assisted image processing.

Potential technologies:

| Technology | Possible role | Trade-off |
|---|---|---|
| DOM/CSS | Normal UI | Browser layout and DOM costs |
| Canvas 2D | Custom drawing | Accessibility and text selection need extra work |
| WebGPU | GPU-intensive custom visuals | More complexity and platform constraints |
| Skia | Native 2D rendering option | Additional integration and dependency |
| Direct2D | Windows 2D rendering | Windows-specific |
| Metal | Apple GPU rendering | Apple-specific |
| Vulkan | Cross-platform GPU backend | More engineering complexity |

Do not send every button, label and textbox through a custom GPU renderer. HTML/CSS already solves those problems well.

---

# 7. Large datasets, logs and text files

This is a major design requirement.

The framework must not load an entire large file or dataset into the UI merely to display it.

## 7.1 Virtualisation

A virtualised table or list creates visual elements only for visible rows and a small prefetch region.

Example:

- Dataset: 5,000,000 records.
- Visible rows: 40.
- Prefetch: 20 above and 20 below.
- Approximate rendered rows: 80.

The data source remains separate from the visible controls.

Required features:

- Virtual scrolling.
- Row recycling.
- Column virtualisation.
- Lazy loading.
- Incremental updates.
- Stable record identifiers.
- Sorting and filtering.
- Pagination/cursors.
- Selection preservation.
- Cancellation of obsolete requests.

## 7.2 Large text and log viewer

Use a specialised chunk-based text document model rather than one enormous string or one GUI control per line.

Required features:

- Incremental file reading.
- Memory mapping where suitable.
- Chunk-based storage.
- Line indexing.
- Background search.
- Optional search indexing.
- Syntax/log-level highlighting.
- Selection and copy.
- Optional line wrapping.
- Jump-to-line support.
- Tail/follow mode.
- File rotation detection.
- Memory limits and cache policies.

Example conceptual flow:

```text
Log file
   |
Log worker
   |
Read chunks
   |
Parse / index / filter
   |
Bounded result batches
   |
Virtualised log view
```

The UI should request the visible range and nearby prefetch range. It should not request the entire file.

## 7.3 SQL and remote datasets

Database operations should be asynchronous and progressively deliver results.

Required features:

- Async query execution.
- Cursor or pagination support.
- Configurable fetch batches.
- Cancellation.
- Query timeouts.
- Connection lifecycle management.
- Error reporting.
- Backpressure.
- Optional local caching.
- Stable row identity.

Do not assume that fetching a fixed number of rows automatically makes a query efficient. Database indexing, query plans, ordering and server-side filtering still matter.

## 7.4 Backpressure

If a log producer generates 20,000 entries per second and the UI can only display a fraction of that rate, unlimited buffering will eventually exhaust memory.

The system needs:

- Bounded queues.
- Batch messages.
- Consumer-driven flow control where possible.
- Configurable buffering.
- Disk spill or persistence where appropriate.
- Clear overload reporting.
- Safe coalescing of display refreshes.

Never silently discard source records just because the UI cannot display them all. The data pipeline and display pipeline have different requirements.

---

# 8. Audio and video

Audio/video should be an independent media subsystem, not a special case of ordinary GUI drawing.

## 8.1 Media pipeline

```text
Media source
     |
Demultiplexer
     |
     +-------------------+
     |                   |
Video decoder       Audio decoder
     |                   |
Video buffers       Audio buffers
     |                   |
Video surface       Audio output
     |                   |
     +--------+----------+
              |
       Playback clock
       Synchronisation
```

## 8.2 Required media features

- Local files and network streams.
- Play, pause and stop.
- Seeking.
- Buffering.
- Hardware decoding where available.
- Audio/video synchronisation.
- Subtitles.
- Multiple audio tracks.
- Playback speed.
- Volume and mute.
- Fullscreen.
- Resume position.
- Network recovery.
- Adaptive streaming integration.
- Resource cleanup.

## 8.3 Browser media integration

Use browser-native media features when targeting the web:

- HTMLMediaElement: https://developer.mozilla.org/en-US/docs/Web/API/HTMLMediaElement
- Media Source Extensions: https://developer.mozilla.org/en-US/docs/Web/API/Media_Source_Extensions_API
- WebCodecs: https://developer.mozilla.org/en-US/docs/Web/API/WebCodecs_API
- Web Audio API: https://developer.mozilla.org/en-US/docs/Web/API/Web_Audio_API

WebCodecs is a lower-level building block, not the default replacement for normal browser video playback.

For protected services such as Netflix, playback depends on browser support, DRM/Encrypted Media Extensions, platform integration and provider licensing. Fusion should use a supported browser media pipeline rather than promise that a custom decoder can play protected content.

---

# 9. Desktop and web platform strategy

## 9.1 Desktop

The preferred approach is a native application shell hosting a web-based UI.

Responsibilities:

- Native window lifecycle.
- WebView hosting.
- Secure service bridge.
- File and folder dialogs.
- Native menus.
- Clipboard.
- Notifications.
- System tray.
- Drag-and-drop.
- Multi-monitor and DPI handling.
- Packaging and updates.

Potential references:

- Tauri: https://tauri.app/
- WebView2: https://learn.microsoft.com/en-us/microsoft-edge/webview2/
- WKWebView: https://developer.apple.com/documentation/webkit/wkwebview
- Electron: https://www.electronjs.org/

## 9.2 Web

Use the browser as the platform:

- DOM and CSS for normal UI.
- Web Workers for background work.
- Native media elements for playback.
- WebAssembly for suitable compiled Fusion functionality.
- WebGPU/Canvas for specialist rendering.
- Browser accessibility and input APIs.

WebAssembly is an execution target, not a complete GUI system. It needs browser APIs and an integration layer.

Reference: https://webassembly.org/getting-started/developers-guide/

## 9.3 Console

Console applications should remain a first-class option.

A text-only application should not need the GUI runtime.

The data, database, file and media services should be usable from console applications wherever appropriate. This also helps test the services independently of the GUI.

---

# 10. WYSIWYG editor and design workflow

This is a core requirement, not a nice-to-have.

The developer should be able to open an HTML/CSS interface in a visual editor and see the result while editing.

## 10.1 Desired editor features

- Live preview.
- Visual element selection.
- DOM/HTML structure panel.
- CSS property inspector.
- Drag-and-drop layout editing.
- Grid and Flexbox visual guides.
- Responsive viewport presets.
- Theme preview.
- Component library.
- Accessibility inspection.
- Event/behaviour association.
- Asset browser.
- Desktop and browser preview.
- Hot reload.
- Error and diagnostic panel.

## 10.2 Source and visual editor must stay synchronised

The visual editor should edit real HTML and CSS rather than storing the entire design in an opaque proprietary format.

The source remains authoritative and can be edited manually.

The editor should preserve formatting and avoid rewriting unrelated markup when a visual property changes.

## 10.3 Existing tools worth studying

| Tool | Why study it | Limitation / consideration |
|---|---|---|
| VS Code | HTML/CSS editing and extensions | Not a full visual page designer |
| Chrome DevTools | Live DOM/CSS inspection | Primarily a debugging tool |
| Firefox DevTools | Layout and accessibility inspection | Not a complete WYSIWYG authoring environment |
| Pinegrow | Visual HTML/CSS editing | Commercial product |
| Webflow | Visual web design workflow | Hosted platform and proprietary workflow |
| Builder.io | Visual editing and component integration | Product/platform dependencies |
| Qt Designer | Visual form designer | Qt-specific UI model |
| Visual Studio designer tools | Visual desktop design | Technology-specific |

References:

- VS Code: https://code.visualstudio.com/
- Chrome DevTools: https://developer.chrome.com/docs/devtools/
- Firefox DevTools: https://firefox-source-docs.mozilla.org/devtools-user/
- Pinegrow: https://pinegrow.com/
- Webflow: https://webflow.com/
- Qt Designer: https://doc.qt.io/qt-6/qtdesigner-manual.html

**Research question:** Should Fusion build its own editor, integrate an existing editor, or provide a Fusion extension/plugin for an existing editor? This should be evaluated before committing to a large visual-editor project.

---

# 11. Existing frameworks and technologies to compare

The following technologies provide useful architectural references. They are not all direct competitors because some are widget toolkits, some are renderers, and others are desktop shells or browser platforms.

| Technology | Language / basis | Strengths | Weaknesses / trade-offs |
|---|---|---|---|
| Qt | C++ | Mature widgets, model/view, desktop tooling | Large ecosystem and dependency footprint |
| GTK | C | Native-oriented desktop UI, rendering model | Platform conventions and API differences |
| WPF | C# / XAML | Data binding, templates, desktop design | Windows-specific |
| WinUI 3 | C# / C++ | Modern Windows integration | Windows-specific |
| wxWidgets | C++ | Native controls, cross-platform | Platform appearance/behaviour varies |
| FLTK | C++ | Lightweight and relatively simple | Smaller widget ecosystem |
| JavaFX | Java | Scene graph, CSS, properties | Java ecosystem and runtime considerations |
| egui | Rust | Simple immediate-mode UI, web target | Not primarily a conventional native-widget toolkit |
| Dear ImGui | C++ | Excellent developer tools and debug UI | Less suited to polished consumer application UI without additional work |
| Slint | Rust / C++ | Declarative UI | Smaller ecosystem than Qt |
| HTML/CSS/JS | Web platform | Excellent authoring, editor and browser support | Browser runtime and DOM performance considerations |
| Flutter | Dart | Consistent custom rendering and widgets | Ships its own rendering/runtime stack |
| Electron | JS / Chromium / Node | Mature desktop web application model | Bundled Chromium increases footprint |
| Tauri | Rust / system WebView | Smaller desktop shell approach | WebView differences between platforms |
| Blazor | C# / .NET | Strong C# integration | Runtime and browser constraints |

## 11.1 Immediate-mode versus retained-mode

These are useful GUI programming models, but Fusion's preferred HTML/CSS approach changes their importance.

- Retained-mode: the UI has a persistent element/document representation. HTML DOM is a familiar example.
- Immediate-mode: the application describes the UI during each UI update. egui and Dear ImGui are examples.

Fusion should not force developers to use an immediate-mode GUI DSL. It may still provide immediate-mode/custom drawing as an optional specialist facility.

References:

- egui: https://github.com/emilk/egui
- Dear ImGui: https://github.com/ocornut/imgui
- Qt model/view: https://doc.qt.io/qt-6/model-view-programming.html

---

# 12. Performance and reliability requirements

Performance needs measurable acceptance tests.

Suggested initial engineering targets (to be validated on defined reference hardware):

| Test | Proposed target |
|---|---|
| Idle static application | Near-zero additional CPU usage |
| Unchanged UI | No unnecessary continuous repaint |
| Simple interaction | Responsive, ideally under 16 ms |
| Animated UI | Schedule frames only while active |
| 1 million row dataset | Display using virtualisation |
| Multi-GB log file | Open incrementally |
| Large-file scrolling | No full-document layout/render |
| SQL results | Progressive, cancellable loading |
| Background processing | No long work on UI thread |
| Video playback | Use hardware decoding when available |
| Closing a window | Deterministic cleanup of owned resources |

These are goals, not guaranteed results. Benchmarks must define hardware, dataset shape, browser/WebView version and measurement method.

## 12.1 Required diagnostics

- UI event latency.
- Long-running UI tasks.
- DOM size and update counts.
- Layout/style recalculation time.
- Worker queue sizes.
- Memory allocation and peak usage.
- File and database throughput.
- Cache hit rates.
- Video dropped frames.
- Audio underruns.
- GPU resource usage.
- Resource leaks.
- Cancellation latency.

## 12.2 Resource lifecycle and ownership

Fusion's ownership model could help manage:

- Windows and views.
- Worker/service lifetimes.
- File handles.
- Database cursors.
- Network streams.
- GPU resources.
- Media buffers.
- Event subscriptions.
- Timers and scheduled work.

A resource should have an explicit owner and predictable cleanup. Closing a view should cancel view-specific work without unexpectedly destroying a shared data service.

---

# 13. Modular library structure

A possible package layout:

```text
Fusion.GUI.Core
Fusion.GUI.Desktop
Fusion.GUI.Web
Fusion.GUI.Editor
Fusion.GUI.Accessibility
Fusion.GUI.Diagnostics

Fusion.Data.Core
Fusion.Data.Files
Fusion.Data.Text
Fusion.Data.Logs
Fusion.Data.SQL
Fusion.Data.Virtual

Fusion.Media.Core
Fusion.Media.Audio
Fusion.Media.Video
Fusion.Media.Streaming

Fusion.Platform.Core
Fusion.Platform.Windows
Fusion.Platform.MacOS
Fusion.Platform.Linux
Fusion.Platform.Browser

Fusion.Render.Core
Fusion.Render.Canvas
Fusion.Render.GPU
```

The exact names are provisional.

## 13.1 Dependency principles

- Core modules must remain small.
- Optional modules must not become mandatory dependencies.
- Media must not depend on the GUI controls library.
- Data providers must work from console applications.
- GUI controls must consume data interfaces, not database implementations.
- Platform backends must implement shared contracts.
- A web application should not pull in native desktop libraries.
- A basic form should not pull in video decoding or GPU compute libraries.

## 13.2 Profiles as dependency presets

Profiles can simplify package selection:

| Profile | Typical modules |
|---|---|
| GUI.Basic | GUI core, HTML host, basic controls |
| GUI.Desktop | Basic + native window integration |
| GUI.Web | Browser integration |
| GUI.Data | Data providers, virtualisation, text/log support |
| GUI.Media | Audio/video and streaming |
| GUI.Custom | Canvas and specialist rendering |
| GUI.Full | Selected full application capabilities |

Profiles should be dependency presets, not rigid monolithic packages.

---

# 14. Security considerations

A desktop web-based UI creates a security boundary between HTML/JavaScript and native Fusion services.

Required design:

- Explicitly expose only approved native functions.
- Validate all IPC messages and arguments.
- Avoid unrestricted filesystem access from the UI.
- Apply least-privilege permissions.
- Separate untrusted web content from privileged application content.
- Use secure defaults for navigation and external links.
- Manage secrets outside the DOM and ordinary frontend state.
- Validate file paths and resource identifiers.
- Define safe plugin/module loading rules.
- Audit dependencies and package integrity.

The desktop shell must not expose an unrestricted native bridge to arbitrary web pages.

---

# 15. Implementation roadmap

## Stage 1 – Desktop HTML host

- Create a native window.
- Host local HTML/CSS.
- Connect a minimal secure service bridge.
- Support window resize, close and lifecycle.
- Demonstrate a WYSIWYG-friendly development workflow.

**Acceptance application:** A small desktop settings application.

## Stage 2 – GUI foundation

- Navigation.
- Themes.
- Common controls using HTML/CSS.
- Keyboard and mouse handling.
- Dialogs.
- Responsive layouts.
- Accessibility basics.

**Acceptance application:** A multi-page desktop business application.

## Stage 3 – Worker and data architecture

- Worker lifecycle.
- Async messaging.
- Cancellation.
- Bounded queues.
- File streaming.
- SQL provider.
- Virtualised table.
- Large text document model.

**Acceptance application:** A log viewer that opens multi-GB files incrementally and remains responsive.

## Stage 4 – Web target

- Browser integration.
- WASM integration.
- Worker support.
- Browser permissions.
- Responsive layouts.
- Native media element integration.

**Acceptance application:** The same business UI running as a website.

## Stage 5 – Media

- Audio playback.
- Video playback.
- Fullscreen.
- Streaming.
- Hardware decoding where supported.
- Buffering and synchronisation.

**Acceptance application:** A desktop media viewer and a browser media page.

## Stage 6 – Visual editor

- Live preview.
- HTML/CSS source synchronisation.
- Visual element selection.
- Layout/property inspector.
- Responsive preview.
- Component library.
- Accessibility inspection.

**Acceptance application:** A developer can create and edit a complete application screen visually without writing the interface as nested Fusion code.

## Stage 7 – Production hardening

- Cross-platform testing.
- Security audit.
- Memory/resource diagnostics.
- Performance benchmarks.
- Packaging and deployment.
- Documentation and examples.

---

# 16. Images and visual references

The image links below are deliberately external Markdown links or project documentation links so they can be opened from a Markdown viewer. Some are project pages containing screenshots or galleries rather than direct image files; those pages are more reliable than undocumented image-host URLs.

## GUI frameworks

- [egui project and screenshots](https://www.egui.rs/)
- [Dear ImGui repository and screenshots](https://github.com/ocornut/imgui)
- [Qt examples and screenshots](https://www.qt.io/)
- [GTK project](https://www.gtk.org/)
- [WPF overview and examples](https://learn.microsoft.com/en-us/dotnet/desktop/wpf/)
- [Flutter showcase](https://flutter.dev/showcase)
- [Slint examples](https://slint.dev/)
- [FLTK project](https://www.fltk.org/)

## Desktop web shells

- [Tauri](https://tauri.app/)
- [Electron](https://www.electronjs.org/)
- [Microsoft WebView2](https://learn.microsoft.com/en-us/microsoft-edge/webview2/)
- [WebKit](https://webkit.org/)

## Visual editors and browser tools

- [Pinegrow visual HTML/CSS editor](https://pinegrow.com/)
- [Webflow visual designer](https://webflow.com/)
- [Chrome DevTools](https://developer.chrome.com/docs/devtools/)
- [Firefox Developer Tools](https://firefox-source-docs.mozilla.org/devtools-user/)
- [Qt Designer](https://doc.qt.io/qt-6/qtdesigner-manual.html)

## Media and rendering

- [FFmpeg](https://ffmpeg.org/)
- [WebCodecs](https://developer.mozilla.org/en-US/docs/Web/API/WebCodecs_API)
- [Media Source Extensions](https://developer.mozilla.org/en-US/docs/Web/API/Media_Source_Extensions_API)
- [Skia](https://skia.org/)
- [WebGPU](https://developer.mozilla.org/en-US/docs/Web/API/WebGPU_API)

---

# 17. Open research questions

These decisions should be investigated before implementation becomes difficult to change.

1. **Desktop WebView strategy:** Use the system WebView, bundle a browser engine, or support both?
2. **JavaScript runtime:** Use the browser's JavaScript engine for UI behaviour and a separate Fusion runtime for services, or integrate them more tightly?
3. **Service communication:** Message passing only, shared memory for selected workloads, or both?
4. **Worker scheduling:** How are worker pools sized, prioritised and isolated?
5. **Data ownership:** Which services own file handles, cursors, buffers and caches?
6. **Large text model:** Chunked document storage, memory mapping, disk-backed indexing, or a combination?
7. **Virtualisation:** What common data-provider contract supports tables, lists, trees and text views?
8. **Web/native parity:** Which controls and APIs must behave identically, and where are platform-specific behaviours acceptable?
9. **Visual editor:** Build a Fusion editor, integrate an existing editor, or develop an extension?
10. **Styling:** Use standard CSS directly, define a constrained supported subset, or add Fusion-specific properties?
11. **Media:** Which native media APIs and libraries should each platform backend use?
12. **Accessibility:** What is the common accessibility contract and how is it mapped to native/browser APIs?
13. **Packaging:** How are optional modules, assets, WebView dependencies and native libraries distributed?
14. **Security:** What permissions can an application request and how are they enforced?
15. **Diagnostics:** How can the compiler/runtime identify blocking UI work, excessive DOM updates, unbounded queues and resource leaks?

---

# 18. Final architectural recommendation

Fusion should not try to create another GUI language where developers describe every control in nested application code.

The preferred direction is:

- **HTML** for interface structure.
- **CSS** for layout, responsive design and appearance.
- **JavaScript and Fusion** for behaviour and application services.
- **Native WebView shell** for desktop applications.
- **Browser runtime** for websites.
- **Dedicated workers/services** for large data, logs, SQL, audio and video.
- **Independent modular libraries** for GUI, data, media and platform integration.
- **WYSIWYG editor** that edits real HTML/CSS and keeps source and preview synchronised.
- **Console applications** that can use the same data and service libraries without loading the GUI.

The main performance objective is not to draw a button at 240 FPS. It is to keep the application responsive while background services process large files, millions of records, network streams and media.

The main developer-experience objective is to make the interface easy to create, inspect and modify visually, without sacrificing the ability to write precise behaviour and high-performance services.

**Recommended first proof of concept:** Build a small Fusion desktop shell hosting an HTML/CSS interface, connect it to a background worker, and create a log viewer that incrementally opens and searches a very large file. This single prototype will test the most important architectural assumptions: desktop hosting, HTML/CSS authoring, service communication, worker isolation, virtualisation and UI responsiveness.

---

# 19. Review notes (Claude) – for discussion

These are suggestions, not decisions. The core direction (HTML/CSS plus a system WebView) suits the goal. The main risk is size: as written, this is several large projects.

## 19.1 Make "simple" testable

The smallest app should be this and no more:

```text
hello/
├── app.html
├── app.css
└── app.fusion
```

`fusion run` opens it on the desktop, `fusion run --web` in a browser, and `fusion build` packages it.

Proposed rules (the Java test):

- No UI built in code and no layout managers. Layout is CSS.
- No hand-written worker or message plumbing. Calling a Fusion function from the UI is async, and the runtime moves it off the UI thread.
- A saved HTML or CSS change shows in under a second.
- A basic app needs no configuration file.

## 19.2 Build less

| Area | Build | Reuse |
|---|---|---|
| Window and WebView | Thin Fusion layer | Tauri, or the libraries under it (wry, tao) |
| Rendering and layout | Nothing | WebView / browser |
| Media | Small API wrapper | `<video>`, `<audio>`, Web Audio |
| Editor | Live reload first | DevTools, VS Code, Pinegrow |
| UI to Fusion bridge | **This is the main work** | - |

Start with four packages (GUI, Data, Media, Platform). Split them only when a real dependency problem appears, instead of planning about 25 up front.

## 19.3 Games

The goal includes games, but sections 1 and 2 exclude a game engine. Suggested line:

- **In:** 2D and casual games using Canvas or WebGL, with an opt-in frame loop, keyboard/gamepad input and sound.
- **Out (for now):** a 3D engine, physics and a scene editor.

## 19.4 One default for behaviour

"JavaScript or Fusion" gives two ways to do everything. Suggested for version 1: JavaScript for screen behaviour, Fusion for services. Writing UI behaviour in Fusion can come later, compiled to JavaScript or WebAssembly.

The web target also needs a rule: services such as SQL and local files cannot run directly in a browser the way they do on desktop. They need a server side. The same function call should work in both, with the runtime choosing local or remote.

## 19.5 Editor timing

Section 10 calls the WYSIWYG editor core, but the roadmap leaves it to Stage 6. Suggested: live reload and inspection in Stage 1, and a custom visual editor only if existing tools prove inadequate.

## 19.6 "Small and fast" needs numbers

Starting targets to test, not promises:

| Measure | Target |
|---|---|
| Packaged hello app (system WebView already installed) | Under 10 MB |
| Cold start to visible window | Under 1 second |
| Lines needed for hello app | Under 20 |

Memory should also be measured, since a WebView is not free.

## 19.7 Technical risks to prototype early

- **Linux:** the system WebView is usually WebKitGTK, which can differ from Windows and macOS in media and GPU support. Test there from the start.
- **Huge lists:** browsers cap the height of a scrollable element, so millions of rows cannot simply use one tall spacer. The virtual list needs to map scroll position to row number.
- **Large data over the bridge:** send only the visible rows, never whole result sets.
- **Mobile:** not mentioned. Decide whether it is out of scope or later.

## 19.8 Suggested first milestones

1. Hello app: HTML button calls a Fusion function, with live reload.
2. The same app running on the web.
3. The large log viewer.
4. A small video player and a simple 2D game.
