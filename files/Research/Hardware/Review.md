# Review - the Linear Distributed Processor Module proposal (2026-12-20)

The proposal: [Linear_Distributed_Processor_Module_Proposal.md](Linear_Distributed_Processor_Module_Proposal.md)
(revision 0.2, 2026-12-20) and Gemini's picture of it, [LDPM_Unrolled_CPU_Gemini.jpeg](LDPM_Unrolled_CPU_Gemini.jpeg) -
brought by the user for HIDL (Task 41). Input, not a decision (CLAUDE.md Rule 3c). Tiny Tapeout, which it points to,
has notes of its own: [TinyTapeout.md](TinyTapeout.md).

#### What it is
- A CPU "unrolled" along an upright module shaped like a RAM stick: worker cores spread out with space between them,
  a heatsink along the CPU side, a long interconnect, a separate memory controller, RAM on the rear
- One coordinator gives out work and watches power and heat - never in the path of each instruction
- An early hypothesis, and the proposal says so: spreading the cores lowers heat per mm², not the heat in total;
  longer wires cost time, power and signal quality - measure before believing it
- Its route: simulate, then an FPGA with two workers, then a thermal study - silicon last

#### Where it differs from the picture
- **The heatsink is in the wrong place in the picture (the user, 2026-12-20):** Gemini drew it on top of the module,
  along its upper edge; the intended design has it on the back, over the side where the unrolled CPU sits, so the
  cores' heat goes straight into the fins (the proposal's section 2, "corrected" - the proposal is the later word).
  Read the picture for the layout of the parts, not for where the cooling goes
- The picture shows one core's parts (ALU, FPU, registers, caches) spread along the stick; the proposal spreads
  whole worker cores - a different idea: the cache and registers must stay close to their core

#### What it means for Fusion
- **Fusion's services fit its model** - a coordinator handing out work to workers that run on their own, each with
  its own memory, reporting back: Task 42's services and R15's Partitioned Resource Management, on hardware
- **Memory options are FSMA's** - shared RAM, local memory per worker, or both (section 4) is the question of R11's
  Data Stacks per service, and NUMA (local faster than remote) the case R16 meets with a million tasks
- **HIDL** - the hardware described here (ports, buses, clocks, a coordinator's state machine) is what HIDL would
  describe; its tool chain (section 11) is the one in TinyTapeout.md section 2
- **Not for Fusion to build** - the module, its cooling and its connector are hardware engineering; Fusion's part
  is the language that describes and programs such hardware

#### Scheduled (FEATURES R20)
- R20.1 the learning path (TinyTapeout.md section 5); R20.2 the HDL ideas for HIDL (section 4); R20.3 how other
  languages generate Verilog (Chisel, Amaranth, SpinalHDL, Clash); R20.4 whether HIDL ever describes the hardware
  itself; R20.5 this proposal as a sample - its two-worker prototype in a simulator, once HIDL can describe it

---

# Review - the Configurable Execution Architecture proposal (2026-12-25)

The proposal: [Fusion_Configurable_Execution_Architecture_Research.md](Fusion_Configurable_Execution_Architecture_Research.md)
(brought by the user, 2026-12-24) - a CPU whose complex operations run on circuits that can be configured. Also for
HIDL, but more advanced: **research, not implementation, for now** (the user). Input, not a decision (Rule 3c). Its
companion, on HIDL describing instruction sets: [HIDL_Instruction_Sets.md](HIDL_Instruction_Sets.md).

#### What it is
- Three designs: **A** a normal CPU plus an optional configurable unit (recommended), **B** much of the CPU built
  from configurable logic (as an FPGA), **C** circuits changed while the program runs
- **O / X** - configure a circuit once (O), then run it many times (X): `O X X X X X` instead of `O X O X O X`, since
  configuring costs time (its section 12: 100 cycles to configure, 3 per multiply - worth it from about 6 operations)
- **The meaning stays fixed, the way it is done varies:** `Multiply` always means the same; a fixed multiplier, a
  configured circuit or a software routine does it, chosen by target
- An operation registry and target profiles: which operations each target has and how (its sections 9-10)

#### What is right, and fits Fusion
- **Fixed meaning, swappable implementation** - Fusion's own rule: program to an interface (CLAUDE.md), features as
  settings with a safe default; here the "interface" is an operation and the target a setting
- **A software fallback always** - the same as Tiny8's `mul` without its multiplier (HIDL_Instruction_Sets.md section 4)
- **The operation definition** (its section 9: inputs, outputs, meaning, width, signedness, latency, fallback) is
  level 2 and 3 of an instruction set description - one format, not two
- **Grouping only where it doesn't change behaviour** (its section 19) - the same rule an optimiser keeps (Task 40)
- **Its own caution is good:** one instruction is not one cycle; configured logic is slower than fixed logic; Tiny
  Tapeout makes fixed chips, so on it O only selects between built circuits (its section 14)

#### Where it needs care
- **"Fusion-8 / TinyTapeout CPU"** - not a plan yet: R20.6 plans a tiny CPU on a tile as a first target, and R20.1
  the user's learning path comes first
- **O / X in the language** - a configured circuit held for a batch is a resource with a state, which in Fusion is a
  service (Task 42): configuring is setting it up, each X a call - no new syntax needed to start
- **The compiler choosing hardware** (its section 11) needs the IR and a cost model (Task 40, level 2) - long after
  self-hosting
- **The Intel SDM in its reference table** is for ordinary x86, not configurable logic - kept for the instruction-set
  side (HIDL_Instruction_Sets.md section 7)

#### Scheduled (FEATURES R20.9)
- Research only: read with R20.1's path (FPGA basics, Yosys, Verilator); its phases 1-3 (a small CPU, a multiplier,
  select-then-execute) are the same steps as R20.6's tiny CPU - revisit when HIDL can describe that CPU (41.14)
