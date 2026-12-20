# Tiny Tapeout - making a real chip, and what HIDL can learn from it (2026-12-20)

Notes for the user (to learn how chips are made - HIDL, Task 41, will need it) and for HIDL's design. Written in our
own words from Tiny Tapeout's pages - their text is not copied (its licence isn't stated); the links are the source.

- Tiny Tapeout - <https://tinytapeout.com/> (FAQ <https://tinytapeout.com/faq/>)
- Working with HDLs - <https://tinytapeout.com/hdl/> - five guides: [Important!](https://tinytapeout.com/hdl/important/),
  [FPGA to ASIC](https://tinytapeout.com/hdl/fpga_vs_asic/), [HDL resources](https://tinytapeout.com/hdl/resources/),
  [HDL templates](https://tinytapeout.com/hdl/templates/), [Testing your design](https://tinytapeout.com/hdl/testing/)
- Found through the LDPM proposal ([Linear_Distributed_Processor_Module_Proposal.md](Linear_Distributed_Processor_Module_Proposal.md),
  section 11 stage 5), which calls it "a learning and experimentation route"

**Contents**
- [1. What Tiny Tapeout is](#1-what-tiny-tapeout-is)
- [2. How a chip is made - the steps, in plain words](#2-how-a-chip-is-made---the-steps-in-plain-words)
- [3. What the HDL guides say](#3-what-the-hdl-guides-say)
- [4. What HIDL can take from it](#4-what-hidl-can-take-from-it)
- [5. A learning path](#5-a-learning-path)
- [6. Fusion on custom hardware - the user's aim](#6-fusion-on-custom-hardware---the-users-aim)

---

#### 1. What Tiny Tapeout is
- A shared chip: many people's small designs are put side by side on one piece of silicon and manufactured together
  (a "shuttle") - so one small design costs a little, not the price of a whole chip run
- Each design gets a small tile and a fixed set of pins (below); the chip comes back on a board that selects one
  design at a time
- Shuttles on several open processes - IHP, SkyWater (SKY130) and GlobalFoundries (GF) - each with its own template
- Designs are written in Verilog (or drawn in Wokwi, a browser circuit editor); Chisel has a community template
- The design is built by GitHub Actions - the same flow the factory files come from, so a green build is a design
  that can be made
- Realistic first chips: a counter, a small ALU, a controller, a bus interface - not a desktop CPU (the proposal's
  own warning)

#### 2. How a chip is made - the steps, in plain words
A chip is logic gates (AND, OR, NOT) and flip-flops (a "flop" - one bit of memory that changes only on a clock tick),
wired together. The steps from an idea to silicon:

| Step | What happens | Its software equivalent |
|---|---|---|
| RTL in an HDL | the design written in Verilog: registers and the logic between them, clock by clock | source code |
| Simulation | a simulator (Icarus Verilog, Verilator) runs the design; a testbench checks its outputs | running the unit tests |
| Synthesis (Yosys) | the HDL turned into a netlist - standard cells (gates, flops) from the process's library | compiling to machine code |
| Gate-level test | the same tests run on the netlist - catches what synthesis changed | testing the release build |
| Place and route (OpenLane / LibreLane, OpenROAD) | each cell given a place on the silicon, the wires routed, the clock tree built, timing checked | linking, with the layout fixed |
| GDS | the final layout file - the shapes on each layer of the chip | the executable |
| Tapeout | the GDS sent to the factory; on a shuttle, together with everyone else's | the release |

Words that come up:
- **HDL** - Hardware Description Language (Verilog, VHDL, SystemVerilog, Chisel): describes hardware, it doesn't run
  step by step - every line is wires and gates working at once
- **RTL** - Register-Transfer Level: the usual way to write an HDL - what moves between registers on each clock
- **FPGA** - a chip that can be rewired by loading a design: a design tested on one before it is made for real
- **ASIC** - a chip made for one design; can't be changed once made
- **PDK** - Process Design Kit: a factory's rules and cell library (SkyWater's is open)
- **Standard cell** - one ready-made gate or flop in the PDK (`sky130_fd_sc_hd__and4_1` is a 4-input AND)

#### 3. What the HDL guides say
- **Important!**
  - The top module's name must be unique - include your GitHub name (`tt_um_<name>_<project>`), as every design
    shares one chip
  - Every design has exactly the same ports: `ui_in[7:0]` (inputs), `uo_out[7:0]` (outputs), `uio_in` /
    `uio_out` / `uio_oe[7:0]` (8 pins that can be either - `uio_oe` 1 makes one an output), `ena` (the design
    selected), `clk`, `rst_n` (reset, active low)
  - Don't change the build's settings (config.tcl) unless you know why - they are tuned for the process
  - Synthesis removes logic nothing uses: a 32-bit register of which 2 bits are read becomes 2 bits; a CPU with
    one output bit keeps only what feeds that bit. A cell count far below what was expected means logic was lost
  - Read the synthesis warnings: several drivers on one wire, wires not connected, outputs never driven, loops of
    logic with no flop in them
- **FPGA to ASIC**
  - No initial values on an ASIC: a flop starts at a random value when powered - only an explicit reset sets it
  - On an FPGA flops are free; on an ASIC they are the costly cells - use more logic between fewer flops
  - Test at gate level too (below)
- **HDL resources** - learning Verilog: 8bitworkshop's Verilog explorer in the browser, the WTFpga workshop,
  Obijuan's Verilog tutorial, a Verilog cheat sheet; tools: the OSS CAD Suite (every open tool in one download),
  cocotb (tests written in Python)
- **HDL templates** - a GitHub template per shuttle (IHP, SKY, GF) - which files make the design (`info.yaml`) and
  a test run on every push; a Chisel template from the community
- **Testing your design**
  - Tests in cocotb (Python) against a Verilog testbench `tb.v`: start the clock, enable, reset, set the inputs (20
    and 30), wait, check the output (50) - run by a Makefile, on the PC or in GitHub Actions
  - The run writes a waveform (`tb.vcd`), viewed in GTKWave - every signal over time
  - Gate-level testing: the same tests on the netlist after synthesis - the standard cells, with power pins; run
    automatically by the build

#### 4. What HIDL can take from it
Ideas only - HIDL's design is Task 41; nothing here is decided (D.161).
- **A fixed port block** - Tiny Tapeout's eight-port module is the "DUT block" idea from Maia (41.10): a named
  hardware boundary with widths, a clock and a reset. HIDL could describe it once and check every use
- **Widths in the type** - `[7:0]` is an 8-bit value; HIDL needs bit widths and slices (Maia's list, CLAUDE.md
  notes) - with the small targets of 41.11
- **No value before reset** - an ASIC flop holds garbage until reset; HIDL could make "reset before use" a
  compile-time rule - in the spirit of Fusion's null rules and its static set-up order (D.042)
- **Logic nobody reads is removed** - as Fusion warns about an unused variable, HIDL could warn before synthesis does
  it silently (Fusion's "no silent changes")
- **The synthesis warnings as compile errors** - several drivers, an undriven output, a loop with no flop - each a
  clear Fusion error with a fix line (SET.009)
- **Tests as cocotb does them** - clock, reset, drive inputs, expect outputs: Maia's drive / expect vectors (41.10)
  written as Fusion tests; the waveform the debugging view
- **Generating Verilog** - HIDL to Verilog (as Fusion to C) would let a Fusion developer reach Tiny Tapeout's flow
  unchanged; Chisel (Scala that writes Verilog) is the model, and Amaranth (Python) another - R20.3
- **Two worlds kept apart** - HIDL now describes hardware a program talks to (registers, pins, peripherals - 41.1);
  describing the hardware itself (an HDL) is a larger, later step - R20.4 asks whether Fusion should

#### 5. A learning path
1. How logic works: gates, flops, a clock - 8bitworkshop's Verilog explorer (in the browser, nothing to install)
2. Verilog by exercises - HDLBits (<https://hdlbits.01xz.net/>, the proposal's section 12)
3. A CPU you can watch - Ripes (<https://ripes.dk/>): a RISC-V pipeline, registers and caches, step by step
4. The tools on the PC - the OSS CAD Suite: Icarus Verilog / Verilator, cocotb, GTKWave
5. A Tiny Tapeout template - fork it, change the adder, see the tests and the GDS build go green
6. A small design of our own - a counter or an ALU - then the LDPM proposal's two-worker prototype, in simulation

#### 6. Fusion on custom hardware - the user's aim
The user (2026-12-20): when we make our own hardware - a chip, a board - with instructions other than a normal PC's,
Fusion and HIDL must understand that hardware and produce the code that runs on it, so a program runs as normal.

**Three layers, each made separately:**

| Layer | What it is | Made with | Example |
|---|---|---|---|
| The chip | the silicon: a processor's logic, its instruction set | an HDL (Verilog) -> synthesis -> GDS -> a factory | Tiny Tapeout - one small design on a shared chip |
| The board | the printed circuit board: the chip, power, pins, memory, connectors | a PCB editor (KiCad) -> a board maker | an Arduino, a Raspberry Pi, our own |
| The software | the program, as the instructions that chip understands | a compiler and assembler for that instruction set | Fusion -> C -> GCC for x86-64 today |

Tiny Tapeout is the first layer only - it makes the chip, not the board (it comes back on Tiny Tapeout's own demo
board). A board of our own may carry a standard chip (an ESP32, a RISC-V microcontroller) or one of ours.

**What Fusion would need for a processor of its own:**
- **HIDL describes the hardware** - its instruction set (each instruction, its encoding), its registers, its memory
  map (where RAM and each device sit), its pins and clocks (41)
- **A compiler backend for that instruction set** - choosing the instructions for each operation, giving values to
  registers, the calling convention, then the machine code (an assembler). Today Fusion writes C and GCC makes the
  machine code, so a new processor needs a C compiler for it - or Fusion's own backend, from the IR layer (40.1):
  the IR is the same for every target, only the last step changes
- **The run-time on bare metal** - no OS: start-up code, memory set up by hand, the `[stdlib] layer` core / alloc
  (D.118)

**The practical route - RISC-V first:**
- RISC-V is an open instruction set anyone may build (the proposal's section 11 suggests it for a first CPU); GCC and
  LLVM already produce code for it, so Fusion -> C -> GCC works on it unchanged
- RISC-V leaves room for custom instructions of our own; Fusion then only adds those (as functions the compiler turns
  into the one instruction - "intrinsics"), described in HIDL
- A wholly new instruction set means writing the whole backend (and an assembler) - the larger route, after Task 40
- A Tiny Tapeout tile is small (a few thousand gates); a tiny CPU with its own instructions fits - a good first
  target for a Fusion backend written from a HIDL description, before anything larger
