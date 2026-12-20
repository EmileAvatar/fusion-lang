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
