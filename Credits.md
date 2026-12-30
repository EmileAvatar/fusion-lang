# Credits - the work of others this project uses or keeps

Fusion's own code and documents are under the Apache License 2.0 (LICENSE, NOTICE - R18.5). This file credits everything else the project
keeps or builds on: research papers, articles, videos, tools and libraries - with their authors and licences. (Other
projects call such a file NOTICE, THIRD-PARTY-NOTICES, ATTRIBUTIONS or CREDITS.)

When something new is added to the repository - a paper, a transcript, a picture, a library - it gets a line here in
the same session (user, 2026-12-06).

**Contents**

- [1. Research papers kept in full](#1-research-papers-kept-in-full)
- [2. Papers and articles referenced](#2-papers-and-articles-referenced)
- [3. Videos summarised in the research notes](#3-videos-summarised-in-the-research-notes)
- [4. Languages and projects that inspired Fusion](#4-languages-and-projects-that-inspired-fusion)
- [5. Tools and libraries the project uses](#5-tools-and-libraries-the-project-uses)
- [6. AI assistance](#6-ai-assistance)

---

## 1. Research papers kept in full

Kept unchanged, for the project's non-commercial research, as their licences allow.

| Paper | Authors | Published | Licence | In the repository |
|---|---|---|---|---|
| When Lifetimes Liberate: A Type System for Arenas with Higher-Order Reachability Tracking | Siyuan He, Songlin Jia, Yuyan Bao, Tiark Rompf | Proc. ACM Program. Lang. 10 (OOPSLA1), 2026 - [doi:10.1145/3798254](https://doi.org/10.1145/3798254) | [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/) - the paper's own notice: "Copyright held by the owner/author(s)" | `files/Research/Memory/FSMA/Papers/When_Lifetimes_Liberate_OOPSLA2026.pdf` |
| Semantic Versioning 2.0.0 (a specification) | Tom Preston-Werner | [semver.org/spec/v2.0.0.html](https://semver.org/spec/v2.0.0.html) - source [github.com/semver/semver](https://github.com/semver/semver) | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) | `files/Research/Versioning/Sources/semver-2.0.0.md` (saved 2026-12-18) |
| The Cargo Book - The Manifest Format | the Rust Project Developers | [doc.rust-lang.org/cargo/reference/manifest.html](https://doc.rust-lang.org/cargo/reference/manifest.html) | MIT or [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) (the Cargo repository's licence) | `files/Research/Versioning/Sources/cargo-manifest.md` (saved 2026-12-18, converted from the page's HTML) |
| Spegion: Implicit and Non-Lexical Regions with Sized Allocations | Jack Hughes, Michael Vollmer, Mark Batty | ECOOP 2025, LIPIcs vol. 333, article 15 - [doi:10.4230/LIPIcs.ECOOP.2025.15](https://doi.org/10.4230/LIPIcs.ECOOP.2025.15) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | `files/Research/Memory/FSMA/Papers/Spegion_ECOOP2025.pdf` |

---

## 2. Papers and articles referenced

Linked, not copied. Each one's authors and links are in the file named.

- **FSMA's reading list** - ten memory-management papers (Project Verona, OCaml's modes, serialized heaps, Bosque,
  regions with generational GC, GPU memory, huge pages): `files/Research/Memory/FSMA/Papers/Reading_List.md`
- **Microsoft - "We Need a Safer Systems Programming Language"** (2019); **Google - Android memory safety** (2024);
  **CISA - memory safety recommendations** (2023): `files/Research/Security/Fusion_security_architecture.md`
- **Martin Fowler - "Introduction to Domain Specific Languages"** (JAOO 2006, InfoQ), his DSL guide and "Language
  Workbenches" (martinfowler.com): `files/Research/Languages/ChatGPT_features_and_domains.md`
- **B-Trees** (slides on SlideServe, author not named): https://www.slideserve.com/hedva/b-trees-powerpoint-ppt-presentation -
  a copy kept for the user only, not in the repository (its licence is unknown) - R11.16
- **Small C compilers and compiler tools** - chibicc and 8cc (Rui Ueyama), TinyCC (Fabrice Bellard and contributors),
  lacc, cproc, jcc; re2c, Lemon, GNU Bison, QBE, LLVM: `files/Research/Compiler/MiniC/MiniC_Summary.md`
- **ECS and data-oriented design** - Anisha Tasnim and Tian Zhao, "The Essence of Entity Component System" (SAC '26,
  https://doi.org/10.1145/3748522.3779910); EnTT (Michele Caini), Flecs (Sander Mertens), Bevy ECS, Unity Entities;
  Robert Nystrom's Game Programming Patterns ("Data Locality"); Mike Acton, "Data-Oriented Design and C++":
  `files/Research/Paradigms/Fusion_OOP_ECS_DOD_Research.md` (section 15, 18)
- **Tiny Tapeout** (tinytapeout.com - Matt Venn and the Tiny Tapeout team; "Testing your design" first written by
  Tholin) - its "Working with HDLs" guides, summarised in our own words, not copied (the site states no licence for
  its text): `files/Research/Hardware/TinyTapeout.md`; the tools and courses it names (Yosys, OpenLane / LibreLane,
  cocotb, GTKWave, 8bitworkshop, HDLBits, Ripes, Zero to ASIC) linked there and in
  `files/Research/Hardware/Linear_Distributed_Processor_Module_Proposal.md` section 12
- **Intel 64 and IA-32 Architectures Software Developer's Manuals** (Intel Corporation, order numbers 325462-093 - all
  four volumes, September 2026 - and 253665 - Volume 1):
  https://www.intel.com/content/www/us/en/developer/articles/technical/intel-sdm.html - a copy kept for the user only,
  not in the repository (git-ignored); its notice allows an unmodified copy to be published, code in it 0BSD, no
  derivatives; its terms in `files/Research/Hardware/HIDL_Instruction_Sets.md` section 7 - R20.7

---

## 3. Videos summarised in the research notes

Each note keeps the video's link, title and a summary or transcript, for the project's research; the videos belong
to their creators.

| Video | Note |
|---|---|
| [Everything You Need to Know About Goose Programming](https://www.youtube.com/watch?v=up495zjcH7k) | `files/Research/Memory/FSMA/Goose_explained.md` |
| [Four less common programming languages](https://www.youtube.com/shorts/Dp2Vi0X7rc0) | `files/Research/Languages/Four_uncommon_languages.md` |
| [3 Programming Languages That Will Shape the Future by 2030](https://www.youtube.com/watch?v=ctcxwVno0Gs) | `files/Research/Languages/Three_languages_2030.md` |
| [The 5 Levels Of C++](https://www.youtube.com/watch?v=WMr3eFHMTeQ) | `files/Research/Languages/Five_levels_of_Cpp.md` |
| [Learn C before it's too late](https://www.youtube.com/watch?v=pFgkh59Pk28) | `files/Research/Strings/Learn_C_before_too_late.md` |
| [7 Free Open-Source Tools Every Beginner Programmer Should Know](https://www.youtube.com/shorts/lqOyX_l8ex0) | `files/Research/Tools/Seven_free_tools.md` |
| [Anthropic Made a New Programming Language: Rattle vs Rust](https://www.youtube.com/watch?v=LCU3lEyehj4) | `files/Research/Languages/Rattle/Rattle_vs_Rust.md` |
| [I Spent 18 Months Using Rust And Regret It](https://www.youtube.com/watch?v=7ySVWcFHz98) | `files/Research/RustZig/RustPitfalls.md` |
| [Why I Don't Like Rust](https://www.youtube.com/watch?v=gKKZvnRYzFI) | `files/Research/RustZig/WhyYoutuberdontlikeRust.md` |
| [Why Zig over Rust, C, C++, Odin ...](https://www.youtube.com/watch?v=6ausp1qPWfk) | `files/Research/RustZig/whyZig.md` |
| [Anthropic Didn't Break Encryption. It Broke Something Worse.](https://www.youtube.com/watch?v=cazommw4e8Y) | `files/Research/Security/Post_quantum_crypto_agility.md` |
| [Goose vs Rust vs C++ - I Tested an AI-Built Language](https://www.youtube.com/watch?v=v3-5rKKhbzM) | `files/Research/Memory/FSMA/Goose_vs_Rust_vs_Cpp.md` |
| [The President of the C++ Alliance Just Chose Rust. Not for Safety.](https://www.youtube.com/watch?v=kc_kJp3O0Og) (Tracefile) | `files/Research/Ecosystem/Cpp_Alliance_chose_Rust.md` |
| [How Much Memory for 1,000,000 Threads in 7 Languages](https://www.youtube.com/watch?v=WjKQQAFwrR4) - on Piotr Kolaczkowski's [How Much Memory Do You Need to Run 1 Million Concurrent Tasks?](https://pkolaczk.github.io/memory-consumption-of-async/) | `files/Research/Services/Million_tasks_memory.md` |

---

## 4. Languages and projects that inspired Fusion

- **Goose** (Wouter van Oortmerssen) - data stacks, compiling through C; and his earlier **Lobster** - FSMA (R11)
- **Maia** ([maia-eda.net](https://maia-eda.net/)) - testbench ideas for HIDL (Task 41)
- **Chisel, Amaranth, SpinalHDL, Clash** - languages that generate Verilog, to compare for HIDL (R20.3)
- **Rattle, AnTT and x86-model** ([github.com/anthropics/rattle](https://github.com/anthropics/rattle) - Anthropic PBC,
  Apache-2.0, 2026) - a verified Rust-like language, its proof assistant and a formal x86 model; reviewed, nothing
  copied: `files/Research/Languages/Rattle/Review.md` (R21)
- **Core** ([core-lang.dev](https://core-lang.dev), [code](https://codeberg.org/core-lang/core) - EUPL-1.2, from
  Dora by dinfuehr, MIT) - its principles compared with Fusion's (Task 53, files/Research/Languages/Core_lang.md)
- **Rust, Zig, Go, Python, C, C#, Java, VB.NET** - the ideas README's "What Fusion takes from each" lists
- **w3schools** - the tutorial site's layout; **Compiler Explorer** (godbolt.org) - the idea in R12.6

---

## 5. Tools and libraries the project uses

Used to build and test Fusion; none is copied into the repository. Licences as their projects state them.

| Tool | Used for | Licence |
|---|---|---|
| Python | the compiler and the tools | PSF License |
| GCC | turning the generated C into programs | GPL-3.0 with the GCC Runtime Library Exception - programs built with it are not bound by the GPL |
| pytest, pytest-cov, pytest-xdist | the test suite | MIT |
| PyYAML | reading a settings.yaml | MIT |
| mypy, black | type checking, formatting | MIT |
| pylint | code quality | GPL-2.0 (a tool only) |

---

## 6. AI assistance

- **Claude (Anthropic)** - the compiler, tests, tools and documents, with the user (README "Contributors")
- **ChatGPT (OpenAI), Gemini and Google's AI** - research notes and reviews, each marked in its file; they saw only
  a small part of Fusion, so their notes are input, not decisions (CLAUDE.md Rule 3c)
- **Gemini** - a "Recursion Template" diagram (colour-coded slots, a loop arrow, a slot guide, a flow bar), given by
  the user (2026-12-30); `files/Recursion_template.svg` follows its layout, redrawn for Fusion's own code and its
  one-frame design
