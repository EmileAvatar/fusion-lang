# OOP, ECS and Data-Oriented Design in Fusion

## Research and integration proposal for Claude Code

**Document type:** Architecture research and implementation proposal\
**Project:** Fusion programming language\
**Audience:** Claude Code and Fusion maintainers\
**Status:** Research baseline and design proposal --- not an approved
language specification\
**Date:** 15 December 2026

------------------------------------------------------------------------

## 1. Executive summary

Fusion should support **Object-Oriented Programming (OOP)**, **Entity
Component System (ECS)** and **Data-Oriented Design (DOD)** as
complementary approaches.

They solve related but different problems:

-   **OOP** organises program behaviour and state around objects and
    their interfaces.
-   **ECS** organises a domain around entity identity, independently
    attachable components, and systems that process matching entities.
-   **DOD** organises data and algorithms around access patterns, memory
    layout, locality, throughput and predictable processing.

They should not be presented as three mutually exclusive language modes.
A Fusion application may use OOP for business/domain objects, ECS for
dynamic entities, and DOD techniques for performance-sensitive storage
and algorithms.

### Recommended direction

1.  Keep Fusion's core language semantics stable.
2.  Implement OOP as a general language capability, if it is not already
    fully covered by the existing type, method, interface and
    composition model.
3.  Prototype ECS as a library/runtime package first. Avoid immediately
    adding a large set of ECS-specific keywords.
4.  Design ECS storage so that it can use DOD-friendly layouts (for
    example, archetype/chunk storage or sparse component pools) without
    making those layouts part of the source-language semantics.
5.  Provide explicit, measurable compiler/runtime optimisation
    opportunities. Do not promise that ECS is automatically faster than
    OOP.
6.  Keep memory ownership, lifetimes, aliasing and concurrency rules
    consistent with Fusion's existing memory-safety direction.

The key architectural separation is:

> ECS describes how entities, components and systems are modelled. DOD
> describes how data is laid out and processed efficiently. OOP
> describes a way to model state, behaviour, identity and abstraction.

------------------------------------------------------------------------

## 2. Terminology and boundaries

These terms are often discussed together, but they are not synonyms.

  -----------------------------------------------------------------------
  Term                    What it is              Main question
  ----------------------- ----------------------- -----------------------
  OOP                     Programming paradigm    How should state and
                                                  behaviour be modelled
                                                  and encapsulated?

  ECS                     Architectural pattern / How should entities be
                          data model              composed from data and
                                                  processed by systems?

  DOD                     Design and optimisation How should data be
                          approach                arranged and accessed
                                                  for the work being
                                                  done?

  Data-oriented ECS       An ECS implementation   How can component data
                          designed around data    be stored and processed
                          access patterns         efficiently?
  -----------------------------------------------------------------------

### Important qualifications

-   ECS is not automatically data-oriented. A naïve ECS that stores
    every component behind separately allocated objects can lose many
    locality benefits.
-   DOD does not require ECS. A numerical program using flat arrays and
    vectorised loops can be data-oriented without entities or
    components.
-   OOP does not necessarily mean deep inheritance. Composition,
    interfaces and small objects are also common OOP techniques.
-   OOP and DOD can coexist. An object can expose a convenient API while
    internally using compact arrays or data-oriented storage.
-   ECS does not eliminate all classes, interfaces or object-oriented
    code. It is most useful for domains with many entities and changing
    combinations of capabilities.

------------------------------------------------------------------------

## 3. OOP --- Object-Oriented Programming

### 3.1 Definition

OOP groups state and related operations into objects. Objects are
commonly created from classes or other type definitions. Encapsulation
controls access to state; methods provide behaviour; interfaces and
polymorphism allow different types to be used through shared contracts;
composition combines smaller parts.

A minimal example:

``` csharp
class Player
{
    int health = 100;
    Position position;

    func takeDamage(int amount)
    {
        health -= amount;
    }

    func move(float dx, float dy)
    {
        position.x += dx;
        position.y += dy;
    }
}

Player player = Player();
player.move(1, 0);
player.takeDamage(10);
```

The exact syntax above is illustrative. Claude Code must adapt examples
to Fusion's actual grammar rather than assuming C# syntax is valid
Fusion.

### 3.2 Core concepts to consider

-   **Encapsulation:** Keep invariants and implementation details behind
    a public API.
-   **Abstraction:** Expose what callers need without exposing every
    implementation detail.
-   **Composition:** Build larger behaviour from smaller objects or
    services.
-   **Interfaces / protocols:** Define capabilities without requiring a
    shared base class.
-   **Polymorphism:** Allow code to work with multiple implementations
    through a common contract.
-   **Inheritance:** Reuse or specialise behaviour through subtype
    relationships, where appropriate.
-   **Identity and value:** Distinguish objects with persistent identity
    from values defined by their contents.

### 3.3 Advantages

-   Natural fit for many business and application domains.
-   Encapsulation helps protect invariants.
-   Interfaces can decouple callers from implementations.
-   Composition supports modular designs without requiring inheritance.
-   Object APIs can be intuitive for individual domain concepts.
-   Mature ecosystem of design practices, tools and language support.

### 3.4 Disadvantages and risks

-   Deep inheritance trees can become rigid and difficult to change.
-   Large classes can accumulate unrelated responsibilities.
-   Runtime polymorphism and pointer-heavy object graphs can make data
    access unpredictable.
-   Many small allocations can increase allocator pressure and memory
    fragmentation.
-   Cross-object references can make ownership and lifetime reasoning
    difficult.
-   A class hierarchy can become awkward when entities need many
    independent combinations of abilities.

These are risks, not unavoidable properties of OOP. Composition, value
types, arenas, pooling and data-oriented internals can address some of
them.

### 3.5 Appropriate Fusion use cases

-   Application services and domain models.
-   User-interface and workflow objects.
-   Resource handles and higher-level APIs.
-   Encapsulated subsystems.
-   Types with strong invariants and behaviour that naturally belongs
    with their state.

### 3.6 Fusion design questions

-   Does Fusion already have classes, methods, interfaces, structs and
    composition?
-   What are the rules for value types versus reference types?
-   How are identity, copying, equality and mutation defined?
-   Can interfaces be implemented without inheritance?
-   What are the ownership and lifetime rules for object references?
-   Can the compiler devirtualise calls or inline methods when safe and
    profitable?

Do not add duplicate OOP features merely to label Fusion as
object-oriented. First map existing Fusion features to these concepts.

------------------------------------------------------------------------

## 4. ECS --- Entity Component System

### 4.1 Definition

ECS separates three responsibilities:

-   **Entity:** A stable logical identity, commonly represented
    internally by an integer ID plus a generation/version.
-   **Component:** Data associated with an entity. A component should
    usually be a small data type with no required entity-specific
    behaviour.
-   **System:** Logic that selects entities with specified component
    sets and processes their data.

For example, a game entity might have `Position`, `Velocity`, `Health`
and `Renderable` components. Another entity might have `Position`,
`Health` and `AIState`. They need not share a class hierarchy.

### 4.2 Minimal conceptual example

Illustrative pseudocode --- adapt it to Fusion's syntax:

``` text
component Position
    float x
    float y

component Velocity
    float x
    float y

component Health
    int current
    int maximum

entity player
    add Position(10, 20)
    add Velocity(2, 0)
    add Health(100, 100)

entity tree
    add Position(40, 12)
    add Health(50, 50)

system Movement
    query entities with Position, Velocity
    for each entity
        Position.x += Velocity.x * deltaTime
        Position.y += Velocity.y * deltaTime
```

The tree has no `Velocity`, so it is not selected by the movement query.
No special `TreeWithoutMovement` class is required.

### 4.3 Why ECS helps with extensibility

Suppose a game has players, animals, vehicles, buildings and resources.
With a large class hierarchy, combinations of capabilities can lead to
many specialised types.

With ECS, capabilities are composed from components:

  Entity       Components
  ------------ ---------------------------------------
  Player       Position, Health, Inventory, Movement
  Wolf         Position, Health, Movement, AI
  Bird         Position, Health, Movement, Flight
  Airship      Position, Health, Flight, Inventory
  Tree         Position, Health, ResourceYield
  Projectile   Position, Velocity, Damage, Lifetime

A new capability such as `Burning`, `Faction`, `Temperature` or
`Storage` can be represented by a new component and systems that process
it. Existing entity types do not all need new subclasses.

A component is not necessarily a "behaviour object". In a data-oriented
ECS, components normally hold data; systems implement the behaviour.
Some ECS frameworks support richer component hooks, but those should be
treated as an optional design choice rather than the default model.

### 4.4 Advantages

-   Composition: Entities can have different combinations of
    capabilities.
-   Extensibility: Add or remove components without creating a subclass
    for every combination.
-   Reuse: The same component and system can serve many entity types.
-   Separation of concerns: Data definitions and processing logic are
    separate.
-   Query-based processing: Systems declare the component data they
    need.
-   Potential data locality: Suitable storage strategies can group
    similar component sets.
-   Dynamic worlds: Useful when entities gain, lose or change
    capabilities during runtime.

### 4.5 Disadvantages and risks

-   Requires entity lifecycle, component storage, query and system
    scheduling infrastructure.
-   Behaviour is distributed across systems, which can make debugging
    and navigation less intuitive.
-   Cross-entity relationships need deliberate modelling.
-   Frequent structural changes (adding/removing components) can be
    expensive in some storage designs.
-   Query and scheduling semantics can become complex.
-   ECS is not automatically faster; storage layout, query
    implementation, workload and compiler behaviour matter.
-   It may be excessive for small applications or a handful of complex
    domain objects.

### 4.6 ECS storage strategies

The ECS model does not dictate one storage layout. Research and
prototype at least these options.

#### A. Sparse component pools

Each component type has a storage pool indexed or mapped by entity ID.

**Benefits** - Straightforward component add/remove. - Components of one
type can be stored compactly. - Queries can start from the smallest or
most selective component pool.

**Costs** - Joining multiple component pools can require indirection and
lookup. - Iteration over matching entities may not be as cache-friendly
as archetype chunks. - Entity-to-component mapping needs careful design.

#### B. Archetype storage

An archetype represents a particular set of component types. Entities
with the same component signature are stored together, often in chunks.

**Benefits** - Efficient iteration over entities with the same component
layout. - Component columns can be contiguous. - Queries can match
archetypes rather than checking every entity individually.

**Costs** - Adding or removing a component may move an entity to another
archetype. - Many unique component combinations can create many
archetypes. - Structural changes and chunk management require more
sophisticated infrastructure.

#### C. Hybrid storage

A hybrid may use archetype storage for common, stable component
combinations and sparse pools or special storage for unusual or
frequently changing data.

**Benefits** - Can balance iteration speed and structural-change
costs. - Allows specialised storage for particular component types.

**Costs** - More implementation complexity. - More difficult
consistency, query and debugging rules.

**Recommendation:** Build a small benchmarkable prototype before
choosing a default. Do not expose the storage strategy as a permanent
language-level semantic rule.

### 4.7 ECS semantics that must be specified

-   Entity ID validity and generation/version handling.
-   Component uniqueness: normally at most one component of a given type
    per entity, unless explicitly designed otherwise.
-   Add, replace, update and remove semantics.
-   Behaviour when an entity is destroyed.
-   Query inclusion and exclusion rules.
-   Whether query iteration order is guaranteed.
-   Whether entities can be structurally modified during system
    iteration.
-   Deferred command buffers or equivalent for safe structural changes.
-   System ordering and dependencies.
-   Event/message handling.
-   Relationship/reference representation.
-   Ownership, borrowing, lifetime and destruction rules for component
    data.
-   Thread-safety and parallel system execution rules.

### 4.8 Appropriate Fusion use cases

-   Games and simulations.
-   Large populations of agents or objects.
-   Automation and logistics simulations.
-   Worlds with dynamically changing capabilities.
-   Workloads where many records share a component layout and are
    processed in batches.

------------------------------------------------------------------------

## 5. DOD --- Data-Oriented Design

### 5.1 Definition

DOD starts with the work the program must perform, then chooses data
structures and memory layouts that make that work efficient.

Instead of beginning with "What objects should I create?", ask:

-   Which data is read together?
-   Which data is modified together?
-   How many records are processed?
-   What is the iteration pattern?
-   Can data be contiguous?
-   Can operations be vectorised or parallelised?
-   What is the cost of indirection and cache misses?

DOD is a design approach, not a single language feature or mandatory
architecture.

### 5.2 Array of Structures (AoS) and Structure of Arrays (SoA)

**AoS --- Array of Structures**

``` c
struct Particle {
    float x;
    float y;
    float vx;
    float vy;
};

Particle particles[1000];
```

Each particle's fields are grouped together.

This can be convenient when most operations use most fields of one
particle.

**SoA --- Structure of Arrays**

``` c
float x[1000];
float y[1000];
float vx[1000];
float vy[1000];
```

Each field is stored in its own array.

This can be useful when an operation processes one field across many
particles, because the relevant values are contiguous.

Neither layout is universally best. The correct choice depends on the
workload, access pattern, CPU, compiler and data size.

### 5.3 Advantages

-   Can improve cache locality and reduce unnecessary memory traffic.
-   Makes bulk processing more natural.
-   Can help compilers generate SIMD/vector instructions.
-   Can reduce per-record allocation and pointer chasing.
-   Can improve predictability and throughput for large datasets.
-   Can make parallel processing easier when data partitions are
    independent.

### 5.4 Disadvantages and risks

-   Data structures may be less intuitive to model.
-   SoA can be awkward when code frequently needs all fields of one
    record.
-   Maintaining relationships between separate arrays requires care.
-   Reallocation and resizing policies matter.
-   Optimising for one workload can make another workload slower.
-   Premature low-level optimisation can increase complexity without
    measurable benefit.
-   Parallel processing still requires correct synchronisation and race
    prevention.

### 5.5 DOD techniques relevant to Fusion

-   AoS, SoA and Array of Structures of Arrays (AoSoA).
-   Contiguous arrays and slices.
-   Chunked storage.
-   Memory pools and arenas.
-   Explicit alignment where useful.
-   Reduced pointer chasing.
-   Batching and loop fusion.
-   SIMD/vectorisation.
-   Data prefetching where justified.
-   Parallel partitioning.
-   Avoiding unnecessary copies and allocations.
-   Profiling-guided layout selection.

These should be introduced incrementally. Do not expose every low-level
technique as a language feature.

### 5.6 Appropriate Fusion use cases

-   ECS component storage and iteration.
-   Physics and particle simulation.
-   Image/audio processing.
-   Numerical and scientific computing.
-   Large data transformations.
-   Server workloads that process many similar records.
-   Compiler/runtime internals.

------------------------------------------------------------------------

## 6. How the three approaches work together

Consider a simulation containing 100,000 moving entities.

### OOP layer

Use objects for high-level concepts and APIs:

-   `World`
-   `Scene`
-   `AssetManager`
-   `SaveGame`
-   `SimulationController`

These objects manage the application and its services.

### ECS layer

Represent the simulated entities:

-   Entity IDs.
-   Position components.
-   Velocity components.
-   Health components.
-   Resource components.
-   Systems that process queries.

### DOD layer

Choose efficient storage and processing:

-   Store common component data contiguously.
-   Iterate over matching entities in batches.
-   Avoid unnecessary allocations during simulation.
-   Use profiling to identify expensive queries and systems.
-   Consider vectorisation and parallel execution where safe.

The combination is not "OOP versus ECS versus DOD". It is a separation
of concerns at different levels.

------------------------------------------------------------------------

## 7. Proposed Fusion architecture

### 7.1 Guiding principle

**Do not make the meaning of Fusion configurable. Make the
implementation strategy configurable.**

The source-level meaning of an entity, component, system, object or
array should remain stable. The compiler/runtime may select different
valid storage and execution strategies.

### 7.2 Layer responsibilities

  ------------------------------------------------------------------------------------
  Layer                   Responsibility          Example
  ----------------------- ----------------------- ------------------------------------
  Language core           Types, functions,       `struct Position`
                          modules, generics,      
                          ownership, references   

  OOP capabilities        Encapsulation, methods, `World.update()`
                          interfaces, composition 

  ECS library/runtime     Entity IDs, component   `world.add(entity, Position(...))`
                          registration, storage,  
                          queries, systems        

  DOD facilities          Arrays, slices, layout  SoA component storage
                          and batch processing    

  Compiler backend        Lowering, optimisation, C backend initially
                          code generation         

  Runtime                 Allocation, scheduling  ECS world storage
                          and storage support     
  ------------------------------------------------------------------------------------

### 7.3 Library-first recommendation

Start ECS as a Fusion library backed by a small runtime implementation
where necessary.

Advantages:

-   Tests Fusion's existing language features.
-   Avoids prematurely committing to ECS keywords.
-   Keeps ECS optional for ordinary applications.
-   Allows alternative ECS implementations.
-   Provides real use cases for generics, types, collections, ownership
    and modules.

Only promote a construct into the language after repeated evidence that
library-level implementation is insufficient or substantially harms
safety, usability or optimisation.

### 7.4 Possible API shape

Illustrative pseudocode only:

``` text
component Position
    float x
    float y

component Velocity
    float x
    float y

component Health
    int current
    int maximum

world GameWorld

entity player = GameWorld.create()

GameWorld.add(player, Position(10, 20))
GameWorld.add(player, Velocity(1, 0))
GameWorld.add(player, Health(100, 100))

system MovementSystem
    query Position, Velocity
    update each
        // Apply velocity to position
```

Alternative library-style API, if Fusion's syntax does not support
declarative ECS blocks:

``` text
world = World.create()

player = world.createEntity()

world.add(player, Position(10, 20))
world.add(player, Velocity(1, 0))
world.add(player, Health(100, 100))

world.query(Position, Velocity)
```

Do not implement both syntax styles before evaluating the existing
grammar and the clarity of the library API.

------------------------------------------------------------------------

## 8. Memory management, ownership and safety

This section is especially important for Fusion.

ECS and DOD can create storage patterns that differ from ordinary
individually allocated objects. They must fit Fusion's memory-safety
model rather than bypass it.

### 8.1 Required design principles

-   Entity IDs should not be raw pointers into component storage.
-   Use generation/version counters to detect stale entity handles after
    ID reuse.
-   Component references must not silently remain valid after a
    structural operation relocates their storage.
-   Define whether query iteration yields copies, references or scoped
    borrows.
-   Prevent unsafe aliasing when multiple systems mutate overlapping
    data.
-   Define destruction and cleanup for components that own resources.
-   Make deferred structural changes explicit.
-   Ensure parallel systems cannot create data races through shared
    component access.
-   Keep unsafe escape hatches explicit and isolated.

### 8.2 Structural changes and reference invalidation

In archetype ECS, adding or removing a component can move an entity
between storage groups. A pointer or reference to its previous component
location may become invalid.

Therefore:

-   Do not let component references outlive the iteration/borrow scope
    unless the storage guarantees stability.
-   Use entity handles for long-lived identity.
-   Use controlled access APIs for component retrieval and mutation.
-   Consider command buffers for changes requested during system
    iteration.

### 8.3 Ownership questions

Claude Code should document how ECS components interact with Fusion's
ownership model:

-   Are components value types, reference types, or either?
-   Can a component own heap allocations?
-   Are components copied when an entity moves between archetypes?
-   Can components contain references to other entities?
-   Who destroys resources owned by a component?
-   Can a system retain a reference after its update ends?
-   How do arenas and region-based allocation interact with world
    lifetime?

Do not assume that all components are trivially copyable.
Resource-owning components need explicit move, clone and destruction
semantics.

------------------------------------------------------------------------

## 9. Concurrency and system scheduling

ECS systems provide a useful basis for analysing data access, but
parallel execution must be designed explicitly.

A system should declare, or allow the compiler/runtime to determine:

-   Component types it reads.
-   Component types it writes.
-   Resources/services it reads or writes.
-   Structural changes it may request.
-   Whether it has external side effects.

Example access declarations:

``` text
system Movement
    reads Velocity
    writes Position

system HealthRegeneration
    reads Regeneration
    writes Health

system RenderPreparation
    reads Position, Renderable
```

If two systems write disjoint component data, they may be candidates for
parallel execution. If one writes data another reads, an ordering or
synchronisation dependency may be required.

This is an opportunity for Fusion's concurrency model, but it is not a
reason to automatically run every system in parallel.

### Recommended initial policy

1.  Implement deterministic, single-threaded execution first.
2.  Record read/write access metadata.
3.  Detect obvious conflicts.
4.  Add explicit system ordering.
5.  Add parallel execution only after ownership and borrowing rules can
    enforce safe access.
6.  Test determinism and race freedom.

------------------------------------------------------------------------

## 10. Compiler and backend implications

Fusion currently has a C-based compilation path. That provides a
practical first implementation target.

### 10.1 OOP lowering

Depending on Fusion's existing semantics, possible lowering strategies
include:

-   Structs for value-like object data.
-   C structs plus generated functions for methods.
-   Function tables for dynamic dispatch.
-   Direct calls for statically resolved methods.
-   Explicit runtime metadata only where required.

### 10.2 ECS lowering

A first ECS library could lower to:

-   Entity ID and generation arrays.
-   Component pools.
-   Type metadata and component registration.
-   Query functions.
-   Generated or generic iteration functions.
-   System update functions.
-   Optional command buffers.

The first prototype should favour correctness and inspectability over
sophisticated storage.

### 10.3 DOD lowering and optimisation

Potential opportunities:

-   Contiguous component arrays.
-   Loop simplification and inlining.
-   Bounds-check elimination when proven safe.
-   Alias analysis.
-   Vectorisation.
-   Batching.
-   Allocation elimination.
-   Cache-friendly iteration.

Do not promise a particular optimisation from source syntax alone.
Confirm the generated C and benchmark the executable.

### 10.4 Configuration

A project configuration could eventually select implementation
strategies, for example:

``` json
{
  "ecs": {
    "enabled": true,
    "storage": "sparse",
    "execution": "single-threaded"
  },
  "optimization": {
    "level": "release",
    "vectorization": "auto"
  }
}
```

This is an illustrative configuration proposal, not a recommendation to
add these exact keys immediately. Configuration should select valid
implementation strategies, not alter the program's observable semantics.

------------------------------------------------------------------------

## 11. Performance: what should actually be measured?

Do not use "ECS is faster" or "DOD is faster" as an acceptance
criterion.

Create comparable workloads and measure:

  Metric                                  Why it matters
  --------------------------------------- -------------------------------------
  Total execution time                    Overall performance
  Entities/records processed per second   Throughput
  Memory usage                            Storage overhead
  Allocation count                        Allocation pressure
  Bytes allocated                         Allocation volume
  Query time                              ECS query efficiency
  Structural-change time                  Cost of adding/removing components
  Cache misses                            Memory locality
  Branch mispredictions                   Control-flow efficiency
  Compilation time                        Developer/build experience
  Binary size                             Deployment cost
  Parallel scaling                        Benefit and overhead of concurrency

### Suggested benchmark workloads

1.  Iterate and update positions for many entities.
2.  Query entities with two and then five components.
3.  Add and remove components frequently.
4.  Spawn and destroy entities in batches.
5.  Compare AoS and SoA processing.
6.  Compare sparse pools and archetype storage.
7.  Process data with mostly reads versus frequent writes.
8.  Run a workload with resource-owning components.
9.  Compare single-threaded and parallel systems.
10. Compare equivalent OOP, ECS and direct-array implementations.

Use release builds, repeat measurements, report machine/compiler
settings, and avoid drawing conclusions from one run.

------------------------------------------------------------------------

## 12. Implementation roadmap

The roadmap is deliberately staged. Claude Code should inspect the
repository and current feature status before changing files or
implementing anything.

### Phase 0 --- Repository and language audit

-   Inspect current language specification and feature registry.
-   Inspect type, struct, function, method, module, generic and
    collection support.
-   Inspect ownership, copying, borrowing, destruction and memory
    allocation.
-   Inspect C backend lowering and generated-code conventions.
-   Identify what OOP capabilities already exist.
-   Identify missing capabilities required for a library-based ECS.
-   Record findings; do not duplicate existing features.

**Deliverable:** `research/oop-ecs-dod-audit.md`

### Phase 1 --- OOP capability map

-   Map current Fusion constructs to OOP concepts.
-   Identify missing encapsulation, interface, composition or dispatch
    capabilities.
-   Distinguish language gaps from library gaps.
-   Propose only the smallest necessary changes.

**Deliverable:** OOP capability matrix and any focused proposals.

### Phase 2 --- DOD experiments

-   Implement small AoS and SoA examples using existing Fusion features.
-   Inspect generated C.
-   Benchmark representative loops.
-   Document limitations in arrays, slices, alignment, allocation and
    compiler optimisation.
-   Do not add premature syntax.

**Deliverable:** DOD examples, benchmark harness and findings.

### Phase 3 --- Minimal ECS prototype

Start with the smallest useful feature set:

-   Entity creation and destruction.
-   Generation-safe entity handles.
-   Component registration.
-   Add, get, update and remove component operations.
-   Basic queries.
-   Single-threaded systems.
-   Clear structural-change rules.

Start with one storage strategy. Sparse pools are a reasonable first
prototype because they are conceptually straightforward, but compare
them with archetype storage before making a long-term choice.

**Deliverable:** Working ECS library prototype and tests.

### Phase 4 --- ECS storage comparison

-   Implement or prototype a second storage strategy.
-   Compare sparse pools, archetype chunks and, if justified, hybrid
    storage.
-   Benchmark iteration and structural changes.
-   Measure memory overhead.
-   Choose defaults based on actual workloads.

**Deliverable:** Storage decision record.

### Phase 5 --- Safety integration

-   Integrate ECS access with ownership and borrowing.
-   Specify component move/copy/destruction behaviour.
-   Prevent invalid references after structural changes.
-   Define safe system access declarations.
-   Add tests for stale handles and conflicting access.

**Deliverable:** ECS memory-safety specification and tests.

### Phase 6 --- Concurrency

-   Add system read/write metadata.
-   Build dependency analysis.
-   Add deterministic scheduling.
-   Add parallel execution only when safe.
-   Test race freedom and repeatability.

**Deliverable:** Concurrency design and benchmark results.

### Phase 7 --- Compiler optimisation

-   Profile generated C and executable behaviour.
-   Improve hot-path code generation.
-   Evaluate vectorisation and batching.
-   Add compiler features only where measured evidence supports them.

**Deliverable:** Performance report and targeted compiler improvements.

### Phase 8 --- Documentation and release readiness

-   Write user documentation and examples.
-   Document trade-offs and when not to use ECS.
-   Add regression tests.
-   Update the feature registry and project documentation.
-   Record deferred work separately.

**Deliverable:** Stable documentation and release checklist.

------------------------------------------------------------------------

## 13. Testing requirements

### OOP

-   Encapsulation and visibility.
-   Method dispatch.
-   Interface conformance.
-   Composition.
-   Value/reference semantics.
-   Copy and destruction behaviour.

### ECS

-   Entity creation and destruction.
-   Stale ID detection after reuse.
-   Duplicate component handling.
-   Component add/remove/replace.
-   Query inclusion and exclusion.
-   Empty query results.
-   Entity movement between storage groups, if applicable.
-   Structural changes during iteration.
-   Component resource cleanup.
-   Deterministic system order.
-   Conflicting system access.

### DOD

-   AoS and SoA correctness.
-   Array bounds and slice safety.
-   Alignment correctness.
-   Bulk operation correctness.
-   Vectorised versus scalar result equivalence.
-   Allocation and lifetime correctness.
-   Benchmark repeatability.

### Cross-cutting

-   Debug and release builds.
-   C compiler compatibility.
-   Generated C inspection.
-   Memory-safety checks.
-   Regression tests for existing Fusion features.
-   Example build suite.

------------------------------------------------------------------------

## 14. Design decisions to leave open

Claude Code must not silently decide these on the first implementation
pass.

1.  Whether Fusion needs any new OOP syntax.
2.  Whether ECS should eventually have dedicated syntax.
3.  Whether components must be plain data or may contain methods.
4.  Whether one entity may hold multiple components of the same type.
5.  Sparse, archetype or hybrid storage as the long-term default.
6.  Whether query iteration order is deterministic.
7.  Whether structural changes are immediate or deferred.
8.  How component references interact with borrowing and lifetimes.
9.  Whether systems are functions, registered procedures or declarative
    blocks.
10. How system dependencies and ordering are expressed.
11. Whether ECS scheduling belongs in the language, library or runtime.
12. How much layout control should be exposed to programmers.
13. Whether users can define custom component storage.
14. Whether parallel ECS execution is a core feature or optional runtime
    capability.

Every decision should include alternatives, trade-offs, a rationale and
tests.

------------------------------------------------------------------------

## 15. Research references and further reading

The following are starting points. They cover different aspects of the
subject; none should be treated as a complete specification for Fusion.

### OOP and programming language concepts

1.  **Alan Kay --- The Early History of Smalltalk (1993).** Historical
    context for object-oriented programming and message-oriented
    design.\
    https://doi.org/10.1145/154766.155364

2.  **MIT OpenCourseWare --- Introduction to Computer Science and
    Programming in Python.** Useful general grounding in abstraction,
    data and program structure.\
    https://ocw.mit.edu/

3.  **Robert C. Martin --- Composition over Inheritance.** A widely
    discussed design principle; use it as a design perspective, not an
    absolute rule.\
    https://www.google.com/search?q=Robert+C.+Martin+composition+over+inheritance

### ECS and game architecture

4.  **Unity Entities documentation.** A concrete production ECS
    implementation, including entities, components, systems, queries,
    baking and execution concepts. Unity's implementation is one design,
    not the definition of all ECS systems.\
    https://docs.unity3d.com/Packages/com.unity.entities@latest

5.  **EnTT documentation.** A C++ entity-component-system library useful
    for studying registry, storage, views and groups.\
    https://github.com/skypjack/entt

6.  **Flecs documentation.** An ECS framework with queries,
    relationships, hierarchies, pipelines and reflection.\
    https://www.flecs.dev/

7.  **Bevy ECS documentation.** A Rust ECS implementation with
    archetypes, queries, resources, scheduling and change detection.\
    https://docs.rs/bevy_ecs/latest/bevy_ecs/

8.  **ECS FAQ.** A community-maintained explanation of common ECS
    concepts and design questions. Treat it as introductory material and
    verify implementation details against framework documentation.\
    https://github.com/SanderMertens/ecs-faq

### DOD, memory and performance

9.  **Mike Acton --- Data-Oriented Design and C++.** A well-known
    presentation explaining why data layout and access patterns matter.\
    https://www.youtube.com/results?search_query=Mike+Acton+Data+Oriented+Design+and+C%2B%2B

10. **Game Programming Patterns --- Data Locality.** An accessible
    explanation of cache locality and the cost of scattered data.\
    https://gameprogrammingpatterns.com/data-locality.html

11. **Intel --- Optimization Reference Manual.** Hardware-oriented
    reference for memory hierarchy, vectorisation and performance
    analysis.\
    https://www.intel.com/content/www/us/en/developer/articles/technical/intel-sdm.html

12. **Agner Fog --- Optimizing software in C++.** Detailed practical
    material on instruction execution, memory and optimisation.\
    https://www.agner.org/optimize/

13. **LLVM documentation --- Vectorizers.** Useful for understanding
    loop and SLP vectorisation opportunities in a compiler backend.\
    https://llvm.org/docs/Vectorizers.html

14. **Structure of Arrays and Array of Structures.** Background reading
    on the common layout trade-off.\
    https://en.wikipedia.org/wiki/AoS_and_SoA

### Memory safety and concurrency

15. **The Rustonomicon.** Advanced reference for ownership, aliasing,
    unsafe code and memory-safety concerns relevant to ECS storage.\
    https://doc.rust-lang.org/nomicon/

16. **Rust --- The Rust Programming Language: Fearless Concurrency.**
    Introductory discussion of safe concurrency and data races.\
    https://doc.rust-lang.org/book/ch16-00-concurrency.html

17. **Herb Sutter --- The C++ Core Guidelines.** Useful design guidance
    on resource management, interfaces, ownership and concurrency.\
    https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines

------------------------------------------------------------------------

## 16. Instructions for Claude Code

Treat this document as a research and architecture brief, **not
permission to implement every idea immediately**.

### First task: inspect and report

1.  Read the Fusion project instructions and current language
    specification.
2.  Read the feature registry and current task/backlog documents.
3.  Inspect the existing compiler, type system, collections, memory
    model and C backend.
4.  Identify which OOP capabilities already exist.
5.  Identify what ECS can be built using existing Fusion features.
6.  Identify DOD experiments that can be performed without language
    changes.
7.  Identify safety and lifetime constraints.
8.  Produce a gap analysis and staged implementation proposal.

### Constraints

-   Do not rewrite existing language semantics.
-   Do not introduce duplicate features.
-   Do not add keywords before demonstrating that library-level design
    is inadequate.
-   Do not change the compiler/backend without tests.
-   Do not assume C# syntax in examples is valid Fusion syntax.
-   Do not claim performance improvements without benchmarks.
-   Preserve the project's existing naming, documentation and
    task-tracking conventions.
-   Keep experimental work isolated and reversible.
-   Update the feature registry and task documents only in accordance
    with the repository's established process.

### Expected first response from Claude Code

Provide:

-   Current implementation status.
-   Existing features that already support OOP.
-   Missing features, if any.
-   ECS library feasibility.
-   DOD experiment feasibility.
-   Memory-safety and ownership risks.
-   Recommended first prototype.
-   Files that would need to change.
-   Tests required.
-   Decisions that require the maintainer's approval.

**Do not begin a broad implementation until the audit and proposal have
been reviewed.**

------------------------------------------------------------------------

## 17. Final recommendation

For Fusion, the strongest long-term design is not to force every program
into one paradigm.

-   Use **OOP** when encapsulated objects and domain abstractions make
    the code clearer.
-   Use **ECS** when entities need flexible combinations of
    independently reusable data and capabilities.
-   Use **DOD** when memory layout and processing patterns materially
    affect performance.

Keep the language core coherent. Let libraries provide optional
architectures. Let the compiler and runtime optimise implementations
while preserving the same observable program behaviour.

The first practical milestone should be a repository audit, followed by
a small ECS prototype and separate AoS/SoA benchmarks. That will
establish which capabilities Fusion already has and which additions are
genuinely justified.


---

## 18. Additional research findings (December 2026)

A targeted source review surfaced a particularly relevant 2026 paper:

18. **Anisha Tasnim and Tian Zhao — The Essence of Entity Component System (2026).**  
    ACM/SIGAPP Symposium on Applied Computing (SAC '26). The paper formalises an archetype ECS model, including entity creation, component composition, system execution and archetype migration. It also reports an experimental comparison using a Tower Defense simulation. This is useful for Fusion because it treats ECS semantics and correctness as research topics, rather than only as a game-engine implementation technique. Its performance findings are specific to the paper's workloads and implementation; they should not be treated as proof that archetype ECS always outperforms other designs.  
    https://doi.org/10.1145/3748522.3779910  
    Open paper: https://boyang.cs.uwm.edu/publication/sac2026_ECS.pdf

19. **Unity — ECS concepts.**  
    A concise description of the separation between entity identity, component data and systems that transform that data. Its archetype documentation is useful for understanding one common storage model.  
    https://docs.unity.cn/Packages/com.unity.entities@0.50/manual/ecs_core.html

20. **Flecs — ECS FAQ.**  
    A practical explanation of sparse sets, archetypes, component storage, cache lines, locality, SIMD and related terminology. Useful as a design-question checklist, though it is maintained alongside a particular ECS ecosystem.  
    https://www.flecs.dev/ecs-faq/

21. **Unity — Introduction to the Data-Oriented Technology Stack.**  
    A broader guide connecting ECS with memory allocation, CPU caches, multithreading, collections and compiler support. Useful for understanding that a production data-oriented stack includes more than an ECS data model.  
    https://activation.unity3d.com/resources/introduction-to-dots-ebook?isGated=false

### What this adds to the Fusion proposal

- Treat ECS semantics as something that can be specified and tested: entity identity, component composition, system execution and structural migration should have explicit rules.
- Keep storage implementation separate from those semantics. An archetype implementation is one option, not the definition of ECS.
- Benchmark the actual Fusion workload. The 2026 paper is a useful research lead, not a universal performance guarantee.
- Treat DOD as broader than ECS: data locality, cache behaviour, memory allocation, vectorisation and bulk processing also matter in non-ECS code.
