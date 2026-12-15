# OOP, ECS and DOD in Fusion - Claude's review (2026-12-15)

The user's goal (2026-12-15): Fusion supports all three ways - OOP, ECS and DOD. Sources, from ChatGPT (input only -
Rule 3c):
- [OOP_vs_ECS_vs_DOD.md](OOP_vs_ECS_vs_DOD.md) - the chat: the three explained with a game example
- [Fusion_OOP_ECS_DOD_Research.md](Fusion_OOP_ECS_DOD_Research.md) - the research brief: 18 sections, eight phases,
  14 open decisions, a reading list (the 2026 ECS paper among them)
- [../Memory/FSMA/DataStructures/Fusion_FSMA_Unified_Particle_Storage_AoS_SoA_AoSoA.md](../Memory/FSMA/DataStructures/Fusion_FSMA_Unified_Particle_Storage_AoS_SoA_AoSoA.md)
  - AoS, SoA and AoSoA, and the user's 4 x 1000 layout in one allocation

Scheduled: FEATURES R19 (the paradigms) and R11.19 (the storage layouts).

#### 1. What the brief gets right
- The three are layers, not rival modes: OOP models the program, ECS models many changing entities, DOD decides how
  data sits in memory - one program can use all three
- ECS as a library first, no new keywords until a library is shown not to be enough - as Fusion's "a simple working
  language first" (FutureFeaturesCaution.md)
- No promise that ECS or SoA is faster - measured (as L16.0: profiling against Goose's benchmarks after self-hosting)
- Entity handles with a generation, never raw pointers - as FSMA's generation handles (its rules A1-A11, R11.2)
- A component reference must not outlive a structural change - Fusion's borrowing already says this for Lists
  (an element borrowed, the List not changed while it is)

#### 2. What Fusion already has (the brief's Phase 0 and 1)
| Brief asks for | Fusion today |
|---|---|
| Classes, methods, encapsulation | built - classes, private / public fields, properties `{ get; private set; }` (68.1) |
| Interfaces without inheritance | built - `implements`, also on structs |
| Inheritance, polymorphism | built - `inherits`, interfaces, generics with conditions |
| Composition | built - a struct may hold an object; builder blocks (72.2) |
| Value vs reference types | built - structs are values, classes objects; `copy` / `copyDeep`, `byVal` / `byRef`, `nocopy` |
| Ownership, borrowing, lifetimes | built - one owner, moving, borrowing, readonly, one writer (Task 48) |
| Events | built - `event` (68.4) |
| Arrays, views, layouts | built - arrays of 1-3 dimensions, views, growable; storage chosen on the array: `setStorage(FLAT / JAGG)` (D.147, D.153) |
| Memory placement | designed - FSMA: the compiler chooses a Data Stack, a developer may choose and set one up (D.254) |
| Deterministic, then parallel systems | designed - services: one request at a time, no data races by construction (Task 42) |

So OOP needs nothing new. ECS can start as a library on generics, Maps and Lists. DOD needs the layouts below.

#### 3. ECS fits two things Fusion just built
- The chat's `entity Player { add Position(10, 20) ... }` is a **builder block** (72.2) - bare calls bound to the
  object being built: `Entity player = world.create() { add(Position(10, 20)) ... }`
- A game package can make it read as words with **notations** (72.3): `notation spawn {name} at {x} {y} : ...` -
  so ECS needs no ECS keywords in the core, just a library with its own DSL

#### 4. The user's point: logical data apart from its physical layout - but not always
ChatGPT's rule "keep the logical data model independent from its physical memory layout" is right for the code that
*uses* the data: `particles[i].x` reads the same whatever the layout. But the user's high-performance case needs the
*physical* layout chosen on purpose: the 4 x 1000 in RAM - one allocation, each field one contiguous row - so a
single particle is read by its index, while SIMD runs along a row for bulk work.

The brief's own recommendation, single-allocation SoA, *is* that 4 x 1000 layout. Fusion already has the pattern
for choosing it: the layout is set on the object right after it is made, never halfway through (`setStorage`,
D.147), and FSMA lets a developer choose and set up the Data Stack (D.254). So the reading of both is:
- the code that uses the data never changes with the layout (the logical view)
- the default layout is the compiler's choice; a project or the object itself may fix the physical layout - SoA in
  one allocation, AoS, or blocked AoSoA - for the code that needs it
- the record is any struct, not just particles (the user: particles were only the example) - its fields become the rows

#### 5. Where the brief doesn't fit Fusion
- Its config sample is JSON keys (`"ecs": {...}`); Fusion's settings are `settings.toml` sections, and a setting is
  only added once built (CLAUDE.md auto-update table)
- `datastack ParticleStack { fields {...} storage {...} }` - a new keyword block; Fusion would first try a struct plus a
  layout set-up call (`setStorage(SOA)`) or a Data Stack configured in FSMA's settings - a keyword only if that fails
- Its deliverable path `research/oop-ecs-dod-audit.md` - here it is this file, in files/Research/Paradigms/
- Its 14 open decisions are settled when ECS is built, not now (D.161 - defer until built)

#### 6. Suggested order (in R19 / R11.19)
1. A DOD example with today's Fusion: AoS (an array of structs) and SoA (a struct of arrays), the C looked at - does
   GCC vectorise the SoA loop? No new syntax
2. The layouts as an FSMA Data Stack kind: a struct's fields as rows in one allocation, `particles[i].x` lowered to one
   indexed load, no copy - after R11's Data Stacks exist
3. A small ECS library (sparse pools first): entities with generations, add / get / remove, a query, systems run in
   order, one thread - built on the language as it is
4. Benchmarks against an OOP and a plain-array version of the same work
5. Systems on services, in parallel where their reads and writes don't overlap - with Task 42
