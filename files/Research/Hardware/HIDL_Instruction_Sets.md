# HIDL and instruction sets - should HIDL store them? (2026-12-25)

Research **R20.7-R20.9**, Task **41.14** (files/FEATURES.md). The user's note of 2026-12-24: "will HIDL also store
instruction sets? I think we should - let's go into more detail" - so that Fusion can produce code for any future
device, even one whose instructions differ from a PC's. With it: Intel's Software Developer's Manuals (the PDFs in
`Intel_SDM/`, kept for the user only - [section 7](#intel-terms)) and the configurable-CPU proposal
([Fusion_Configurable_Execution_Architecture_Research.md](Fusion_Configurable_Execution_Architecture_Research.md),
reviewed in [Review.md](Review.md)).

Nothing here is decided: HIDL's grammar is settled when Task 41 starts (41.1, D.161). The sketches show the idea only.

Contents:
- [1. The answer: yes - as data the compiler reads](#answer)
- [2. Three levels of description](#levels)
- [3. What an instruction set description holds](#holds)
- [4. A sketch - a tiny 8-bit processor](#sketch)
- [5. How Fusion would use it - three stages](#stages)
- [6. Formats to study (not to copy)](#formats)
- [7. Intel's manuals - what their terms allow](#intel-terms)
- [8. Scheduled](#scheduled)

<a id="answer"></a>
## 1. The answer: yes - as data the compiler reads

- **An instruction set is a description, not code:** its registers, its instructions, how each is encoded in bits and
  what each does. Compilers already work this way - LLVM reads `.td` files (TableGen), GCC reads machine
  descriptions (`.md`) - so a new processor needs a new description, not a new compiler
- **HIDL is the right home:** it already describes the hardware a program talks to (ports, registers, memory maps -
  Task 41); a processor's own instructions are one more thing the hardware offers
- **One description, many uses:** the compiler picks instructions from it, the assembler encodes them, a simulator
  runs them (41.8), tests check each instruction against its meaning, and the documentation is written from it
- **The meaning written once:** each instruction's effect written in a small, exact language (a subset of Fusion) -
  so the compiler can match Fusion code to it, and the simulator can run it, from the same text
- **Fusion code doesn't change:** `int c = a * b` stays as it is; the target's description decides whether that is one
  `mul` instruction or a short routine (a "fallback", as the configurable-CPU proposal calls it)

<a id="levels"></a>
## 2. Three levels of description

| Level | What it says | Who needs it | Example |
|---|---|---|---|
| 1. The instruction set (ISA) | registers, instructions, encodings, meaning, memory model, the calling convention | every target - without it no code | `add rd, rs`: bits `0001 ddd sss ...`, `rd = rd + rs`, sets Z and C |
| 2. The microarchitecture | how fast each instruction is on one model: latency, units, pipelines | choosing between two ways and ordering them - optional, per chip model | `mul`: 3 cycles; one multiplier |
| 3. The configurable part | operations that can be configured, then run many times (the proposal's O / X) | only hardware that has it - research | configure `Multiply8`, then run it 100 times |

- Level 1 is the contract and never changes for a chip; level 2 differs between models of the same instruction set
  (as Intel's processors differ while running the same x86); level 3 is the configurable-CPU proposal's idea
- Keep them in separate parts of a description, so level 1 can be written first and alone

<a id="holds"></a>
## 3. What an instruction set description holds

The shape is taken from how real manuals describe instructions - Intel's SDM Volume 2 gives each instruction an opcode
table, the operands' encoding, a description, an "Operation" in pseudo-code, the flags it changes and the exceptions
it can raise; RISC-V's specification and ARM's do the same.

| Part | What it holds |
|---|---|
| The machine | word size, address size, byte order (little / big endian), alignment rules |
| Registers | names, widths, classes (general, float, vector), special ones (program counter, stack pointer, flags), which a call must keep |
| Formats | the bit layouts instructions share (fields: opcode, registers, an immediate value) |
| Instructions | name, format, the fixed bits, the operands, the meaning, the flags changed, whether privileged, which extension it needs |
| Extensions | optional groups (RISC-V's M for multiply, x86's AVX2) - a target says which it has; code may check at run time |
| Memory | the memory map (RAM, flash, devices), what one access may be (sizes, alignment), the memory order between cores |
| The calling convention (ABI) | which registers carry arguments and results, the stack layout - so Fusion's code and C's agree (R12) |
| Exceptions and interrupts | what each is, where the processor goes, what it saves |
| Timing (level 2) | latency and throughput per instruction, per chip model |

<a id="sketch"></a>
## 4. A sketch - a tiny 8-bit processor

Illustrative only - the grammar is 41.1's to decide. A processor like the one R20.6 plans for a Tiny Tapeout tile:

```text
processor Tiny8
    word 8 bits, address 16 bits, little endian

    registers
        r0 .. r7 : 8 bits                  // general
        pc : 16 bits                       // program counter
        flags : Z, C                       // one bit each

    format R : opcode(4) rd(3) rs(3) unused(6)     // a 16-bit instruction
    format I : opcode(4) rd(3) value(8) unused(1)

    instruction add rd, rs : R, opcode = 0b0001
        rd = rd + rs
        Z = rd == 0
        C = carry

    instruction load rd, value : I, opcode = 0b0010
        rd = value

    extension Multiply                     // a chip may leave the multiplier out
    instruction mul rd, rs : R, opcode = 0b0101, needs Multiply
        rd = low(rd * rs)
        timing 3 cycles                    // level 2

    calls
        arguments r1 .. r4, result r0, keep r5 .. r7
```

With this one file the compiler knows how to turn `a + b` into `add`, the assembler how to write `add r1, r2` as bits,
and a simulator what the chip does with them. A chip built without the multiplier says so, and `a * b` becomes a
shift-and-add routine - the Fusion code is the same.

<a id="stages"></a>
## 5. How Fusion would use it - three stages

Today Fusion writes C and GCC makes the machine code, and GCC already knows x86, ARM, RISC-V and AVR - so for those
chips Fusion needs no instruction descriptions of its own. The need comes in stages:

1. **Custom instructions on a known processor (soonest, with the C backend):** a RISC-V chip with an instruction of
   its own. HIDL describes it; Fusion turns it into a function (41.13) whose C body is one line of inline assembly -
   the GNU assembler's `.insn` directive writes an instruction it doesn't know from its fields. No GCC change needed
2. **A processor GCC doesn't know (our own hardware - R20.6):** Fusion's own backend from the IR (Task 40): it picks
   instructions by matching the IR against each instruction's meaning, gives values registers, and encodes them -
   all read from the description. A tiny processor first (Tiny8 above), so the backend stays small
3. **Speed and configurable hardware (research):** the timing level (2) used to choose the faster way and to order
   instructions; then the configurable part (3) - operations configured once and run many times, the batching the
   proposal describes

- x86 stays with GCC: it has thousands of instructions with variable-length encodings - describing it by hand is not
  worth doing; if a native x86 backend ever comes (Task 40), a subset from a machine-readable source (section 6)
- A check stage 1 already gives: each instruction run in the simulator against its meaning - the same tests on the
  real chip later (R20.2's cocotb-style tests)

<a id="formats"></a>
## 6. Formats to study (not to copy)

How others write instruction sets down - to learn from, each licence checked before anything is used:

- **LLVM TableGen** (`.td` files) - registers, instruction patterns and encodings for every LLVM target
- **GCC machine descriptions** (`.md` files) - patterns matching GCC's IR to instructions
- **Sail** - a language for an instruction set's exact meaning; the official RISC-V model, also used for ARM - the
  closest to "the meaning written once" (section 1)
- **riscv-opcodes** - RISC-V's encodings as plain data files, from which tools are generated
- **Intel XED** - Intel's x86 encoder / decoder; its data files hold x86's encodings in a machine-readable form (an
  open-source licence - to check) - the way to x86 data, rather than reading the PDF
- **uops.info** - measured latency and throughput of x86 instructions per processor - level 2 for x86
- **Ghidra's SLEIGH** and **QEMU's decodetree** - instruction sets described for a disassembler and an emulator
- **Rattle's x86 model** - a formal x86 description (R21.6)

<a id="intel-terms"></a>
## 7. Intel's manuals - what their terms allow

The two PDFs, moved to `files/Research/Hardware/Intel_SDM/`:

- `325462-093-sdm-vol-1-2abcd-3abcd-4.pdf` - all four volumes in one (5,364 pages, version 093, September 2026)
- `253665-sdm-vol-1.pdf` - Volume 1 alone (Basic Architecture, 500 pages) - **already inside the combined one**, so
  a second copy; kept, not deleted - the user's choice whether to keep both

What the terms say (read 2026-12-25):

- **The manual's own notice** (page 2 of each PDF) - the most specific word, and Intel's site terms defer to it
  (section 5.1: "unless otherwise specified in the Materials themselves"):
  - "No license ... to any intellectual property rights is granted by this document, with the sole exception that
    a) you may publish an unmodified copy and b) code included in this document is licensed subject to the Zero-Clause
    BSD open source license (0BSD)"
  - "You may create software implementations based on this document ... that are intended to execute on the Intel
    product(s) referenced in this document. No rights are granted to create modifications or derivatives of this
    document."
- **Intel's site terms** (intel.com/content/www/us/en/legal/terms-of-use.html, last modified 2024-06-21), section 8.1:
  documents "only for your informational and non-commercial personal use", "not ... copied or posted on any network
  computer"; other uses "require the express written permission of Intel"
- **The SDM page** (updated 2026-12-17) states no licence of its own - it links to the terms

What that means for us:

| Use | Allowed? |
|---|---|
| Keep and read the PDFs for the project's research | yes |
| Commit the unmodified PDFs to the public repository | the manual's notice allows publishing an unmodified copy - but the site terms are stricter, and 30 MB stays in git's history for good; **kept out of git for now** (`.gitignore`, as the B-Tree slides) - the user decides |
| Describe instructions in our own words in our documents | yes - facts about how a processor works, written by us, not copied text |
| Copy the manual's text or tables into our files | no - "no rights ... to create modifications or derivatives" |
| Use the code samples in it | yes - 0BSD |
| A Fusion backend that writes x86 code, built from what the manual says | yes - "software implementations ... intended to execute on the Intel product(s)" |
| Use it to design our own processor (a different instruction set) | not granted by the notice, which covers software for Intel's products; reading it to learn is fine - take ideas from open specifications (RISC-V) for our own designs |

- **A patent clause to know about:** using the manual "you agree to grant Intel a non-exclusive, royalty-free license
  to any patent claim thereafter drafted which includes subject matter disclosed herein". It matters only if the user
  ever patents a hardware idea (the LDPM module, a configurable CPU) - keep such work apart from the SDM, and ask a
  lawyer before filing anything
- Not legal advice: for anything beyond reading, Intel's copyright agent (copyrightagent@intel.com) is the way to ask

<a id="scheduled"></a>
## 8. Scheduled

- **41.14** HIDL describes instruction sets (the user, 2026-12-24) - levels 1-3 of section 2, the parts of section 3
- **R20.7** this file's design studied when Task 41 starts: the formats of section 6 compared; the meaning written in
  a subset of Fusion; a Tiny8-sized processor as the first sample
- **R20.8** custom instructions through the C backend - `.insn` inline assembly from a HIDL description (stage 1)
- **R20.9** the configurable-CPU proposal (research only - [Review.md](Review.md))
