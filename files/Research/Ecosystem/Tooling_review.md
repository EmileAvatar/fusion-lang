# The `fusion` console, packages and swappable toolchains - reviewed (2026-12-25)

Research **R22** (files/FEATURES.md). The user's note of 2026-12-24: review the video and ChatGPT's proposal, and how
the proposed Fusion console would fix C++'s problems and be better. ChatGPT sees only a small part of Fusion, so its
proposal is input, not decisions (CLAUDE.md Rule 3c).

The files beside this one:
- [Cpp_Alliance_chose_Rust.md](Cpp_Alliance_chose_Rust.md) - the video "The President of the C++ Alliance Just Chose
  Rust. Not for Safety." (Tracefile, youtube.com/watch?v=kc_kJp3O0Og): its transcript and a short answer
- [Fusion_Research_Proposal_Tooling_Packages_and_Swappable_Toolchains.md](Fusion_Research_Proposal_Tooling_Packages_and_Swappable_Toolchains.md) -
  ChatGPT's research brief (dated 2026-12-24): every language's tools compared, a `fusion` console in front of
  swappable parts, package forms, hashes and signatures

Contents:
- [1. The video - what it says](#video)
- [2. The proposal - what is right](#right)
- [3. Where it misreads Fusion](#misreads)
- [4. What Fusion already has or plans](#have)
- [5. How Fusion's console can do better than C++ - and than Cargo](#better)
- [6. What is new - scheduled as R22](#new)

<a id="video"></a>
## 1. The video - what it says

As the video tells it (its numbers are its own; not checked against the sources):

- **The project went to Rust for the parts, not the safety:** the president of the C++ Alliance (Vinnie Falco, author
  of Boost.Beast) wrote a new project in Rust because its libraries already existed - the AI tools' protocol has
  official libraries in 10 languages, none in C++
- **The small test:** fetch a page over TLS - Rust two commands and 20 seconds; C++ with vcpkg a build file, settings,
  OpenSSL compiled twice, 2 min 14 s. "Not a disaster - now do it for 50 libraries on three systems"
- **The surveys:** managing libraries the top pain of C++ developers (45% "major"), ahead of out-of-bounds bugs (20%);
  "give C++ something like Cargo" the top written answer in 2025 and 2026
- **Why C++ has none:** sharing a library is so hard that authors push it into the standard instead - where it can't
  be fixed (regex since 2011, still slow; networking proposed in 2005, still not in)
- **The catch:** 210,000 lines in 50 days, written by AI agents - "nobody reads the implementation"; people review
  the plan and the tests. An agent "needs libraries it can grab and a compiler that says no"
- **The price of easy:** the C++ test pulled in 5 libraries, the Rust one 108 packages; a widely used package was
  taken over and published with malware for 86 minutes - the project was saved by its lock file holding the old,
  clean version

<a id="right"></a>
## 2. The proposal - what is right

- **One entry point, separate parts behind it** - `fusion build / run / test / add` in front; the builder, the package
  manager, the tester each a part with a defined contract, swappable - Fusion's own rule: program to an interface
- **Profiles** - development (fast), validation (strict), release (pinned, reproducible), embedded (small) - and
  "a fast profile must not hide errors until release"
- **Swapping never silently changes a build** - a release records exactly which tools, versions and settings made it
  (the same as Fusion's "no silent changes")
- **Package forms** - source, prebuilt per target, a package with its dependencies, or all of these; the dependency
  list always visible, never hidden in a bundle; one copy of each artefact stored by its hash
- **Hashes, signatures and provenance are three different things** - a hash says the content didn't change, not who
  made it or whether it was safe; a changed hash for the same version a hard error
- **Standards, not our own cryptography** - Sigstore, TUF, in-toto, SLSA, SPDX / CycloneDX, OSV
- **Build less first** - its phases 1-2 (the compiler, then a small console) are where Fusion is; the rest after

<a id="misreads"></a>
## 3. Where it misreads Fusion

- **`Fusion.toml` / `Fusion.lock` / `config/memory.toml`** - Fusion's project file is `settings.toml` (one file, every
  section; optional), a library's is `package.toml` (72.13, MOD.016); a lock file is still to design. Not ChatGPT's
  mistake: on the account it was asked from, it had only our earlier references to `Fusion.toml` (the user, 2026-12-25)
- **`fusion` as the command** - the working name is `console` (files/Compiler_and_Commands.md, L2.3, SET.012); the
  name is decided with the language's name at 1.0 (D.317)
- **`fusion fmt`** - Fusion's method names say what they do: `format`, with `fmt` at most a short alias (R18.2)
- **"Do not assume Rust's borrow checker"** - Fusion has its own ownership rules, decided and partly built
  (files/Ownership.md, Task 48)
- **"HIDL supplier XML definitions"** - HIDL's format is not decided (41.1)
- **`[toolchains] compiler = "..."`** for each module - Fusion compiles a program as one C file today; separate
  compilation per module (and an ABI between modules) is Task 40's
- **Section 16 asks Claude for eight research documents (A-H)** - not now: they are planned as R22 items, each studied
  when its part is built (D.161)

<a id="have"></a>
## 4. What Fusion already has or plans

| The proposal's part | Fusion |
|---|---|
| The commands (new, build, run, test, check, fmt, doc, bench, add, publish ...) | all mapped in files/Compiler_and_Commands.md; `run` built (Task 58); `--docs`, `--todo`, `--expand`, `--settings` built |
| Project settings | `settings.toml` (optional), every setting in files/fusionSettings.xml |
| Library versions | built - `package.toml`, `[libraries]`, `--version` (72.13) |
| Library trust, sandboxing, supply chain | Task 39 (39.1 capability signatures, 39.4 sandboxing, 39.5 supply chain) |
| What code may touch | R13.2 capability permissions |
| Signed policy profiles | R8.7 |
| A package registry | R18.4 (after self-hosting) |
| Formatter, linter, debugger | R18.2, R18.3 |
| SBOMs | R18.7 |
| A reproducible self-build | R21.5 |
| Profiles | Precepts (Task 54) - settings files; build mode (`[build]`, designed) |
| Errors for tools and AI agents | built - `--errors json` (67.2) |

<a id="better"></a>
## 5. How Fusion's console can do better than C++ - and than Cargo

C++'s problem is not the language but everything around it: a compiler, a build generator (CMake), a build runner
(Ninja), a package manager (vcpkg or Conan) - each separate, each with its own files. Fusion can avoid that from the
start:

1. **One tool from day one** - `console add Http` changes `settings.toml` and nothing else; no build file to write, no
   tool to point at another (C++: install vcpkg, write CMakeLists.txt, tell it where vcpkg is)
2. **A package is Fusion source** - Fusion compiles a program and its libraries together into C, so most packages need
   no build of their own and no per-platform binaries; prebuilt ones only for large C libraries (OpenSSL)
3. **C libraries wrapped once** - the hard part of C++'s test was OpenSSL; a Fusion package wrapping a C library
   brings its prebuilt C parts per target, its source as the fallback - the user never builds it
4. **A broad standard library, so few packages** - fusionlib (Task 43) covers files, formats, networking and time, so a
   small program doesn't pull in 108 packages - fewer strangers' code in every build
5. **A package says what it may touch, and the compiler checks** (R13.2, 39.1) - a JSON package that may not reach the
   network can't send anything, even if its account is taken over: the attack in the video would fail at compile time.
   Cargo has nothing like it
6. **No code runs while building** - Cargo's `build.rs` runs whatever a package says, at install; Fusion packages have
   none, or one only inside a sandbox (39.4)
7. **The lock file with hashes, always** - written on the first build, a changed hash for the same version a hard
   error, updates only when asked (`console update`) - what saved the project in the video, made the default
8. **Settings, not scripts** - a build is settings (`[build]`, profiles as Precepts), never a program to read; a
   release records every setting and tool version in force (`--settings` already lists them)
9. **For AI agents** - the video's point: an agent picks the language with "parts on the shelf and a compiler that
   says no". Fusion's compiler already says no clearly (`file:line:col: error:` with a fix line, `--errors json`);
   with packages that say what they may touch, code that "nobody reads" is at least held to what it was allowed

<a id="new"></a>
## 6. What is new - scheduled as R22

- **R22.1** The console's parts behind contracts: builder, package manager, tester, formatter - each an interface, the
  default one built in, another chosen in settings; after self-hosting (with L2.3)
- **R22.2** Build profiles: development, validation, release, embedded - as settings files (Precepts, Task 54); which
  checks always run, whatever the profile
- **R22.3** Package forms: Fusion source (the default), prebuilt C parts per target with source as the fallback, the
  dependency list always visible; one store of artefacts by their hash
- **R22.4** The lock file: exact versions and hashes, written on the first build; a changed hash a hard error; with
  Task 39.5 - signatures and provenance from the standards (Sigstore, TUF, in-toto, SLSA), not our own
- **R22.5** No code run while building a package (or only in a sandboxed step - 39.4); a package's permissions
  checked by the compiler (R13.2, 39.1) - the answer to a taken-over package
- **R22.6** Measure the video's test in Fusion when packages exist: from an empty project to the answer, each step timed
  apart (resolving, downloading, compiling, linking, with and without a cache)
- **R22.7** The proposal's research documents (its section 16, A-H) - each written when its part is built (D.161)
