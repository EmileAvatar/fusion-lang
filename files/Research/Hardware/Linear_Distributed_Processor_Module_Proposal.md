# Research Proposal: Linear Distributed Processor Module

## An upright, bus-oriented CPU and memory architecture with side-mounted air cooling

**Document type:** Concept research and engineering proposal\
**Status:** Early-stage hypothesis; not a validated processor design\
**Working name:** Linear Distributed Processor Module (LDPM)\
**Revision:** 0.2 --- 20 December 2026

------------------------------------------------------------------------

## 1. Executive summary

This proposal explores an alternative physical and logical organisation
for a general-purpose processor.

Instead of placing most processing logic in one densely packed, roughly
square CPU die/package, the proposed design distributes multiple
processing units along an elongated upright module. The module resembles
a memory stick in its physical orientation and motherboard connection,
but it is not intended to be an ordinary RAM module.

The central ideas are:

-   **Linear distribution:** processing units are placed along the
    length of the module rather than concentrated in one small region.
-   **Deliberate spacing:** processing blocks are separated by physical
    whitespace to reduce local power density and provide room for
    thermal structures.
-   **Side-mounted cooling:** the heatsink is attached to the same
    face/side as the CPU processing units, not only to the top edge.
    Ordinary forced-air case cooling is the initial cooling assumption.
-   **Interconnect fabric:** a high-speed communication structure runs
    along the module and connects processing units, memory control, and
    I/O.
-   **Separate memory controller:** memory control is a distinct
    hardware block rather than a responsibility assigned to the
    coordinator core.
-   **Coordinator:** one management processor or control block allocates
    work and monitors resource limits. It should not sit in the path of
    every instruction.
-   **Memory choice remains open:** shared RAM, local memory per
    processing unit, or a hybrid design are all candidates.

The proposal is not claiming that a longer processor automatically runs
cooler or faster. Spreading components can reduce local heat flux and
make cooling surfaces easier to access, but it does not reduce the total
heat produced by a given workload. Longer wires, signal integrity, power
delivery, memory latency, package cost, and manufacturing yield may
offset the benefits.

The first goal should be a **simulatable architecture and FPGA
prototype**, not a custom silicon CPU. Thermal and electrical modelling
should decide whether the physical concept deserves a silicon
implementation.

------------------------------------------------------------------------

## 2. Corrected physical concept

### 2.1 Orientation

The module is installed upright, with its lower edge connected to a
motherboard or carrier-board connector. The CPU and memory are arranged
on the module itself.

The heatsink is positioned **along the CPU-facing side of the module**,
beside/over the processing blocks. It is not simply a heatsink placed
across the top edge. The cooling fins should be exposed to case airflow
so air can pass across them.

The RAM is placed on the rear/lower layer or another thermally suitable
region. The RAM should not be used as a heat-transfer path for the CPU.

### 2.2 Conceptual front view

``` text
                 AIRFLOW ACROSS CPU-SIDE FINS
             >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

       ┌────────────────────────────────────────┐
       │  SIDE-MOUNTED HEATSINK / COOLING FINS  │
       ├────────────────────────────────────────┤
       │                                        │
       │  COORDINATOR     WORKER 1    WORKER 2  │
       │   / CONTROL       CPU          CPU     │
       │                                        │
       │      WORKER 3       WORKER 4           │
       │        CPU            CPU              │
       │                                        │
       ├────────────────────────────────────────┤
       │       LONGITUDINAL INTERCONNECT         │
       │   (fabric / links / routing channels)  │
       ├────────────────────────────────────────┤
       │       MEMORY CONTROLLER / PHY           │
       ├────────────────────────────────────────┤
       │          RAM BANK(S), REAR              │
       │                                        │
       ├────────────────────────────────────────┤
       │       POWER + MOTHERBOARD CONNECTOR     │
       └────────────────────────────────────────┘
```

This is a logical illustration, not a final PCB stack-up. Actual
placement will depend on component package sizes, routing, cooling
contact, power distribution, and mechanical constraints.

### 2.3 Conceptual side cross-section

``` text
       CPU-FACING / COOLED SIDE              REAR SIDE
       ┌─────────────────────┐
AIR -->│ FINS / HEATSINK     │
       ├─────────────────────┤
       │ Thermal interface   │
       ├─────────────────────┤
       │ CPU / CHIPLET       │
       │                     │
       │ PCB / SUBSTRATE     │
       │                     │
       │ High-speed routing  │
       │                     │
       │ RAM package(s)      │
       └─────────────────────┘
```

A real implementation may use a multilayer substrate, separate chiplets,
a carrier board, or a combination. The illustration deliberately avoids
implying that CPU and RAM must be stacked directly on top of one
another.

### 2.4 Spacing concept

``` text
Densely packed placement:
[XXXX][XXXX][XXXX][XXXX]

Proposed lower-density placement:
[XXXX]   [XXXX]   [XXXX]   [XXXX]
```

The relevant physical-design terms include:

-   **Floorplanning:** deciding where major blocks are placed.
-   **Placement density / utilization:** how much of the available die
    area is occupied by cells.
-   **Whitespace:** deliberately unused area between blocks.
-   **Thermal-aware floorplanning:** placing blocks while considering
    heat generation and heat removal.
-   **Thermal spreading:** moving heat from a local hot region across a
    larger heat-spreading structure.
-   **Thermal isolation:** limiting unwanted heat transfer between
    components.

The working phrase for this proposal is **thermally aware low-density
placement**. It is a design strategy, not a standard CPU architecture
name.

------------------------------------------------------------------------

## 3. Proposed architecture

### 3.1 Functional blocks

1.  **Coordinator / management unit**
    -   Assigns tasks or task groups to worker units.
    -   Tracks availability, queue depth, and reported resource status.
    -   Applies power and thermal policies.
    -   Handles recovery, reset, and fault reporting.
    -   Must not dispatch or approve every individual instruction; that
        would create a central bottleneck.
2.  **Worker processing units**
    -   Independent CPU cores or processing tiles.
    -   Each has its own registers, execution pipeline, and local L1
        cache.
    -   May have private L2 cache or share a larger cache, depending on
        the design.
    -   Execute assigned tasks independently.
    -   Report status and request memory/interconnect service.
3.  **Memory controller**
    -   A distinct hardware block responsible for memory transactions.
    -   Schedules reads and writes, manages timing, refresh (for DRAM),
        and memory-channel use.
    -   Connects the processor fabric to the memory interface.
    -   Includes or connects to the required physical memory interface
        (PHY).
    -   Can be integrated on the module while remaining logically
        separate from the coordinator.
4.  **RAM**
    -   Candidate A: one shared memory pool.
    -   Candidate B: local memory associated with each worker.
    -   Candidate C: hybrid local memory plus shared memory.
    -   The architecture should initially support one clear memory model
        before adding more complexity.
5.  **Interconnect fabric**
    -   Connects workers, coordinator, memory controller, and I/O.
    -   Carries commands, addresses, data, acknowledgements, and status.
    -   Should support multiple simultaneous transfers where practical.
    -   Needs arbitration, flow control, error handling, and defined
        ordering rules.
6.  **Power and thermal management**
    -   Monitors temperature and power at appropriate locations.
    -   Can reduce clock frequency, voltage, or workload allocation when
        required.
    -   Allows idle blocks to enter low-power states.
    -   Hardware-level emergency protection remains independent of the
        software scheduler.

### 3.2 Suggested logical topology

``` text
                   MANAGEMENT NETWORK
                ┌──────────────────────┐
                │ Coordinator / Control│
                └──────────┬───────────┘
                           │
       ┌───────────────────┴───────────────────┐
       │         HIGH-SPEED INTERCONNECT       │
       └───────┬──────────┬──────────┬─────────┘
               │          │          │
          ┌────▼───┐ ┌────▼───┐ ┌────▼───┐ ┌─────────┐
          │Worker 1│ │Worker 2│ │Worker 3│ │Worker 4 │
          │Core    │ │Core    │ │Core    │ │Core     │
          └────┬───┘ └────┬───┘ └────┬───┘ └────┬────┘
               └──────────┴──────────┴──────────┘
                              │
                    ┌─────────▼─────────┐
                    │ Memory Controller │
                    └─────────┬─────────┘
                              │
                    ┌─────────▼─────────┐
                    │ Shared / Hybrid RAM│
                    └───────────────────┘
```

This is a logical network. A physical implementation could use a ring,
mesh, crossbar, point-to-point links, or a hybrid. A simple shared bus
is easier to prototype but may become a bandwidth bottleneck as the
number of workers grows.

------------------------------------------------------------------------

## 4. Memory architecture options

The memory controller is separate from the coordinator. That is an
important separation of responsibilities, but it does not mean memory
access is free or independent of processor design. The controller, PHY,
routing, memory timing, caches, and coherence protocol all matter.

  ------------------------------------------------------------------------
  Option            Description        Advantages        Challenges
  ----------------- ------------------ ----------------- -----------------
  Shared RAM        All workers use    Simple            Contention,
                    one address space  programming       bandwidth limits,
                    and memory pool.   model; flexible   cache coherence.
                                       capacity.         

  Local RAM         Each worker has    Local bandwidth   Data movement;
                    its own local      and predictable   uneven memory
                    memory.            access.           use; programming
                                                         complexity.

  Hybrid            Local              Balances locality More complex
                    cache/scratchpad   and flexibility.  controller and
                    plus shared main                     software model.
                    memory.                              
  ------------------------------------------------------------------------

### Recommendation

Start with **shared memory** in the first functional prototype, using
private L1 caches if the selected CPU cores support them. Add local
scratchpad memories in a later experiment.

A future multi-node design could investigate NUMA-like behaviour: local
memory is faster to access than remote memory, while all processors can
still access a global address space. NUMA is an existing architecture
concept, not a new invention of this proposal.

### Important distinction: cache and RAM

Registers, L1/L2 caches, and main RAM serve different purposes. The
worker core still needs registers and usually a local cache close to its
execution logic. The separate memory controller manages
external/main-memory transactions; it does not replace registers or
caches.

------------------------------------------------------------------------

## 5. Coordinator design

The coordinator is a central design feature, but its responsibilities
need careful boundaries.

### It should manage

-   Work assignment and task queues.
-   Worker availability and health.
-   Workload balancing.
-   Thermal and power policy.
-   Interrupt and system-level coordination.
-   Recovery and fault reporting.
-   Optional monitoring counters.

### It should not manage

-   Every instruction issued by a worker.
-   Every register operation.
-   Every L1 cache lookup.
-   Every individual memory timing decision.
-   Every low-level bus signal in a serial, centralised way.

Those operations belong in the worker core, cache controller, memory
controller, and interconnect hardware.

### Coordinator bottleneck and failure

A single coordinator could become a bottleneck or a single point of
failure. Mitigations to investigate:

-   Workers continue executing already assigned tasks if the coordinator
    is busy.
-   Work is assigned in batches or time slices rather than instruction
    by instruction.
-   A small independent hardware safety controller can enforce emergency
    limits.
-   Watchdog and reset logic can recover from a coordinator failure.
-   A backup coordinator is a later option, but it introduces state
    replication and failover complexity.

A dedicated coordinator does not necessarily need to be a full
high-performance CPU core. It could be a small microcontroller-class
core or a finite-state control subsystem, depending on the scheduling
requirements.

------------------------------------------------------------------------

## 6. Cooling and thermal engineering

### 6.1 The hypothesis

The design hypothesis is that spreading processing blocks along an
elongated module, leaving more whitespace, and attaching a heatsink
along the CPU-facing side may:

-   Reduce local heat flux in the silicon/package region.
-   Reduce interaction between nearby hot spots.
-   Provide more accessible surface area for cooling.
-   Permit a conventional case fan to move air across the heatsink fins.
-   Allow different thermal zones for CPU and RAM.

These are hypotheses to measure, not guaranteed outcomes.

### 6.2 Heat is not eliminated by spacing

If four processing blocks each dissipate 25 W, the total remains 100 W
regardless of whether the blocks are close together or spread apart.

Spacing may reduce watts per unit area and improve the thermal path, but
the cooler must still remove the total heat. The critical measurements
are:

-   Total power (W).
-   Local power density (W/mm²).
-   Junction temperature (°C).
-   Thermal resistance (°C/W).
-   Heat-sink-to-air temperature difference.
-   Airflow rate and pressure drop.
-   Temperature differences between processing blocks.
-   Thermal coupling between CPU, RAM, and nearby components.

### 6.3 Side-mounted air cooling

The intended arrangement is a heatsink on the CPU side, with fins
exposed to ordinary forced airflow from a case fan. The design should
not assume that natural convection alone will be sufficient.

Key engineering questions:

-   Does the module fit within a practical motherboard and case
    envelope?
-   Can air pass through the fins without excessive restriction?
-   Does the heatsink contact each hot chiplet effectively?
-   Is heat from lower processing units carried too far before reaching
    the cooler?
-   Would a long heat spreader, heat pipe, or vapour chamber be needed?
-   Does the heatsink obstruct neighbouring RAM slots or expansion
    cards?
-   Can the module be securely retained against its weight and fan
    vibration?

A long heat spreader along the CPU side may help distribute heat to the
fin area. It must be modelled: a heat spreader can reduce hot spots, but
it can also conduct heat into neighbouring regions.

### 6.4 RAM cooling

RAM should have its own thermal assessment. The RAM should not be placed
in a way that requires CPU heat to pass through it to reach the
heatsink. The rear placement shown in the concept may help separate the
thermal zones, but actual temperatures depend on package layout,
airflow, PCB conduction, and memory power.

### 6.5 Thermal modelling

Before building hardware, create a simplified thermal model with:

-   A heat source for each worker.
-   A heat source for the coordinator.
-   RAM heat sources.
-   PCB/substrate thermal conductivity.
-   Heat-spreader thermal conductivity and thickness.
-   Heatsink geometry.
-   Ambient air temperature and airflow assumptions.

Compare at least three layouts: 1. Concentrated placement. 2. Linear
placement with CPU-side heatsink. 3. Linear placement with CPU-side
heatsink and a continuous heat spreader.

Compare steady-state temperature and transient warm-up under identical
total power. Use realistic power estimates only when available; label
assumptions clearly.

------------------------------------------------------------------------

## 7. Interconnect and physical communication

A long module makes communication distances important. A worker at one
end may be physically farther from the memory controller or another
worker than a nearby worker.

### Candidate topologies

  -----------------------------------------------------------------------
  Topology                Strength                Weakness
  ----------------------- ----------------------- -----------------------
  Shared bus              Simple, easy first      Contention as devices
                          prototype.              increase.

  Ring                    Simple point-to-point   Traffic may travel
                          links; orderly layout.  through multiple nodes.

  Mesh                    Multiple paths;         More routers, routing
                          scalable in two         logic, and design
                          dimensions.             complexity.

  Crossbar                Direct paths between    Area and wiring
                          many endpoints.         complexity can grow
                                                  quickly.

  Hierarchical fabric     Groups nearby workers,  More design and routing
                          then connects groups.   complexity.
  -----------------------------------------------------------------------

### Recommendation

Prototype a simple shared bus first to validate the worker and memory
interfaces. Then compare a ring or small mesh using traffic simulations.
Do not assume a long physical bus is automatically high-speed: wire
length, capacitance, signal integrity, clocking, and power all affect
achievable performance.

Potential research topic: **network-on-chip (NoC)** design.

------------------------------------------------------------------------

## 8. Power delivery and motherboard interface

The upright stick shape creates mechanical and electrical challenges
beyond ordinary CPU design.

Questions to answer:

-   What voltage rails do the worker cores, memory, and I/O require?
-   How much current must the connector deliver?
-   How many power and ground contacts are required?
-   Where are voltage regulators located: motherboard, module, or both?
-   How are clock and reset distributed?
-   How many high-speed signal pins are needed?
-   How are memory signals routed with acceptable timing and impedance?
-   How is the module retained mechanically?
-   How is cooling clearance maintained between adjacent modules?

A standard RAM connector should not be assumed to be electrically
suitable for a CPU module. A custom connector or carrier board may be
required. A DIMM-like shape is a mechanical inspiration, not a promise
of DIMM electrical compatibility.

------------------------------------------------------------------------

## 9. Main engineering risks

  -----------------------------------------------------------------------
  Risk                    Why it matters          Investigation
  ----------------------- ----------------------- -----------------------
  Long interconnects      Delay, power, signal    RTL-level traffic
                          integrity.              model, then physical
                                                  routing.

  Shared-bus contention   Workers compete for     Compare bus, ring, and
                          communication.          mesh.

  Coordinator bottleneck  Central task management Batch scheduling and
                          can limit scaling.      distributed execution.

  Memory bandwidth        Multiple workers may    Memory traffic
                          saturate RAM.           simulation and
                                                  bandwidth modelling.

  Cache coherence         Shared data can become  Choose a simple
                          inconsistent across     coherence or scratchpad
                          caches.                 model.

  Cooling effectiveness   Spacing does not        Thermal simulation and
                          guarantee lower         prototype measurement.
                          junction temperature.   

  Power delivery          Many blocks require     Power-distribution
                          stable power.           network analysis.

  Package/manufacturing   Larger or unusual       Chiplet/carrier-board
  yield                   substrates can cost     feasibility study.
                          more.                   

  Mechanical stability    Tall module and         Mechanical design and
                          heatsink may stress     vibration testing.
                          connector.              

  Software complexity     Parallel tasks and      Runtime and compiler
                          memory locality need    experiments.
                          support.                
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 10. Existing technologies and how they relate

These technologies are useful reference points. They are not identical
to the proposed LDPM.

### 10.1 Chiplets

Chiplets divide a processor into multiple dies or functional blocks
connected within a package. This is relevant to the proposed distributed
workers and separate memory/control blocks.

**Difference:** chiplets are commonly assembled in a compact package;
the LDPM proposes a longer upright physical arrangement and deliberate
spacing for cooling.

### 10.2 NUMA

Non-Uniform Memory Access systems have processors and memory organised
into nodes. Local memory can be faster to access than remote memory,
while processors may share a global address space.

**Relevance:** useful if the LDPM develops local memory regions or
multiple processor groups.

### 10.3 Network-on-Chip (NoC)

A NoC uses routers and links to move information between processing
blocks, memory controllers, and other components.

**Relevance:** a strong candidate for the longitudinal interconnect
instead of one heavily shared bus.

### 10.4 HBM and memory locality

High Bandwidth Memory places memory close to processing logic using
stacked dies and wide interfaces.

**Relevance:** shows the importance of memory bandwidth and physical
distance. It differs from the proposal because the LDPM is not
necessarily using stacked memory.

### 10.5 Thermal-aware floorplanning

Physical chip design tools place cells and blocks while considering
congestion, timing, power, and other constraints. Thermal-aware
placement adds temperature and heat-flow considerations.

**Relevance:** the proposed whitespace and distributed placement should
be evaluated as a floorplanning problem.

------------------------------------------------------------------------

## 11. How to create a CPU: practical development route

There are several meanings of "create my own CPU":

1.  Design an instruction set architecture (ISA).
2.  Write a CPU implementation in a hardware description language (HDL).
3.  Simulate and verify the CPU.
4.  Synthesize the design into logic gates.
5.  Implement it on an FPGA.
6.  Design a physical chip layout (ASIC).
7.  Have a semiconductor foundry manufacture the chip.
8.  Design the package, board, power, cooling, and software around it.

You do not need to do all of these at once.

### Stage 1 --- Learn and simulate

Start with a small RISC-V CPU or a simple educational processor.

-   **Ripes:** visual processor and assembly simulator. Useful for
    seeing pipelines, registers, caches, and instruction execution.
-   **HDLBits:** interactive Verilog exercises with automatic checking.
-   **Verilator:** fast Verilog/SystemVerilog simulation and linting.

At this stage, you are designing digital logic, not manufacturing
silicon.

### Stage 2 --- Write your own RTL

Use Verilog or SystemVerilog to describe:

-   A simple worker core.
-   A register file.
-   An ALU.
-   A control unit.
-   A basic pipeline.
-   A memory interface.
-   A simple interconnect.
-   A coordinator state machine.

For a first prototype, reuse a documented RISC-V core rather than
writing a complete instruction set and software ecosystem from scratch.
Then modify the surrounding architecture to test the LDPM concept.

### Stage 3 --- FPGA prototype

An FPGA is a reconfigurable chip. You can load your CPU design onto it
and test real hardware behaviour without manufacturing a custom
processor.

A useful progression:

-   Start with a small FPGA development board.
-   Run one worker core.
-   Add a second worker.
-   Add the coordinator.
-   Add the memory controller interface.
-   Measure throughput, resource use, and power where the board permits.
-   Test a bus, then a ring or mesh.

An FPGA does not reproduce the final ASIC's physical layout or thermal
behaviour. It validates logic and architecture, not the final cooling
claim.

### Stage 4 --- ASIC physical design

An ASIC is a custom manufactured chip. A typical digital design flow is:

``` text
Verilog / SystemVerilog RTL
          |
          v
     Simulation
          |
          v
       Synthesis
          |
          v
       Netlist
          |
          v
      Floorplanning
          |
          v
       Placement
          |
          v
    Clock-tree synthesis
          |
          v
        Routing
          |
          v
   Timing / physical checks
          |
          v
       GDSII layout
          |
          v
     Foundry tapeout
          |
          v
       Manufactured chip
```

Tools worth investigating:

-   **Yosys:** RTL synthesis.
-   **OpenROAD:** physical implementation, placement, routing, and
    design exploration.
-   **OpenROAD-flow-scripts:** a flow built around OpenROAD.
-   **LibreLane:** an open RTL-to-GDS flow to investigate for current
    projects.
-   **KLayout:** layout viewing and editing.
-   **Magic / Netgen:** tools used in some open ASIC flows for layout
    and verification.

Tool support depends on the selected process design kit (PDK), design
rules, and foundry process. A successful open-source flow does not
automatically mean every foundry will accept the output.

### Stage 5 --- Small silicon prototype

**Tiny Tapeout** provides a way to submit small digital designs to
shared manufacturing shuttles. It is a learning and experimentation
route, not a way to manufacture a full modern desktop CPU module in one
step.

A small controller, ALU, bus interface, or other digital block is a more
realistic first silicon project. Check the current process, design size,
shuttle schedule, pricing, and packaging before committing.

A full multi-core LDPM would require a much larger engineering and
manufacturing effort.

------------------------------------------------------------------------

## 12. Recommended tools and learning resources

  ---------------------------------------------------------------------------------------------------------------------------------------------------------------
  Resource                Purpose                 Link
  ----------------------- ----------------------- ---------------------------------------------------------------------------------------------------------------
  Ripes                   Visual CPU architecture https://ripes.dk/
                          simulator               

  HDLBits                 Learn and practise      https://hdlbits.01xz.net/
                          Verilog                 

  Verilator               Simulate and lint HDL   https://verilator.org/
                          designs                 

  Yosys                   Logic synthesis         https://yosyshq.net/yosys/

  OSS CAD Suite           Bundle of open          https://github.com/YosysHQ/oss-cad-suite-build
                          digital-design tools    

  OpenROAD                Physical design and     https://openroad.readthedocs.io/
                          implementation          

  OpenROAD-flow-scripts   RTL-to-GDS flow         https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts

  LibreLane               Open-source ASIC        https://librelane.readthedocs.io/
                          implementation flow     

  KLayout                 IC layout viewer/editor https://www.klayout.de/

  Tiny Tapeout            Small real-chip         https://tinytapeout.com/
                          experiments             

  Chipyard                RISC-V SoC design       https://chipyard.readthedocs.io/
                          framework               

  RISC-V specifications   Open ISA specifications https://docs.riscv.org/

  SkyWater PDK            Open process design kit https://github.com/google/skywater-pdk
                          resources               

  ACPI NUMA specification NUMA platform concepts  https://uefi.org/htmlspecs/ACPI_Spec_6_4_html/17_NUMA_Architecture_Platforms/NUMA_Architecture_Platforms.html

  Linux NUMA              Memory locality and     https://docs.kernel.org/mm/numa.html
  documentation           NUMA explanation        
  ---------------------------------------------------------------------------------------------------------------------------------------------------------------

**Note:** OpenLane's original repository states that it is in
maintenance mode and recommends its successor flow, LibreLane, for new
projects. Check current documentation before choosing a flow.

------------------------------------------------------------------------

## 13. Proposed research and prototype plan

### Phase 1 --- Define the architecture

Deliverables:

-   Freeze the initial module concept and orientation.
-   Define worker, coordinator, memory controller, and interconnect
    responsibilities.
-   Select a first memory model.
-   Define a small instruction set or select a RISC-V implementation.
-   Define measurable success criteria.

### Phase 2 --- Model the architecture

Build a software model before HDL implementation.

Test:

-   2, 4, 8, and 16 workers.
-   Different task sizes.
-   Coordinator scheduling overhead.
-   Bus contention.
-   Memory bandwidth.
-   Local versus remote memory access.
-   Worker idle and busy states.

### Phase 3 --- RTL prototype

Implement:

-   One coordinator.
-   Two worker cores.
-   A basic interconnect.
-   A memory controller interface.
-   A shared memory model.
-   Counters for queue depth, stalls, and throughput.

Verify correctness before adding more cores.

### Phase 4 --- FPGA validation

Measure:

-   Maximum clock frequency.
-   Logic and memory resource use.
-   Throughput under parallel workloads.
-   Interconnect utilisation.
-   Memory stalls.
-   Scheduling overhead.
-   Board power and temperature, where measurable.

### Phase 5 --- Physical and thermal study

Compare:

-   Conventional concentrated layout.
-   Linear layout with CPU-side cooling.
-   Linear layout with additional heat spreading.
-   Different component spacing values.
-   Different airflow directions.

Use identical workload power assumptions for fair comparison.

### Phase 6 --- ASIC feasibility

Only after the logic and physical concept are credible:

-   Choose a suitable PDK.
-   Estimate die and package area.
-   Estimate pin count and power requirements.
-   Run synthesis and physical design.
-   Check timing, power, signal integrity, and thermal constraints.
-   Investigate manufacturing and packaging options.

------------------------------------------------------------------------

## 14. Proposed success criteria

The concept should be judged against a conventional baseline, not simply
by whether it works.

  -----------------------------------------------------------------------
  Area                    Measurement             Desired result
  ----------------------- ----------------------- -----------------------
  Thermal                 Maximum junction        Lower peak temperature,
                          temperature at equal    or more sustained power
                          workload power          within the same limit

  Thermal                 Temperature variation   No severe hot spots
                          between workers         

  Cooling                 Airflow and pressure    Practical case-fan
                          drop                    operation

  Performance             Completed work per      Competitive with
                          second                  baseline at equal power

  Power                   Energy per completed    No unacceptable
                          task                    increase

  Interconnect            Latency and bandwidth   No dominant
                                                  communication
                                                  bottleneck

  Memory                  Effective bandwidth and Adequate scaling with
                          stall rate              worker count

  Scheduling              Coordinator overhead    Small relative to
                                                  useful work

  Reliability             Recovery from           Defined and testable
                          worker/coordinator      behaviour
                          faults                  

  Manufacturing           Package size, yield,    Feasible enough to
                          and cost estimates      justify further work
  -----------------------------------------------------------------------

No numerical performance target should be invented before a workload,
baseline CPU, process, and cooling envelope are selected.

------------------------------------------------------------------------

## 15. Open research questions

1.  How much physical spacing is useful before interconnect delay and
    energy outweigh thermal benefits?
2.  Should workers be arranged in a single line, two staggered rows, or
    multiple zones?
3.  Should the coordinator be a small CPU, a microcontroller, or
    dedicated logic?
4.  Should the memory controller be on the module or on the motherboard?
5.  Is shared RAM sufficient, or does the architecture need local
    memory?
6.  Should the first interconnect be a bus, ring, or small mesh?
7.  How should cache coherence be handled?
8.  Can the heatsink contact the CPU packages along the full module
    length?
9.  Does a long heat spreader improve temperatures enough to justify its
    mass and cost?
10. How does the tall module affect mechanical stability and connector
    reliability?
11. What is the best way to provide power to multiple distributed
    processing blocks?
12. Can the architecture scale by adding modules without creating a
    large coordination bottleneck?

------------------------------------------------------------------------

## 16. Initial design recommendation

For the first experiment, keep the design deliberately small:

-   Two worker cores.
-   One coordinator.
-   One separate memory controller.
-   Shared memory.
-   Private registers and L1 caches per worker.
-   A simple interconnect, initially a bus.
-   A logical thermal sensor per processing region.
-   A physical upright module drawing with the heatsink on the
    CPU-facing side.

Do not begin with a custom instruction set, a large core count, custom
RAM, and a new connector simultaneously. That would make it difficult to
identify which part of the design is working or failing.

First prove the scheduling, communication, and memory architecture in
simulation. Then test the CPU logic on an FPGA. Finally, investigate the
unusual physical arrangement with thermal and package modelling.

------------------------------------------------------------------------

## 17. Conclusion

The Linear Distributed Processor Module proposes a different balance
between processor density, physical area, cooling access, memory
organisation, and parallel processing.

Its central research question is:

> Can a processor made from physically distributed processing units,
> connected by a high-speed interconnect and cooled along its CPU-facing
> side, sustain useful parallel workloads more effectively than a
> conventional concentrated package at a comparable power and cost?

The concept has plausible engineering motivations, but its success
depends on measured results. The most important trade-off is between
improved thermal access and the extra cost of longer wires, larger
physical area, power delivery, and packaging.

The next useful deliverable is a simulation model and a two-worker RTL
prototype. These will provide evidence before committing to custom
silicon.

------------------------------------------------------------------------

## 18. References and further reading

### Processor design and simulation

-   Ripes --- https://ripes.dk/
-   HDLBits --- https://hdlbits.01xz.net/
-   Verilator --- https://verilator.org/
-   RISC-V specifications --- https://docs.riscv.org/
-   RISC-V International --- https://riscv.org/about/

### Synthesis and physical design

-   Yosys --- https://yosyshq.net/yosys/
-   OSS CAD Suite --- https://github.com/YosysHQ/oss-cad-suite-build
-   OpenROAD --- https://openroad.readthedocs.io/
-   OpenROAD project ---
    https://github.com/The-OpenROAD-Project/OpenROAD
-   OpenROAD-flow-scripts ---
    https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts
-   LibreLane --- https://librelane.readthedocs.io/
-   KLayout --- https://www.klayout.de/
-   SkyWater open PDK --- https://github.com/google/skywater-pdk

### Manufacturing and chip prototyping

-   Tiny Tapeout --- https://tinytapeout.com/
-   Tiny Tapeout submission guide ---
    https://www.tinytapeout.com/guides/advanced-workshop/submit-your-design/
-   Tiny Tapeout FAQ --- https://tinytapeout.com/faq/
-   Chipyard --- https://chipyard.readthedocs.io/
-   UC Berkeley Chipyard lab ---
    https://ucb-ee290c.github.io/tutorials/chipyard/chipyard-lab/

### Memory and interconnect architecture

-   ACPI NUMA architecture ---
    https://uefi.org/htmlspecs/ACPI_Spec_6_4_html/17_NUMA_Architecture_Platforms/NUMA_Architecture_Platforms.html
-   Linux kernel NUMA documentation ---
    https://docs.kernel.org/mm/numa.html

### Notes on source scope

These references document existing tools, standards, and architectural
concepts. They do not validate the complete LDPM proposal. The proposed
upright form factor, component spacing, side-mounted cooling
arrangement, coordinator policy, and combination of these ideas remain
design hypotheses requiring simulation and prototype testing.
