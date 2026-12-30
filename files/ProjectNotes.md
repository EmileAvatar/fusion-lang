# Project notes

Facts about the project and the user's dated notes, each already scheduled in `files/FEATURES.md` or reviewed
in `files/Research/` - moved from CLAUDE.md "Project notes" (user, 2026-12-30). A new note from the user goes
here, at the end, with its date.

- **Other languages kept for review (user, 2026-12-20):** `C:\Programming Projects\<name>` - the review goes in
  `files/Research/` - `rattle/` (Anthropic's Rattle, R21; four files Windows can't name left out by its sparse
  checkout, `git pull` to update)
- **Planned:** `files/Notes/Random/<topic>/` for topic notes kept together; the more important ones stay in
  `Notes/`
- **Repository is public** on GitHub (`EmileAvatar/fusion-lang`); history was scrubbed of a
  personal email on 2026-08-04
- **Name conflict:** another language is called Fusion (fusion-lang.org). Keep the name
  during development; rename once the language works reliably, before 1.0. Naming candidates
  (user, 2026-11-01 / 11-07): **CoreFusion**, **FusionCore**, **MaiaFusion** ("Fuse" is taken) - decided at the
  1.0 release, FusionCore the likely one - the logo a crane lifting C (samples in `Notes/icons examples`, professional
  ones later), another name if there are legal issues (D.317); no versions until fully self-hosted - that is 0.25, not
  1.0 (user, 2026-12-12 - D.316, D.319). Check first:
  "Maia" is the maia-eda.net verification language (below); "Core" is core-lang.dev (Task 53)
- **To check for HIDL (Task 41):** https://maia-eda.net/ - Maia, a small C-like language for
  self-checking HDL testbenches (compiles to a Verilog testbench). Its ideas we could use:
  a `DUT` block (ports, widths, clocks), drive / expect vectors (`[CLK, RST] -> [Q]`),
  pipeline depth `->n`, clock / timing declarations, `trigger f() when cond`, arbitrary bit
  widths, 2- / 4-state values (X, Z), bit slices
- **Memory: FSMA (user, 2026-11-24):** the Fusion Structured Memory Architecture - Data Stacks in the heap,
  each with a purpose, created and managed by the compiler - is research R11 (FEATURES):
  `files/Research/Memory/FSMA/FSMA.md` (rules and settings), images in the same folder (v2 Complex the main one)
- **Gemini's notes (user, 2026-11-26)**, some to explain the steps to the user: from source to machine code (pipeline,
  IR, ABI, x86-64, a HIDL compiler) - research R12, `files/Research/Compiler/`; C++, Goose, Rust and Zig compared
  for Fusion - R4.7, `files/Research/RustZig/Systems Language Design Comparison.docx`
- **Notes of 2026-11-27 (user)**, scheduled in FEATURES: data structures and the twelve new Data Stack kinds, a Data
  Stack made by hand, the v4 picture - R11.9; `files/Fusion Structured Memory Architecture.md` - R11.10; tuples -
  L6.7; a block of text in print - L3.10; coalesce and other helpers - 43.9; `Result<T, E>` - L9.3; structs made
  without being declared - L8.10; vectorised loops - L16.7; HTML reference cards - L15.4
- **Notes of 2026-12-01 (user)**, moved to research and scheduled in FEATURES: security beyond memory safety - R13
  (`files/Research/Security/`; capability permissions - annotations and permission blocks, both - R13.2); Goose explained - R11.11; a Data Stack
  for graphs and hash tables - R11.12; four less common languages - R9.5; Mini-C, compiler libraries, TinyCC and small
  compilers - R12.3-R12.5 (`files/Research/Compiler/MiniC/`, links restored); each language's quirks in
  `Lang.<language>.Fusion` - 49.10
- **Notes of 2026-12-05 (user)**, moved to research and scheduled in FEATURES: seven free tools, the Compiler Explorer
  view (Fusion -> C -> assembly) - R12.6 (`files/Research/Tools/`); three languages for 2030 - R9.6; VMs, Docker, a
  small OS and security - R13.5 (untrusted input in the types), R13.6 (a security report), R14 (a Fusion OS)
  (`files/Research/Security/VM_Docker_OS_security.md`)
- **Notes of 2026-12-07 (user)**: post-quantum cryptography and crypto agility (a video) - R13.7
  (`files/Research/Security/Post_quantum_crypto_agility.md`); several return values - separate variables or a struct
  made in the signature - Q.136 (L5.4, L6.7, L8.10)
- **Notes of 2026-12-08 (user)**: a truth table of every data structure, a Data Stack configuration for each - R11.16
  (`files/Research/Memory/FSMA/DataStructures/FSMA_Data_Structure_Research.md`, ChatGPT's brief); Goose vs Rust vs C++
  (a video) - R11.11 (`FSMA/Goose_vs_Rust_vs_Cpp.md`); B-Tree slides for the user (git-ignored, link in Credits)
- **Notes of 2026-12-10 (user)**: Partitioned Resource Management - one resource split among worker services, an
  optional advanced service capability, not a default - R15 (`files/Research/Services/Partitioned_Resource_Management.md`);
  memory for a million tasks in 7 languages (a video) - crucial for services, threads and FSMA: Fusion small in memory,
  fast, a million tasks easily; study Tokio; a stripped-down program for performance-critical hot-path code, when
  the whole language isn't needed - R16 (R16.5)
  (`files/Research/Services/Million_tasks_memory.md`)
- **Notes of 2026-12-12 (user)**: The 5 Levels of C++ (a video) - why Fusion must be simple to use - R9.7
  (`files/Research/Languages/Five_levels_of_Cpp.md`); Learn C before it's too late (a video) - close to the hardware, a
  string a struct that knows its size, never a terminator to scan for - R9.8 (`files/Research/Strings/Learn_C_before_too_late.md`);
  strings by the size of their length (byte / int / long) - ideas only, `files/Strings.md` Ideas (D.286)
- **Notes of 2026-12-13 (user)**: Code Archaeology's encyclopedia of languages - R9.13; the Chemistry Development Kit
  (cdk.github.io) for a chemistry DSL - R17.7; Gemini's six layers of a language's ecosystem (tools, libraries, people,
  law) - R18 (`files/Research/Ecosystem/Ecosystem_review.md`, the SVG beside it)
- **Notes of 2026-12-15 (user)**: an `NN.S` like `NN.T` - every task updates a Fusion skill that teaches exactly how
  Fusion works (one file or several, designed later) - Task 74; OOP, ECS and DOD - Fusion supports all three ways -
  R19 (`files/Research/Paradigms/`, ChatGPT's chat and brief, Claude's `Review.md`); one record in many layouts - the
  user's 4 x 1000 in one allocation, a record read by its index while SIMD runs along a row; the physical layout may be
  fixed on purpose for high-performance code; any struct, particles only the example - R11.19
  (`files/Research/Memory/FSMA/DataStructures/Fusion_FSMA_Unified_Particle_Storage_AoS_SoA_AoSoA.md`)
- **Notes of 2026-12-20 (user)**: for HIDL - Tiny Tapeout (a small real chip on a shared shuttle; its HDL guides) so
  the user learns how chips are made, and a Linear Distributed Processor Module proposal (an upright CPU with
  spread-out cores, Gemini's picture) - R20, 41.12 (`files/Research/Hardware/`); the aim: Fusion and HIDL cater for
  our own hardware with instructions other than a PC's - HIDL describes it, Fusion produces its code (R20.6, 41.13);
  Rattle, Anthropic's verified systems language (github.com/anthropics/rattle) - reviewed, R21
  (`files/Research/Languages/Rattle/Review.md`)
- **Notes of 2026-12-21 (user)**: Rattle vs Rust (a video) - reviewed in R21 (`files/Research/Languages/Rattle/Rattle_vs_Rust.md`,
  Review.md section 9): the signature is the contract (D.016) - a value's condition could sit in the signature
  (L5.11); index loops - the length is stored and read once, every index checked
- **Notes of 2026-12-24 (user)**, all reviewed: HIDL stores instruction sets (yes - as data the compiler reads, so
  Fusion can produce code for any future device) - 41.14, R20.7-R20.8 (files/Research/Hardware/HIDL_Instruction_Sets.md);
  Intel's Software Developer's Manuals - their terms checked (section 7 there), the PDFs kept for the user, git-ignored
  (files/Research/Hardware/Intel_SDM/); configuring a CPU (O / X), for HIDL but more advanced - research only, R20.9
  (files/Research/Hardware/Review.md); the C++ Alliance video and ChatGPT's tooling proposal - how Fusion's console
  does better than C++ - R22 (files/Research/Ecosystem/Tooling_review.md); the DSL scaffolding review - Task 72.16;
  a GUI framework for later, HTML / CSS the default, code-built UI also if a developer wants it, with the layers picture
  - R23 (files/Research/GUI/); AI capability and restraint - R24 (files/Research/AI/)
- **Note of 2026-12-30 (user)**: until the Fusion compiler written in Fusion takes over, Fusion works within the
  limits of Python and C (and GCC) - the Python compiler and the C it writes are the platform; a limit of theirs is
  met with a clear error and a follow-up task (as 35.19, 35.20), not worked around at any cost (HP.10)
