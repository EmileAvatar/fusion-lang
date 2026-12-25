# Fusion Configurable Execution Architecture
## Research and Design Proposal: Hybrid CPU, Configurable Logic Fabric, and Dynamic Reconfiguration

**Status:** Research proposal  
**Target:** Fusion language/compiler and experimental Fusion-8 / TinyTapeout CPU  
**Primary recommendation:** Hybrid CPU with a stable core ISA, dedicated functional units, and an optional configurable logic fabric  
**Related concepts:** FPGA, CGRA, ASIC, ALU, micro-operations, hardware synthesis, runtime reconfiguration

---

# 1. Executive Summary

This proposal explores a Fusion CPU architecture in which complex operations can be executed by specialised hardware circuits rather than being expanded into long sequences of simple instructions.

For example, multiplication can be implemented in software using repeated shifts and additions. That approach is flexible, but it consumes instruction-fetch, decode, scheduling, and execution resources for every step. A dedicated multiplier instead uses a physical logic circuit containing partial-product generation and addition networks. The CPU issues one multiply operation, and the circuit computes the result.

The proposed Fusion architecture combines three approaches:

1. **A — Hybrid CPU:** Conventional CPU core, standard execution units, and optional configurable functional units. This is the recommended starting point.
2. **B — Configurable-logic CPU:** A larger portion of the processor's operations are implemented by programmable logic blocks and configurable interconnections.
3. **C — Dynamically configurable execution:** Hardware configurations can be changed while a program is running, allowing different circuits to occupy or share configurable resources over time.

A key proposal is a two-step operation model:

- **O — Configure:** Select or load a hardware configuration that establishes the required gate network and connections.
- **X — Execute:** Send operands through the configured circuit and collect the result.

The desired pattern is to configure once and execute multiple times:

```text
O X X X X X O X X X X X
```

This is preferred over repeatedly changing the hardware for each operation:

```text
O X O X O X O X O X
```

The notation is conceptual. `O` means a configuration event, while each `X` means an operation executed using the currently active configuration. A configuration may describe one operation or a group of compatible operations.

The central design principle is:

> Keep operation semantics stable while allowing the implementation strategy to vary by target and available hardware.

A Fusion `Multiply` operation should always have the same defined mathematical behaviour. It might be implemented by a fixed multiplier, a configured logic fabric, an FPGA region, or a software routine. The compiler and runtime select the implementation without changing the language's meaning.

---

# 2. The Problem: Software Sequences Versus Hardware Operations

## 2.1 Software implementation

A processor with a very small core instruction set can still perform complex operations by combining simpler instructions.

For example, multiplication can be implemented with shift-and-add:

```text
result = 0

while multiplier != 0:
    if (multiplier AND 1) != 0:
        result = result + multiplicand

    multiplicand = multiplicand << 1
    multiplier = multiplier >> 1
```

This is functionally correct for an appropriately defined integer width and signedness. However, it requires a sequence of operations, branches, and intermediate values.

The CPU repeatedly performs work such as:

1. Fetch an instruction.
2. Decode the instruction.
3. Read its operands.
4. Execute the operation.
5. Write back the result.
6. Fetch the next instruction.

The exact number of instructions depends on the algorithm, operand width, compiler, and processor.

## 2.2 Dedicated hardware implementation

A dedicated multiplier contains circuitry designed to multiply values directly.

An unsigned binary multiplier commonly uses:

- AND gates to generate partial products.
- Half adders and full adders, or equivalent compressor structures.
- A final carry-propagate adder or another summation structure.
- Optional pipeline registers.

The CPU issues a multiply operation and supplies its operands. The multiplier circuit computes the result without requiring the CPU to execute a software shift-and-add loop.

This does **not** mean the operation is instantaneous. Signals must propagate through the circuit. The circuit may take part of a clock cycle, one or more cycles, or be pipelined across several cycles.

## 2.3 Why one instruction does not necessarily mean one cycle

An instruction is an architectural operation visible to software. A clock cycle is a hardware timing interval.

These are different concepts.

A hardware multiply may:

- Complete combinationally within one clock period.
- Take several cycles in an iterative multiplier.
- Be pipelined so that one result emerges every cycle after the pipeline fills.
- Have a variable latency depending on the implementation.

Therefore, Fusion must describe operation behaviour separately from implementation latency.

---

# 3. Fundamental Hardware Building Blocks

A configurable execution fabric can be constructed from reusable logic resources.

| Building block | Function | Example use |
|---|---|---|
| AND | Output is 1 when both inputs are 1 | Partial-product generation |
| OR | Output is 1 when either input is 1 | Logic composition |
| NOT | Inverts a bit | Complement |
| XOR | Output is 1 when inputs differ | Addition, parity, CRC |
| NAND | Inverted AND | Functionally complete logic |
| NOR | Inverted OR | Functionally complete logic |
| MUX | Selects one of several inputs | Routing and conditional selection |
| Half adder | Adds two bits | Arithmetic |
| Full adder | Adds two bits and carry-in | Multi-bit arithmetic |
| Comparator | Compares values | Branch conditions, min/max |
| Flip-flop | Stores a bit between clock edges | Pipeline and state |
| Register | Stores a multi-bit value | Operands and results |
| Configurable interconnect | Routes signals between resources | Building larger circuits |

NAND and NOR are each functionally complete: any Boolean function can be constructed from either one alone. That does not make a NAND-only design automatically the smallest, fastest, or lowest-power implementation. A synthesis tool should choose the appropriate cells available in the target technology.

## 3.1 Combinational versus sequential logic

This distinction is essential.

**Combinational logic** produces outputs based on current inputs. Examples include AND, XOR, adders, comparators, and many multiplier circuits.

**Sequential logic** stores state. Examples include flip-flops, registers, counters, and finite-state machines.

A configurable execution fabric needs both:

- Combinational resources to calculate results.
- Sequential resources to retain configuration, operands, intermediate values, and results.

Configuration memory itself is state. The active circuit is not merely a collection of gates; it also includes the connections and control state that determine how signals flow.

---

# 4. Architecture A — Hybrid CPU (Recommended)

## 4.1 Concept

The hybrid design uses a conventional CPU core and adds configurable execution resources.

The core still handles:

- Instruction fetch and decode.
- Program flow and branches.
- Register management.
- Memory access.
- Exceptions and interrupts.
- Scheduling and control.

Execution can be sent to different units:

- Integer ALU.
- Multiplier and divider.
- Floating-point unit.
- SIMD/vector unit.
- Load/store unit.
- Configurable functional unit (CFU).

## 4.2 Conceptual block diagram

```text
                    FUSION CPU
                        |
                INSTRUCTION FETCH
                        |
                INSTRUCTION DECODE
                        |
                REGISTER / OPERAND READ
                        |
                OPERATION DISPATCH
                        |
          +-------------+--------------+
          |             |              |
          v             v              v
      CORE ALU      FIXED UNITS     CONFIGURABLE
          |          MUL / FPU       LOGIC UNIT
          |          VECTOR          (CFU)
          |             |              |
          +-------------+--------------+
                        |
                 RESULT COLLECTION
                        |
                 REGISTER WRITEBACK
                        |
                 MEMORY STORE IF NEEDED
```

## 4.3 Advantages

- Conventional programs remain practical.
- Common operations can use efficient fixed hardware.
- Unusual or application-specific operations can use configurable logic.
- The design can be introduced incrementally.
- Software fallback remains possible.
- It is a practical path from a small experimental CPU to a more capable processor.

## 4.4 Disadvantages

- More hardware than a basic CPU.
- The compiler must understand the available functional units.
- Resource contention must be managed.
- Configuration and dispatch overhead can outweigh the benefit for short workloads.
- The configurable fabric consumes area, power, and routing resources.

## 4.5 Recommended use

Use this as the primary Fusion architecture. Start with a conventional ALU and a small number of fixed units. Add one configurable functional unit after the basic CPU and toolchain work.

---

# 5. Architecture B — Configurable-Logic CPU

## 5.1 Concept

In this design, a larger part of the processor is built from configurable logic blocks and configurable interconnections.

Instead of permanently manufacturing every operation as a dedicated circuit, the hardware contains resources that can be connected and configured to implement different circuits.

This is closely related to FPGA architecture.

A simplified configurable fabric contains:

- Logic blocks, often using lookup tables (LUTs).
- Flip-flops or registers.
- Multiplexers.
- Programmable routing switches.
- Configuration memory.
- Input and output interfaces.

## 5.2 Example

One configuration could form an 8-bit adder.

Another could form an 8-bit multiplier.

Another could form a CRC calculation circuit.

```text
                 CONFIGURATION MEMORY
                          |
                          v
                 CONFIGURATION CONTROL
                          |
             +------------+------------+
             |            |            |
             v            v            v
          LOGIC         LOGIC        LOGIC
          BLOCK         BLOCK        BLOCK
             |            |            |
             +------ ROUTING ----------+
                          |
                    RESULT OUTPUT
```

## 5.3 Advantages

- Hardware can be reused for different operations.
- Application-specific circuits can be created.
- Parallel data paths can be built.
- The same physical fabric can implement different circuits at different times.
- It provides a path to custom accelerators without manufacturing a new ASIC for every operation.

## 5.4 Disadvantages

- Programmable routing and configuration consume area.
- Configurable logic can be slower and less power-efficient than fixed ASIC logic.
- Large circuits require substantial routing resources.
- Configuration data can be large.
- Timing closure becomes more complicated.
- Not every circuit maps efficiently onto a given fabric.

## 5.5 Important distinction: FPGA versus a configurable CPU

An FPGA is a programmable hardware device. It does not automatically provide a CPU, instruction set, or operating system.

A configurable-logic CPU is an architecture that uses programmable logic to implement some or much of its processing functionality.

The CPU's instruction execution model, memory architecture, and control system still need to be designed.

---

# 6. Architecture C — Dynamically Configurable Execution

## 6.1 Concept

Dynamic reconfiguration means that the hardware configuration can change while the overall system is running.

For example:

1. Configure the fabric as a multiplier.
2. Execute a large batch of multiplications.
3. Configure the fabric as a CRC unit.
4. Execute a batch of CRC calculations.
5. Reconfigure it as a vector-processing unit.

This is different from simply selecting between several permanently present circuits.

## 6.2 Advantages

- Hardware resources can be reused.
- Different workloads can use different specialised circuits.
- The physical fabric can be adapted to changing application needs.
- It can support specialised processing without dedicating permanent silicon area to every unit.

## 6.3 Disadvantages

- Reconfiguration takes time.
- Configuration storage and transfer consume bandwidth.
- The design needs safe control over when a fabric region can be changed.
- In-flight operations must finish, be cancelled safely, or be isolated before reconfiguration.
- State may need to be saved and restored.
- Dynamic routing and timing are more complex.

## 6.4 Partial versus full reconfiguration

**Full reconfiguration:** Replace the configuration of the entire fabric.

**Partial reconfiguration:** Replace only a region while other regions continue operating, if the hardware technology and design support safe isolation.

Partial reconfiguration is attractive for a hybrid CPU because a small region could be changed while the CPU core and other functional units continue working.

However, not all FPGA families or ASIC designs support the same reconfiguration capabilities.

---

# 7. The Two-Step O/X Operation Model

## 7.1 The proposal

The proposed execution model separates hardware configuration from operation execution.

- **O — Operation configuration:** Establish the required logic network, routing, and execution settings.
- **X — Execute:** Supply operands to the currently configured circuit and obtain results.

The important objective is to avoid reconfiguring the fabric for every individual operation.

### Inefficient pattern: reconfigure for each operation

```text
O X O X O X O X O X O X
```

This pattern can incur configuration overhead repeatedly.

### Preferred pattern: configure once, execute a batch

```text
O X X X X X O X X X X X
```

This pattern amortises configuration overhead across multiple executions.

The second pattern is especially useful when many operations share the same circuit configuration.

## 7.2 Timing interpretation

Conceptual timeline:

```text
Time ------------------------------------------------------->

Configuration:  [ Configure A ]                 [ Configure B ]
Execution:                    [X][X][X][X][X]                 [X][X][X][X]
Active circuit:               A A A A A                       B B B B
```

The fabric is configured for A, executes several operations, then changes to B and executes another batch.

The configuration should remain active until:

- The batch is complete.
- The program explicitly requests another configuration.
- The runtime determines that switching is beneficial and safe.
- A higher-priority operation requires a different configuration.

## 7.3 Configuration should be reusable

A configuration should be treated as a reusable hardware resource, not necessarily as a one-off instruction.

For example:

```text
Configuration: Multiply8
    Input A: uint8
    Input B: uint8
    Output: uint16
    Circuit: 8-bit multiplier
    Latency: target-defined
    Initiation interval: target-defined

Execute:
    Multiply8(13, 5) -> 65
    Multiply8(10, 9) -> 90
    Multiply8(20, 4) -> 80
    Multiply8(7, 6)  -> 42
```

The same configured circuit is reused for each operation.

## 7.4 Configuration and execution are separate commands

Illustrative pseudocode:

```text
CONFIGURE Multiply8

EXECUTE Multiply8, A=13, B=5
EXECUTE Multiply8, A=10, B=9
EXECUTE Multiply8, A=20, B=4

CONFIGURE CRC32

EXECUTE CRC32, Data=buffer
EXECUTE CRC32, Data=nextBuffer
```

This is conceptual syntax. The final design must specify whether configuration is performed by an instruction, a memory-mapped command, a runtime API, or a hardware-control interface.

## 7.5 Grouping operations

The system should also support groups of operations that use the same configured circuit.

For example, a batch of independent multiplications:

```text
CONFIGURE Multiply8

BATCH:
    Multiply8(A0, B0)
    Multiply8(A1, B1)
    Multiply8(A2, B2)
    Multiply8(A3, B3)
```

Possible implementations include:

- Execute each request sequentially through one circuit.
- Pipeline requests through a multiplier.
- Replicate multiple multiplier lanes if resources allow.
- Use a vector interface to process multiple values together.

The distinction matters: reusing one circuit does not automatically make multiple operations parallel. Parallelism requires sufficient hardware lanes, pipelining, or another concurrency mechanism.

---

# 8. Configuration Granularity

The architecture should support different levels of configuration.

| Level | What changes | Example |
|---|---|---|
| Operation selection | Select a prebuilt unit | Choose multiplier |
| Functional-unit configuration | Set a unit's internal mode | Signed versus unsigned multiply |
| Logic-region configuration | Change a region's gates and routing | Replace multiplier with CRC circuit |
| Fabric configuration | Reconfigure a larger hardware area | Load a new accelerator layout |
| System configuration | Coordinate several regions and interfaces | Configure a processing pipeline |

These levels have different costs. Selecting a prebuilt unit can be very cheap. Replacing a large fabric configuration may be much more expensive.

Fusion should expose the capability without assuming that every target supports every configuration level.

---

# 9. Operation Definition Model

A configurable operation needs a formal description.

At minimum, define:

| Property | Purpose |
|---|---|
| Name | Stable operation identity |
| Inputs | Operand names and types |
| Outputs | Result names and types |
| Semantics | Exact behaviour |
| Signedness | Signed, unsigned, or other defined interpretation |
| Width | Supported operand and result widths |
| Configuration | Required circuit or fabric configuration |
| Latency | Expected or target-specific completion delay |
| Initiation interval | Minimum spacing between accepted operations |
| Throughput | Number of results per unit time under stated conditions |
| Resource use | Logic blocks, registers, memory, routing |
| Reconfiguration cost | Time and resources needed to load configuration |
| Availability | Which targets support the operation |
| Fallback | Software or core-ISA implementation |

Example conceptual definition:

```text
operation Multiply8:
    inputs:
        A: uint8
        B: uint8

    output:
        Result: uint16

    semantics:
        Result = uint16(A) * uint16(B)

    implementation:
        preferred: configurable_multiplier
        fallback: shift_add

    execution:
        latency: target_defined
        initiation_interval: target_defined
```

The semantics are fixed. The implementation and performance properties are target-specific.

---

# 10. Operation Registry and Hardware Profiles

Fusion should maintain an operation registry.

The registry describes what operations exist and how each target can implement them.

Example:

| Operation | TinyTapeout CPU | FPGA | x86-64 | Software VM |
|---|---|---|---|---|
| Add | Fixed ALU | LUT or DSP | Native instruction | VM operation |
| Multiply | Optional hardware | DSP or logic | Native instruction where supported | Software |
| Divide | Software or iterative unit | Logic or DSP-based design | Native instruction | Software |
| CRC32 | Software or custom circuit | Configurable circuit | Optional instruction extension | Software |
| Vector add | Limited | Parallel fabric | SIMD extension | Loop |
| Custom operation | Fixed implementation | Reconfigurable fabric | Software or supported extension | Software |

The table is illustrative. Actual availability depends on the exact CPU, FPGA, ASIC, and selected ISA features.

A target profile should describe:

- Available fixed functional units.
- Supported configurable regions.
- Maximum configuration size.
- Supported data widths.
- Number of execution lanes.
- Configuration latency.
- Resource constraints.
- Supported concurrency and isolation features.

---

# 11. Compiler and Runtime Responsibilities

The compiler and runtime have different responsibilities.

## 11.1 Compiler

The compiler should:

1. Identify operations in Fusion IR.
2. Determine whether a target has a matching fixed instruction.
3. Check whether a configurable circuit is available or can be synthesised.
4. Estimate whether configuration overhead is worthwhile.
5. Group compatible operations where legal.
6. Generate configuration descriptions or references.
7. Generate execution commands.
8. Generate software fallback when needed.

## 11.2 Runtime / hardware controller

The runtime or hardware controller should:

1. Check which configuration is currently active.
2. Load or select the required configuration.
3. Ensure the target region is safe to reconfigure.
4. Wait for required in-flight work to complete or isolate it.
5. Dispatch operands.
6. Track completion.
7. Return results.
8. Report errors or unsupported configurations.

## 11.3 Configuration caching

The runtime should cache recently used configurations where possible.

If a program repeatedly alternates between two configurations, retaining both in separate regions may be more efficient than repeatedly replacing one region.

However, this uses more silicon area.

The compiler and runtime should consider the trade-off between:

- Configuration time.
- Fabric area.
- Execution time.
- Power consumption.
- Memory used for configuration data.

---

# 12. Performance Model

A configurable circuit is beneficial when the savings from faster execution exceed configuration and management overhead.

A simplified comparison:

```text
Total time =
    configuration time
  + dispatch time
  + execution time
  + result transfer time
```

For a batch of N operations using the same circuit:

```text
Total batch time =
    configuration time
  + N * per-operation cost
```

For a pipelined unit, this can be more accurately modelled as:

```text
Total batch time =
    configuration time
  + pipeline fill time
  + (N - 1) * initiation interval
  + result handling time
```

These are simplified models. Real systems also have contention, memory stalls, clock-domain crossings, and other overheads.

## 12.1 Example

Suppose a software multiplication routine takes 20 cycles per operation, while a configured hardware multiplier takes 3 cycles per operation, and configuration costs 100 cycles.

For one operation:

- Software: 20 cycles.
- Configured hardware: 100 + 3 = 103 cycles.

The hardware configuration loses.

For 100 operations:

- Software: 2,000 cycles.
- Configured hardware: 100 + 300 = 400 cycles.

The configured hardware wins under these assumptions.

This illustrates why the preferred OXXXXX pattern is important.

The numerical values are illustrative, not measured hardware results.

---

# 13. Safety, Correctness, and Resource Management

Dynamic hardware configuration introduces correctness requirements that a normal fixed CPU does not have in the same form.

The design must address:

- **Configuration integrity:** Only valid configurations can be loaded.
- **Region isolation:** Reconfiguration must not corrupt unrelated logic.
- **In-flight operations:** Operations must finish or be safely cancelled before their resources change.
- **State preservation:** Any required state must be saved and restored.
- **Interface stability:** Inputs and outputs must obey defined handshakes.
- **Clock and reset behaviour:** Configurable regions must be brought into valid operating states.
- **Memory safety:** A circuit must not access memory outside its authorised interface.
- **Error reporting:** Invalid configurations and failed operations must have defined behaviour.
- **Determinism:** Operation results must match the specified semantics.

For a hybrid CPU, the fixed CPU core should remain operational even if an optional configurable accelerator is unavailable or fails.

---

# 14. TinyTapeout and the First Prototype

TinyTapeout is an ASIC fabrication platform, not an FPGA. A manufactured TinyTapeout design generally has fixed physical logic.

This makes it suitable for proving the hybrid architecture and two-step control model, but not for freely replacing arbitrary gate connections after manufacture.

A realistic first prototype would use:

- An 8-bit CPU core.
- A small fixed ALU.
- A fixed multiplier or configurable-mode functional unit.
- A configuration register.
- A simple operation dispatcher.
- A small result register.
- A status/busy signal.
- A simple handshake.

## 14.1 Prototype O/X behaviour

The first prototype can simulate the two-step model with two prebuilt circuits.

```text
O = Select circuit
X = Execute selected circuit
```

For example:

```text
O: SELECT_MULTIPLIER
X: MULTIPLY 13, 5
X: MULTIPLY 10, 9
X: MULTIPLY 20, 4

O: SELECT_LOGIC_UNIT
X: XOR 0xAA, 0x55
X: XOR 0xF0, 0x0F
```

The configuration event changes the selected hardware operation. It does not physically rebuild the gates.

This is a practical way to test the command protocol, batching, result handling, and software model before implementing a real programmable fabric.

## 14.2 Suggested prototype progression

1. Simulate the core CPU in Verilog.
2. Add a fixed ALU.
3. Add a multiplier circuit.
4. Add a configuration register that selects between units.
5. Add O and X command behaviour.
6. Add a busy/done handshake.
7. Test batches of repeated operations.
8. Measure area, latency, throughput, and switching activity.
9. Synthesise for the selected TinyTapeout process and verify the tile constraints.
10. Consider a small FPGA prototype for actual fabric reconfiguration.

A TinyTapeout design's actual area budget and I/O availability depend on the selected shuttle and tile.

---

# 15. Recommended Fusion Design Decisions

| Decision | Recommendation | Reason |
|---|---|---|
| Primary architecture | Hybrid CPU | Practical foundation |
| Core ISA | Small and stable | Easier compiler and hardware design |
| Complex operations | Functional units | Avoid unnecessary software instruction sequences |
| Custom operations | Configurable functional units | Application-specific acceleration |
| Configuration model | Separate O and X phases | Amortise configuration overhead |
| Batching | First-class capability | Reuse active configurations |
| Parallelism | Multiple lanes or pipelining | Reuse does not automatically mean parallel execution |
| Dynamic reconfiguration | Optional target capability | Not every CPU supports it |
| Software fallback | Required | Portable behaviour |
| Operation semantics | Target-independent | Stable language behaviour |
| Hardware descriptions | Separate subsystem | Avoid coupling core Fusion to one chip design |

---

# 16. Research Topics and Technologies to Investigate

## 16.1 FPGA and programmable logic

- FPGA architecture.
- LUT design and sizing.
- Configurable routing.
- Block RAM.
- DSP blocks.
- Partial reconfiguration.
- Configuration bitstreams.

## 16.2 Reconfigurable computing

- Coarse-Grained Reconfigurable Arrays (CGRA).
- Fine-grained versus coarse-grained fabrics.
- Reconfigurable functional units.
- Spatial computing.
- Dataflow architectures.
- Hardware task scheduling.

## 16.3 CPU microarchitecture

- Execution units.
- Reservation stations and schedulers.
- Register renaming.
- Reorder buffers.
- Pipeline design.
- Out-of-order execution.
- SIMD and vector execution.
- Custom instruction extensions.

## 16.4 Hardware synthesis

- Boolean logic synthesis.
- Technology mapping.
- Logic optimisation.
- Timing analysis.
- Static timing analysis.
- Placement and routing.
- Area and power estimation.

## 16.5 Hardware description languages and tools

- Verilog.
- SystemVerilog.
- VHDL.
- Yosys.
- nextpnr.
- OpenROAD.
- Icarus Verilog.
- Verilator.
- SymbiYosys.

---

# 17. Reference Concepts and Starting Resources

These are useful official or established starting points for research. Documentation and tool capabilities should be checked against the selected hardware target.

| Resource | Why it matters | Link |
|---|---|---|
| TinyTapeout | Small ASIC design and fabrication workflow | https://tinytapeout.com/ |
| Intel Software Developer Manuals | Conventional x86 architecture and instructions | https://www.intel.com/content/www/us/en/developer/articles/technical/intel-sdm.html |
| AMD FPGA documentation | FPGA architecture and programmable logic | https://docs.amd.com/ |
| AMD Vivado documentation | FPGA synthesis, implementation and configuration | https://docs.amd.com/r/en-US/ug909-vivado-partial-reconfiguration |
| Intel FPGA documentation | FPGA architecture and design tools | https://www.intel.com/content/www/us/en/products/details/fpga/development-tools.html |
| Yosys | Open-source RTL synthesis | https://yosyshq.net/yosys/ |
| Verilator | Verilog/SystemVerilog simulation and linting | https://verilator.org/ |
| OpenROAD | Open-source RTL-to-GDS implementation flow | https://openroad.readthedocs.io/ |
| SymbiYosys | Formal hardware verification | https://symbiyosys.readthedocs.io/ |

---

# 18. Proposed Development Roadmap

```text
Phase 1 — Stable execution model
  - Define Fusion operation semantics.
  - Define core registers and memory model.
  - Define core ISA.
  - Define fixed functional-unit interfaces.

Phase 2 — Hybrid CPU prototype
  - Implement a small CPU in Verilog.
  - Implement the ALU.
  - Implement a multiplier.
  - Add operation selection.
  - Simulate and verify.

Phase 3 — O/X command model
  - Define configuration commands.
  - Define execution commands.
  - Add active-configuration tracking.
  - Add busy/done signalling.
  - Add operation batching.
  - Measure configuration overhead.

Phase 4 — Configurable functional unit
  - Define a hardware-operation description.
  - Map descriptions to logic circuits.
  - Generate synthesised hardware.
  - Validate input/output semantics.
  - Compare against software fallback.

Phase 5 — FPGA implementation
  - Map configurable operations onto LUTs and routing.
  - Implement configuration storage.
  - Test configuration changes.
  - Investigate partial reconfiguration.
  - Measure area, timing, power and throughput.

Phase 6 — Dynamic execution
  - Support multiple configurations.
  - Investigate configuration caching.
  - Add resource allocation.
  - Add safe reconfiguration boundaries.
  - Investigate multiple execution regions.

Phase 7 — Fusion compiler integration
  - Add operation registry.
  - Add target capability profiles.
  - Add operation selection.
  - Add hardware and software lowering.
  - Add cost modelling and batching.
```

---

# 19. Final Recommendation

The strongest direction is to develop the hybrid CPU first, while designing its interfaces so that a configurable fabric and dynamic reconfiguration can be added later.

The O/X model should be a first-class research concept:

- `O` establishes a configuration.
- `X` executes an operation using that configuration.
- Multiple `X` operations can reuse the same configuration.
- A new `O` is required only when a different configuration is needed.
- The compiler should group compatible operations where dependencies and program semantics permit it.

The preferred pattern is:

```text
O XXXXX O XXXX O XXXXXXXXX
```

Not:

```text
O X O X O X O X O X O X
```

However, the compiler must not group operations across dependencies or observable side effects in ways that change program behaviour.

The long-term goal is not simply to create a CPU with more instructions. It is to create an execution architecture in which Fusion can describe what an operation means, while the target hardware decides how best to build and execute it.

**Stable semantics. Configurable hardware. Reusable execution configurations.**

That is the foundation of the proposed Fusion Configurable Execution Architecture.
