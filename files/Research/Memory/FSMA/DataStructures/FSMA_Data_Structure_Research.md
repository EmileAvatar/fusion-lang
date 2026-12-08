# FSMA — Data Stack, Memory Layout and Data Structure Research

**Project:** Fusion programming language  
**Research area:** FSMA (Fusion Structured Memory Architecture)  
**Status:** Research and design input — not an implementation specification  
**Written by:** ChatGPT, for the user (2026-12-08) - a research brief, input not decisions (CLAUDE.md Rule 3c); FEATURES R11.16  
**Purpose:** Provide Claude Code with a consolidated research brief for investigating how Fusion should represent, allocate, access, grow and reclaim data in memory.

---

## 1. Purpose and design intent

This document consolidates research notes about Goose's memory model, CPU memory locality, compiler-driven allocation, data structures, physical memory layouts and the proposed Fusion Structured Memory Architecture (FSMA).

The goal is not to copy Goose or reproduce the memory model of another language. The goal is to use existing language implementations, data structures and hardware behaviour as evidence when designing Fusion's own configurable memory-management architecture.

The research should help answer:

1. How do existing languages and compilers represent data in RAM?
2. How do allocators reserve, grow, reuse and release memory?
3. Why does contiguous memory often perform well on modern CPUs?
4. Which physical layouts suit different data access and mutation patterns?
5. How can the compiler select and configure memory regions?
6. How can Fusion safely support arrays, maps, trees, graphs, strings, scientific data and application-specific structures?
7. Which policies should be compile-time decisions, runtime settings or developer overrides?
8. How should these choices be benchmarked against established implementations?

### 1.1 Critical design clarification: Data Stack kinds are examples, not fixed types

**The proposed Data Stack kinds in the existing FSMA notes are illustrative examples and design patterns. They are not a definitive, closed list of Data Stack types.**

Names such as:

- `Single`
- `Mixed`
- `Scoped`
- `General`
- `String`
- `Type`

describe possible configurations, allocation behaviours, ownership patterns or usage profiles. They must not become hard-coded restrictions that dictate which data structures can be stored in which stack.

The central design principle is:

> **FSMA must be configurable to host all kinds of data and data structures. The settings and policies applied to a Data Stack determine how it behaves. The example stack kinds illustrate possible configurations; they do not define the limits of the architecture.**

For example, an array, tree or graph should not be prohibited from using a particular stack merely because its name suggests a different purpose. The correct choice depends on configuration and requirements such as:

- Allocation strategy.
- Ownership and lifetime.
- Growth policy.
- Page or block layout.
- Slot reuse.
- Alignment.
- Reference and handle representation.
- Mutation patterns.
- Access patterns.
- Concurrency.
- Reset or destruction policy.
- Memory profile and target hardware.

A graph could use a contiguous region, a paged region, a slot-based region or several coordinated regions. A tree could use an array representation, offsets, handles or pointers. The stack configuration and the data structure representation are separate design decisions.

The compiler should be able to select a suitable configuration, while the language/runtime should expose safe configuration options where appropriate.

### 1.2 Keep three decisions independent

FSMA should explicitly separate:

1. **Data representation** — how the information is physically arranged in RAM.
2. **Memory allocation** — which region/page/stack obtains the bytes and how it grows or reuses them.
3. **Ownership and lifetime** — who owns the data, who may access it, and when it can be reclaimed.

These decisions interact, but they are not the same thing.

A Data Stack is an allocation and lifetime-management facility. It should not need to understand every semantic detail of every data structure.

---

## 2. Existing FSMA concept and source notes

The current `FSMA.md` research note describes:

- The Primary Stack as execution frames and locals.
- The Heap as a container of Data Stacks, rather than one undifferentiated pool of random allocations.
- A Memory Manager that creates, grows, tracks and releases Data Stacks.
- Ownership as the authority that determines lifetime; FSMA determines where an object lives.
- Resetting or destroying a stack as separate release choices.
- FULL, STATIC and REGISTER-ONLY memory profiles.

It also contains example Data Stack patterns and proposed rules. Those rules are research proposals, not final decisions.

### 2.1 Existing example patterns (not definitive)

| Example pattern | Illustrative behaviour | Possible use |
|---|---|---|
| Single — frame objects | Bump allocation; release with frame | Short-lived related objects |
| Single — typed ownership | Bump allocation; one type and its children | A collection of related records |
| Mixed | Reusable slots/blocks; holes can be reused | Independently removed or replaced objects |
| Scoped | Bump allocation; reset at scope/frame/loop end | Temporary work |
| General | Size-class free lists; individual release | General-purpose allocations |
| String Pool | Interned/reused strings | Shared string values |
| Type Pool | Named typed pool with child data | Named collections of a type |

These are examples for exploring configuration. They should not be treated as a mandatory taxonomy or as a one-to-one mapping from data structure to stack kind.

### 2.2 Existing FSMA proposals to keep visible during research

The existing FSMA notes include these proposals:

- Ownership remains primary; a Data Stack decides where an object lives.
- Every Data Stack has an owner, such as a frame, object, service or program.
- A longer-lived stack must not retain a reference into a shorter-lived stack.
- Values that escape a shorter-lived region may need to be allocated in the longer-lived region from the start.
- Borrowed data from a service stack must not outlive the request.
- A service may own its Data Stacks, with its worker being the allocator.
- Hot-path stacks may be created during setup and prevented from growing while the service runs.
- Reusable slots may use generation-checked handles.
- Moving a value between services may move a dedicated page or copy the value, depending on layout and ownership.
- GC roots must be registered if a GC-managed strategy is supported.
- Per-thread/per-service managers may avoid global allocator contention.

These are research proposals. Do not silently promote them to accepted language rules.

### 2.3 Memory profiles

| Profile | Intended memory environment | Possible FSMA behaviour |
|---|---|---|
| FULL | Stack and dynamically managed memory available | Configurable Data Stacks and pages |
| STATIC | Fixed RAM; no general heap allocation | Regions sized or bounded at compile time |
| REGISTER-ONLY | Very constrained device with registers/ROM and no ordinary RAM allocation | Values assigned to registers or ROM where possible |

The target profile should influence which allocation strategies are available. It should not change the logical meaning of a data structure.

---

## 3. Goose: compiler-planned regions and bump allocation

The supplied Goose reference describes a language designed around compiler-planned stacks/regions rather than conventional per-object heap allocation.

The key ideas in the supplied notes are:

- New data is allocated by advancing a pointer.
- A region can be reclaimed in one operation when its owner finishes.
- The compiler tracks ownership and rejects references that could outlive their owner.
- Related data can be packed into a compact region.
- Existing data does not have to move when a new page is added, if growth uses stable/chained pages.
- The design can be effective for nested, variable-sized records, parsers, trees and game data.
- Its benchmark results are project-reported and workload-dependent; they should not be treated as universal proof of superiority.

### 3.1 Conventional individual heap allocations

A conventional program may allocate related objects separately:

```cpp
Customer* customer = new Customer();
Order* order = new Order();
Item* item = new Item();
```

Conceptually, the allocator must find suitable free space for each allocation, account for metadata and alignment, return addresses, and later reclaim the blocks.

The objects may be far apart in memory. This is not guaranteed, but it is a possible layout.

The costs can include:

- Allocation/deallocation bookkeeping.
- Metadata and alignment overhead.
- Fragmentation.
- More pointer indirection.
- Less predictable cache locality.
- Synchronisation in a shared allocator.

**Important:** heap memory is not inherently slow. A contiguous array allocated on the heap can be cache-friendly. The important variables are physical layout, locality, indirection and allocation behaviour — not simply whether the bytes came from the heap.

### 3.2 Bump allocation

A bump allocator manages a memory region using a current offset/pointer.

Simplified C illustration:

```c
#include <stddef.h>
#include <stdint.h>

typedef struct {
    unsigned char *memory;
    size_t capacity;
    size_t used;
} DataStack;

void *data_stack_allocate(DataStack *stack, size_t size) {
    if (size > stack->capacity - stack->used) {
        return NULL;
    }

    void *result = stack->memory + stack->used;
    stack->used += size;
    return result;
}
```

This is only a teaching example. A production implementation must handle:

- Alignment and padding.
- Integer overflow.
- Page boundaries.
- Allocation failure.
- Capacity limits.
- Thread/service ownership.
- Debugging and diagnostics.
- Optional zero-initialisation.
- Instrumentation and profiling.

The basic operation is advancing the allocation position. It does not need to search a free list for every allocation.

### 3.3 Reset versus destroy

Two different operations should be modelled:

- **Reset:** keep the backing memory and reset its allocation position so it can be reused.
- **Destroy:** release the backing pages/region to the underlying allocator or operating system.

A reset can be very cheap, but only when all objects in the region have compatible lifetimes and no references remain in use.

### 3.4 Growing without invalidating existing references

If a region is one reallocatable block, growing it may move the block and invalidate raw pointers.

A possible alternative is a chain of stable pages:

```text
Data Stack
  ├── Page 1  (existing addresses remain stable)
  ├── Page 2  (new allocations)
  └── Page 3  (new allocations)
```

The manager allocates another page when the current page is full. Existing pages remain at their original addresses.

This is a candidate strategy for Fusion, not a claim that every Goose internal implementation uses precisely this layout.

Research and compare:

- One contiguous expandable block.
- Chained pages.
- Fixed-size pages.
- Variable-size pages.
- Segmented arrays.
- Indirection through handles.
- Copy-on-growth with reference updating (if a safe representation can support it).

The design must consider both address stability and traversal performance.

---

## 4. CPU memory access and locality

A CPU operates on addresses and bytes. It does not understand high-level concepts such as Customer, Order, Tree or Graph.

Physical layout influences how efficiently the CPU can fetch and process data.

### 4.1 Contiguous arrays

Example:

```c
int numbers[8] = {
    10, 20, 30, 40,
    50, 60, 70, 80
};
```

Assuming 4-byte integers, element `i` is located at:

```text
address = base_address + (i * 4)
```

This supports direct indexed access and predictable sequential traversal.

### 4.2 Cache hierarchy

A simplified hierarchy:

```text
CPU registers
    ↓
L1 cache
    ↓
L2 cache
    ↓
L3 cache (if present)
    ↓
Main memory (RAM)
```

Illustrative latency ranges only; actual values vary substantially by CPU, cache design, memory configuration and workload:

| Storage | Approximate latency |
|---|---:|
| CPU register | Sub-nanosecond equivalent |
| L1 cache | Around 1 ns |
| L2 cache | Around 3–5 ns |
| L3 cache | Around 10–20 ns |
| Main RAM | Around 60–120 ns |

Do not use these values as fixed compiler constants. Benchmark target hardware.

### 4.3 Cache lines and spatial locality

Modern CPUs transfer memory in cache-line-sized units. A common cache line size is 64 bytes, although this is architecture-dependent.

If a program reads one 4-byte integer, the CPU may fetch the cache line containing it. That line can also contain neighbouring array elements.

When the program reads the next element, it may already be cached.

This is **spatial locality**.

Sequential access can also allow hardware prefetchers to fetch upcoming cache lines before the program explicitly requests them.

### 4.4 Pointer chasing

A linked structure can require the CPU to:

1. Read a node.
2. Obtain its next pointer.
3. Fetch the next node.
4. Repeat.

If nodes are scattered, each step may cause a cache miss. The next address may not be known until the current node is read.

This is commonly called pointer chasing.

The important distinction:

- Contiguous arrays commonly provide strong locality.
- Pointer-heavy structures can have poorer locality.
- Heap allocation itself is not the cause; a heap-allocated contiguous array can still be fast.
- A pointer-based structure whose nodes happen to be close together may perform better than one whose nodes are scattered.

### 4.5 Complexity is not the whole performance story

Big-O complexity describes growth in operation count, not the complete cost of memory access.

For example:

- A linked-list insertion can be O(1) when the target node is already known.
- Finding that node can be O(n).
- Array insertion in the middle is O(n) because elements shift.
- Yet a compact array can outperform a linked list for many real workloads due to cache locality and lower per-element overhead.

Fusion's catalogue should record both algorithmic complexity and physical access characteristics.

---

## 5. Compiler responsibilities and allocation pipeline

The Fusion compiler should analyse the program and determine suitable memory configuration, while the runtime Memory Manager performs the required operations.

### 5.1 Proposed pipeline

```mermaid
flowchart TD
    A[Fusion source code] --> B[Type and ownership analysis]
    B --> C[Lifetime and escape analysis]
    C --> D[Memory layout planning]
    D --> E[Select/configure allocation region]
    E --> F[Generate allocation and access operations]
    F --> G[Generated C or target backend]
    G --> H[FSMA runtime: allocate, grow, reuse, release]
```

The compiler should consider:

1. Type size and alignment.
2. Number of values and expected capacity, where known.
3. Ownership and lifetime.
4. Whether references escape their current region.
5. Mutation patterns.
6. Sequential versus random access.
7. Required address stability.
8. Whether individual elements can be deleted/reused.
9. Concurrency and service ownership.
10. Target memory profile.
11. Configured growth and maximum capacity.
12. Error behaviour when a region is full.

### 5.2 Example: Customer array

Illustrative Fusion syntax:

```fusion
struct Customer {
    id: Int32
    name: String
    age: Int16
}

customers: Array<Customer>
```

The compiler knows the fixed fields and the string representation selected by the language/runtime.

Possible record layout:

```text
Customer record
  ├── id
  ├── name offset/length (or another String representation)
  └── age
```

Possible string representations:

- Inline fixed/bounded storage.
- Interned string in a String Pool.
- Variable-length data in a separate region.
- Offset/length into a stable byte region.

Do not assume that every string requires an independent heap allocation.

### 5.3 Generated C representation

Illustrative C structure:

```c
#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint32_t id;
    uint32_t name_offset;
    uint16_t name_length;
    int16_t age;
} Customer;

typedef struct {
    Customer *data;
    size_t count;
    size_t capacity;
} CustomerArray;
```

A compiler/runtime may reserve initial capacity:

```c
CustomerArray customers = {0};

customers.data = fsma_allocate(
    customer_stack,
    sizeof(Customer) * 100
);

customers.count = 0;
customers.capacity = 100;
```

Append:

```c
if (customers.count < customers.capacity) {
    customers.data[customers.count++] = new_customer;
} else {
    /* Request controlled growth or report configured capacity failure. */
}
```

This is an illustration, not a final Fusion ABI or allocator API.

The Data Stack should only need allocation-level information such as:

- Size in bytes.
- Alignment.
- Allocation policy.
- Owning region.
- Lifetime/release policy.

The compiler and data-structure implementation know the type-specific layout.

### 5.4 Separate responsibilities

| Layer | Responsibility |
|---|---|
| Fusion compiler | Analyse types, ownership, lifetime, escape, access patterns and choose/configure memory |
| FSMA Memory Manager | Create, allocate, grow, track, reuse, reset and destroy regions/pages |
| Data structure implementation | Define arrays, maps, trees, graphs, queues, matrices and their operations |
| Target backend | Map operations to C/native target and target-specific memory facilities |

Do not make every data structure implement its own allocator. It should request memory through the appropriate allocation interface.

---

## 6. Data structure catalogue: scope and truth-table design

The central research deliverable should be a language-independent catalogue of data structures and their physical memory representations.

The catalogue should cover established structures and newer structures, including implementations and language support across approximately **2006–2026**. Do not exclude older structures merely because the research window focuses on the last 20 years.

The goal is not to build every structure in every language. Instead:

1. Identify the logical structure.
2. Identify alternative physical representations.
3. Record how representative languages implement them.
4. Record allocation and reclamation behaviour.
5. Analyse CPU and memory characteristics.
6. Map possible configurations to FSMA.
7. Benchmark representative implementations.
8. Record decisions and unresolved questions.

### 6.1 Required truth-table fields

Each structure/representation should have a record containing as many of these fields as relevant:

| Field | Meaning |
|---|---|
| Structure | Logical data structure |
| Category | Linear, associative, tree, graph, scientific, specialised, etc. |
| Representation | Physical memory layout |
| Element layout | AoS, SoA, inline, indirect, packed, etc. |
| Contiguous | Whether elements/data are contiguous |
| Indirection | Number/type of pointer or handle hops |
| Random access | Whether an element can be located directly |
| Sequential access | Suitability for sequential traversal |
| Lookup | Lookup complexity and physical behaviour |
| Insert | Insertion complexity and memory effects |
| Delete | Deletion complexity and memory effects |
| Growth | Expansion strategy |
| Address stability | Whether existing addresses remain stable during growth/mutation |
| Slot reuse | Whether deleted slots can be reused |
| Locality | Expected cache locality |
| Alignment | Requirements and padding |
| Metadata overhead | Extra bytes for pointers, lengths, tags, indices, etc. |
| Ownership | Exclusive, shared, borrowed, persistent, etc. |
| Lifetime | Typical lifetime and reclamation requirements |
| Concurrency | Thread/service access requirements |
| Serialisation | Suitability for offset-based or bulk persistence |
| Language implementations | Representative language/runtime implementations |
| FSMA configuration | Candidate settings, not a fixed stack-kind assignment |
| Trade-offs | Strengths, weaknesses and workload dependence |
| Evidence | Sources, measurements and benchmark conditions |

The catalogue must distinguish:
- Logical data structure from physical representation.
- The language's API from its actual runtime representation.
- Typical implementation from implementation-specific details.
- Theoretical complexity from measured performance.
- Research hypotheses from accepted Fusion decisions.

---

## 7. Initial data structure catalogue

The following is a starting inventory. It is not exhaustive and should be expanded during research. FSMA suggestions are hypotheses only.

### 7.1 Linear structures

| Structure | Typical representation | Characteristics | Possible allocation configuration |
|---|---|---|---|
| Static array | Contiguous fixed-size elements | Direct indexed access | Contiguous region |
| Dynamic array | Contiguous expandable storage | Fast indexed access; growth may relocate | Contiguous or paged region |
| Slice | Pointer/offset + length | View over existing data | Borrowed view into owner region |
| Vector | Contiguous capacity-based array | Amortised append | Contiguous or paged region |
| Linked list | Nodes with next links | Pointer traversal | Slot/page-based region |
| Doubly linked list | Nodes with previous/next links | Bidirectional traversal | Slot/page-based region |
| Stack (LIFO) | Contiguous or linked | Push/pop at one end | Scoped or contiguous region |
| Queue (FIFO) | Circular array or linked nodes | Front/back operations | Contiguous or slot-based region |
| Deque | Circular or segmented array | Both-end operations | Contiguous or paged region |
| Ring buffer | Fixed circular array | Predictable bounded reuse | Fixed contiguous region |
| Unrolled linked list | Linked blocks containing multiple elements | Fewer links, block-locality | Paged/slot-based region |
| Skip list | Linked levels | Probabilistic ordered search | Slot/page-based region |

### 7.2 Associative and hash-based structures

| Structure | Typical representation | Characteristics | Possible allocation configuration |
|---|---|---|---|
| Hash table | Buckets/slots + metadata | Average O(1) lookup under suitable assumptions | Contiguous metadata + slots |
| Hash map | Hash table with key/value | Key-value lookup | Configurable region |
| Hash set | Hash table | Unique membership | Configurable region |
| Ordered map | Tree or sorted array | Maintains key order | Contiguous or node-based |
| Ordered set | Tree or sorted array | Unique ordered values | Contiguous or node-based |
| B-tree | Multi-key nodes | Multi-level search, storage-friendly | Paged region |
| B+ tree | Internal indexes + linked leaves | Database/index workloads | Paged region |
| Trie | Prefix hierarchy | Prefix/string lookup | Contiguous, paged or slot-based |
| Radix tree | Compressed prefix paths | Reduced prefix-node overhead | Configurable region |
| Bloom filter | Bit array | Probabilistic membership test | Contiguous bit region |
| Cuckoo filter | Compact fingerprint buckets | Approximate membership | Contiguous bucket region |
| Count-min sketch | Counter arrays | Approximate frequency counts | Contiguous region |

### 7.3 Tree structures

| Structure | Typical representation | Characteristics | Possible allocation configuration |
|---|---|---|---|
| Binary tree | Nodes with child links/indices | Hierarchical traversal | Contiguous, paged or slot-based |
| Binary search tree | Linked/indexed nodes | Ordered search | Configurable region |
| AVL tree | Nodes + balance metadata | Self-balancing search | Configurable region |
| Red-black tree | Nodes + colour metadata | Balanced search | Configurable region |
| Binary heap | Usually array | Priority queue operations | Contiguous region |
| B-tree | Multi-key nodes | Storage-oriented indexing | Paged region |
| Segment tree | Usually array | Range queries | Contiguous region |
| Fenwick tree | Array | Prefix sums | Contiguous region |
| KD-tree | Spatial partition nodes | Spatial search | Contiguous or paged |
| Quadtree | Four-way spatial hierarchy | 2D spatial data | Configurable region |
| Octree | Eight-way spatial hierarchy | 3D spatial data | Configurable region |
| R-tree | Bounding-box hierarchy | Spatial indexing | Paged or node-based |
| Radix/suffix tree | Prefix/suffix hierarchy | String indexing | Configurable region |
| Abstract syntax tree | Nodes and child collections | Compiler/parser representation | Region or indexed nodes |
| Expression tree | Operator/operand nodes | Expression evaluation | Region or indexed nodes |

A tree does not necessarily require pointer-linked objects. Some trees are efficiently represented by arrays and index arithmetic.

For a zero-based binary heap:

```text
left_child(i)  = 2*i + 1
right_child(i) = 2*i + 2
parent(i)      = floor((i - 1) / 2)
```

This avoids storing child pointers.

### 7.4 Graph structures

Graphs need particular attention because they can contain cycles, shared neighbours, multiple edges, dynamically changing nodes and independently changing edges.

| Representation | Physical layout | Strength | Limitation |
|---|---|---|---|
| Adjacency matrix | V × V matrix | Fast edge-existence lookup | O(V²) storage |
| Adjacency list | Per-vertex neighbour collections | Good for sparse graphs | Neighbour storage/indirection |
| Edge list | Contiguous list of edges | Compact and simple | Edge lookup may require scanning/indexing |
| CSR | Row-offset array + edge array | Compact, fast traversal of static sparse graphs | Expensive arbitrary mutation |
| CSC | Column-offset array + edge array | Efficient column traversal | Mutation also difficult |
| Pointer graph | Nodes and pointer-linked edges | Flexible mutation | Pointer chasing and allocation overhead |
| Handle/index graph | Nodes/edges referenced by IDs or indices | Stable logical references and compact links | Requires lookup/validation |
| Object graph | Objects with references | Natural object relationships | Indirection and complex ownership |
| Compressed graph | Encoded nodes/edges | Reduced storage | More complex access/update |
| Hypergraph | Edges connect multiple vertices | Models multi-way relationships | More complex representation |

Example graph:

```text
       A
      / \
     B   C
      \ /
       D
```

Adjacency matrix:

```text
    A B C D
A   0 1 1 0
B   1 0 0 1
C   1 0 0 1
D   0 1 1 0
```

Adjacency list:

```text
A -> B, C
B -> A, D
C -> A, D
D -> B, C
```

CSR example:

```text
Offsets: [0, 2, 4, 6, 8]
Edges:   [B, C, A, D, A, D, B, C]
```

CSR stores graph data in contiguous arrays and can be excellent for read-heavy/static graphs. It is less convenient for arbitrary insertion and deletion.

**Research requirement:** Fusion should support multiple graph representations where justified. Do not assume one universal Graph representation or one mandatory Data Stack configuration.

### 7.5 Scientific and specialised structures

| Structure | Typical representation | Purpose |
|---|---|---|
| Bitset | Packed bits | Boolean collections |
| Bitmap | Packed bits | Presence/state tracking |
| Dense matrix | Contiguous 2D data | Numerical computation |
| Sparse matrix COO | Row, column and value arrays | Sparse numerical data |
| Sparse matrix CSR | Row offsets + values | Efficient row operations |
| Sparse matrix CSC | Column offsets + values | Efficient column operations |
| Tensor | Multidimensional storage | AI/scientific computation |
| Circular pool | Reusable fixed slots | Repeated allocation |
| Object pool | Preallocated object slots | Avoid repeated allocation |
| Arena | Region with bulk allocation/release | Grouped allocation |
| String pool | Interned strings | Reuse repeated strings |
| Rope | Tree of string fragments | Large string editing |
| Gap buffer | Contiguous buffer with gap | Text editing |
| Piece table | Original/add buffers + piece descriptors | Text editing |
| ECS | Separate component arrays | Game/entity processing |
| Disjoint-set/union-find | Parent/rank arrays | Connectivity queries |
| Spatial hash | Hash buckets over spatial cells | Spatial lookup |
| Bounding volume hierarchy | Tree of spatial bounds | Collision/spatial queries |

### 7.6 Array of Structures (AoS) versus Structure of Arrays (SoA)

These are physical layouts, not different logical data structures.

**AoS:**

```text
Object 1: Position, Health, Speed
Object 2: Position, Health, Speed
Object 3: Position, Health, Speed
```

Properties of each object are stored together.

Often suitable when processing most properties of one object at a time.

**SoA:**

```text
Position array: P1, P2, P3, P4
Health array:   H1, H2, H3, H4
Speed array:    S1, S2, S3, S4
```

Values of the same property are stored together.

Often suitable when processing one field across many objects, vectorisation or SIMD workloads.

Fusion should investigate both as configurable representation options.

### 7.7 Physical layout comparison

| Layout | Sequential access | Random access | Existing address stability during growth | Typical use |
|---|---|---|---|---|
| Contiguous | Excellent | Excellent | Not guaranteed if relocated | Arrays |
| Paged contiguous | Excellent within pages | Good | Existing pages can remain stable | Large collections |
| Pointer-based | Workload-dependent; often poor locality | Structure-dependent | Often stable until node removal | Dynamic trees/graphs |
| SoA | Excellent for selected fields | Good | Depends on growth policy | Simulations |
| AoS | Excellent for whole records | Good | Depends on growth policy | Records |
| Indexed slots | Good | Good through index/handle | Stable logical slot if policy preserves it | Object pools |
| Offset-based | Good | Good with suitable indexes | Stable within non-moving region | Serializable structures |

The research should measure actual layouts rather than assume that a label guarantees performance.

---

## 8. Programming language comparison (approximately 2006–2026)

The research should compare representative languages and their actual runtime/compiler implementations.

| Language | Broad memory management model | Common data structure APIs/representations to investigate |
|---|---|---|
| C | Manual allocation | Arrays, structs, pointers |
| C++ | Manual, RAII, allocators | Vectors, maps, trees, containers |
| Java | Garbage collection | Arrays, objects, lists, hash maps |
| C# | Garbage collection, value types | Arrays, lists, dictionaries |
| Python | Reference counting plus cyclic GC (implementation-dependent) | Lists, dictionaries, sets, objects |
| JavaScript | Engine-managed garbage collection | Arrays, objects, maps, sets, typed arrays |
| Go | Garbage collection | Slices, maps, arrays, structs |
| Rust | Ownership/borrowing plus allocators | Vectors, slices, hash maps, trees |
| Swift | ARC and value/reference semantics | Arrays, dictionaries, value types |
| Kotlin | JVM GC or Kotlin/Native memory model | Lists, maps, sets |
| Julia | Garbage collection | Arrays, dictionaries, matrices |
| Zig | Explicit allocator model | Arrays, slices, hash maps |
| D | GC and manual allocation options | Arrays, associative arrays |
| Nim | Configurable memory management | Sequences, tables |
| OCaml | Garbage collection | Lists, arrays, trees |
| Haskell | Garbage collection | Lists, vectors, persistent structures |

For each language, investigate three separate questions:

1. What data structures does the language expose?
2. How does the compiler/runtime physically represent them?
3. How does the runtime allocate, grow and reclaim their memory?

Examples of distinctions to capture:

- A Java `ArrayList` and C++ `vector` are logically similar, but their surrounding runtime/object representation differs.
- A Python list is generally a contiguous array of references to separately managed Python objects, not a contiguous array of the full object values.
- A Rust `Vec<T>` has contiguous element storage, but its allocator and ownership semantics differ from those of a C++ vector.
- Go slices describe a view over an underlying array; the slice header is distinct from the array storage.
- JavaScript arrays may use different internal element representations depending on engine and usage.

Do not generalise one implementation detail to every version or runtime. Record the implementation and version studied.

### 8.1 Language families for focused research

| Family | Representative languages | Research focus |
|---|---|---|
| Low-level | C, C++, Zig | Explicit memory layout, allocators, ABI |
| Ownership-oriented | Rust, Swift | Ownership, borrowing, ARC, lifetimes |
| Garbage-collected | Java, C#, Go | Object allocation, GC, object layout |
| Dynamic | Python, JavaScript, Ruby | Runtime representation, object overhead |
| Functional | Haskell, OCaml, F# | Immutable and persistent structures |
| Scientific | Julia, Fortran | Arrays, matrices, numerical layouts |

### 8.2 Mutable versus immutable structures

Immutable/persistent structures can share most of their nodes with earlier versions.

Destroying an old version must not destroy nodes still referenced by a newer version.

This introduces shared lifetime and reclamation requirements. A simple bump allocator alone does not solve this.

Research:

- Persistent trees and maps.
- Structural sharing.
- Reference counting.
- Tracing GC.
- Region ownership.
- Copy-on-write.
- Versioned handles.
- Epoch-based reclamation.
- Hazard pointers, where relevant to concurrent structures.

---

## 9. FSMA configuration research

The key design question is not "Which fixed stack type does this data structure belong to?"

The key question is:

> **Which configurable memory policies and layout choices satisfy this data structure's lifetime, access, mutation, growth, ownership and hardware requirements?**

### 9.1 Candidate configuration dimensions

Investigate settings in the following groups.

#### Region ownership and lifetime

- Owner: frame, object, service, program, shared owner.
- Lifetime: lexical scope, request, object lifetime, service lifetime, program lifetime.
- Borrowing and escape rules.
- Promotion/copy/move behaviour.
- Shared ownership policy.
- Reset or destroy on owner completion.

#### Allocation strategy

- Bump/pointer advancement.
- Fixed-size slots.
- Variable-size free lists.
- Size-class free lists.
- Slab allocation.
- Page allocation.
- Segmented/chained pages.
- Static compile-time allocation.
- General allocator fallback.

#### Physical layout

- Contiguous.
- Paged contiguous.
- Segmented.
- AoS.
- SoA.
- Inline.
- Pointer-linked.
- Index-linked.
- Offset-linked.
- Packed/bit-level.
- Separate metadata and payload arrays.

#### Growth

- Fixed capacity.
- Geometric growth.
- Configured growth increment.
- Chained pages.
- Maximum capacity.
- Preallocation.
- No growth after setup.
- Failure/error behaviour when full.

#### Reuse and deletion

- No individual deletion; bulk release.
- Free-list reuse.
- Slot reuse.
- Generation counters.
- Tombstones.
- Compaction.
- No compaction where raw pointer stability must be preserved.

#### Safety and access

- Raw pointer (where permitted).
- Checked handle.
- Generation-checked handle.
- Offset + length.
- Borrowed reference.
- Bounds checking.
- Alignment checking.
- Reference lifetime checking.
- Read-only/shared access.
- Exclusive mutable access.

#### Concurrency

- Thread-local allocator.
- Service-owned allocator.
- Worker-only allocation.
- Shared read-only regions.
- Synchronised shared region.
- Per-thread/per-service caches.
- Message passing between owners.
- Ownership transfer by move/copy/page transfer.

#### Target profile

- FULL.
- STATIC.
- REGISTER-ONLY.
- CPU architecture.
- Cache line size (target-specific).
- SIMD/vector alignment.
- NUMA placement where relevant.
- GPU/device memory where relevant.
- Embedded memory limits.

### 9.2 Illustrative configuration record

The following is an example of the kind of configuration to investigate, not a final Fusion syntax:

```toml
[memory]
model = "fsma"
profile = "full"

[memory.region.customer_data]
owner = "service"
allocation = "bump"
layout = "contiguous"
growth = "chained_pages"
initial_size = "64KiB"
page_size = "64KiB"
max_size = "64MiB"
release = "reset"
handles = "generation"
```

The exact names, schema and semantics must be designed and tested. Do not assume this example is approved.

A different data structure may use a different configuration:

```toml
[memory.region.dynamic_nodes]
owner = "service"
allocation = "size_class_slots"
layout = "paged"
growth = "on_demand"
release = "owner_end"
handles = "generation"
reuse_slots = true
```

These examples demonstrate that configuration controls behaviour. They do not establish two new fixed Data Stack kinds.

### 9.3 Illustrative compiler selection process

```mermaid
flowchart TD
    A[Analyse data and operations] --> B[Determine owner and lifetime]
    B --> C[Determine mutation and access patterns]
    C --> D[Determine address stability requirements]
    D --> E[Evaluate target profile and configuration]
    E --> F[Select physical representation]
    F --> G[Select allocation policies]
    G --> H[Generate checked allocation/access code]
    H --> I[Benchmark and validate]
```

The compiler may select a default configuration, but the design should provide controlled overrides. The compiler should diagnose conflicting requirements rather than silently choose an unsafe policy.

---

## 10. Handles, offsets and identity

FSMA needs to distinguish:

- **Logical identity:** which object/value is intended?
- **Physical address:** where are its bytes currently located?
- **Handle:** how does code safely find the object?

A possible checked handle:

```text
(stack_id, slot_id, generation)
```

The generation counter helps detect stale references after a slot is deleted and reused.

Example:

1. Object A occupies slot 12, generation 4.
2. Object A is deleted.
3. Slot 12 is reused for Object B, generation 5.
4. An old handle `(stack, 12, 4)` is rejected.
5. A new handle `(stack, 12, 5)` identifies Object B.

This is a possible safety strategy, not a universal requirement for every access. Compare its cost against raw pointers and offsets.

### 10.1 Offset-based representation

Instead of storing a raw pointer, a structure may store an offset from the start of a region:

```text
region_base + offset = target_address
```

Potential benefits:

- Easier bulk serialisation.
- Relocatable regions.
- Smaller links than full machine pointers in some designs.
- Easier validation of whether a link lies within a region.

Potential costs:

- Address calculation.
- Bounds validation.
- Region identity management.
- Limits imposed by offset width.
- More complex cross-region references.

Raw pointers, offsets and handles should be treated as alternative representation/access policies with explicit safety and performance trade-offs.

---

## 11. Benchmarking requirements

Do not assume an FSMA configuration is faster because it uses fewer allocations or because its data is contiguous.

Create repeatable benchmarks against well-optimised established implementations.

### 11.1 Benchmark operations

For each relevant structure, measure:

- Initial allocation.
- Repeated allocation.
- Growth.
- Sequential traversal.
- Random lookup.
- Insert at beginning/middle/end.
- Delete.
- Slot reuse.
- Iteration.
- Sorting, where relevant.
- Reset.
- Destroy.
- Serialise and deserialise.
- Concurrent allocation/access, where supported.

### 11.2 Record measurements

- Total elapsed time.
- Operations per second.
- Bytes allocated.
- Peak memory.
- Allocation count.
- Cache misses, where hardware counters are available.
- Branch misses, where useful.
- Page faults.
- Fragmentation.
- Reclamation time.
- Compiler version and optimisation settings.
- CPU model, RAM and operating system.
- Dataset size and distribution.
- Warm-cache and cold-cache conditions.

### 11.3 Workload categories

Benchmark more than one workload:

- Small objects.
- Large records.
- Deeply nested variable-sized data.
- Flat numeric arrays.
- Sparse graphs.
- Dense graphs.
- Read-heavy maps.
- Mutation-heavy maps.
- Parser/AST workloads.
- Long-running services.
- Short-lived request processing.
- Scientific matrix/tensor operations.
- Game/ECS workloads.

Goose's supplied benchmark summary reports that its advantages vary by workload, with nested records performing particularly well and flat numeric array work showing little or no advantage. Treat those results as project-reported and not independently established by the supplied reference.

---

## 12. Research questions and unresolved design decisions

Claude Code should help research these questions without prematurely deciding them.

### Allocation and growth

1. Should a region use one expandable block, chained pages or a segmented layout?
2. What page sizes are appropriate for different workloads and target platforms?
3. When should the compiler preallocate?
4. How should alignment and padding be calculated?
5. How should allocation failure be represented?
6. How should maximum region capacity be configured?
7. When is copying on growth preferable to chained pages?
8. Can segmented layouts preserve useful sequential access?

### Data representation

9. When should Fusion choose AoS versus SoA?
10. Which structures benefit from index-based links rather than pointers?
11. When should offsets be used?
12. Which structures can be represented as flat arrays?
13. Which structures require independently reusable slots?
14. How should variable-sized children be stored?
15. How should shared substructures be represented?
16. How should cyclic graphs be represented and reclaimed?

### Ownership and lifetime

17. How should data escape from a shorter-lived region?
18. When should promotion allocate in the longer-lived region from the start?
19. When should the compiler copy, move or transfer a page?
20. How should shared ownership be handled?
21. How should immutable persistent structures share memory?
22. How should borrowed references be checked?

### Runtime and concurrency

23. Should each service/thread have its own Memory Manager?
24. How should services exchange data?
25. When can a service-owned page be transferred?
26. How should concurrent readers and writers be handled?
27. Which allocation operations require locks?
28. How should GC-managed values interact with FSMA regions, if GC remains supported?

### Configuration and compiler

29. Which policies should be inferred?
30. Which policies should be developer-configurable?
31. Which configuration combinations are invalid?
32. How should the compiler explain a selected layout?
33. Can the compiler emit memory-layout reports?
34. Can the compiler warn about poor locality or unnecessary indirection?
35. How should configuration differ between FULL, STATIC and REGISTER-ONLY?

---

## 13. Suggested research directory and deliverables

Suggested project structure for Claude Code:

```text
FSMA/
├── README.md
├── ResearchPlan.md
├── Decisions.md
├── DataStructures/
│   ├── Catalogue.md
│   ├── Linear.md
│   ├── Associative.md
│   ├── Trees.md
│   ├── Graphs.md
│   ├── Scientific.md
│   └── Specialised.md
├── Representations/
│   ├── Contiguous.md
│   ├── Paged.md
│   ├── AoS.md
│   ├── SoA.md
│   ├── PointerBased.md
│   ├── IndexedSlots.md
│   └── OffsetBased.md
├── Languages/
│   ├── C.md
│   ├── Cpp.md
│   ├── Rust.md
│   ├── Go.md
│   ├── Java.md
│   ├── CSharp.md
│   ├── Python.md
│   ├── JavaScript.md
│   ├── Zig.md
│   └── OtherLanguages.md
├── Allocation/
│   ├── Bump.md
│   ├── ArenasAndRegions.md
│   ├── Pages.md
│   ├── Slabs.md
│   ├── FreeLists.md
│   └── Pools.md
├── Hardware/
│   ├── CPUCache.md
│   ├── Alignment.md
│   ├── SIMD.md
│   ├── NUMA.md
│   └── Embedded.md
├── Benchmarks/
│   ├── Plan.md
│   ├── Results.md
│   └── Reproducibility.md
└── Decisions/
    ├── Accepted.md
    ├── Rejected.md
    └── OpenQuestions.md
```

### 13.1 Machine-readable catalogue

In addition to Markdown research, maintain a machine-readable catalogue in JSON or TOML.

Illustrative JSON:

```json
{
  "structure": "DynamicArray",
  "category": "Linear",
  "representations": [
    {
      "name": "Contiguous",
      "randomAccess": true,
      "sequentialAccess": true,
      "stableAddressOnGrowth": false
    },
    {
      "name": "Paged",
      "randomAccess": true,
      "sequentialAccess": true,
      "stableAddressOnGrowth": true
    }
  ],
  "allocationPolicies": [
    "bump",
    "page",
    "general"
  ],
  "ownership": [
    "exclusive",
    "shared"
  ],
  "mutation": [
    "append",
    "insert",
    "delete",
    "resize"
  ],
  "evidence": [],
  "fsmaDecision": "undecided"
}
```

This is an illustrative schema. Refine it as the research identifies the correct fields. Avoid boolean fields where a richer value is needed; for example, address stability may be conditional on the growth policy.

### 13.2 Required research record

For each investigated item, record:

- Definition and purpose.
- Logical operations.
- Alternative physical layouts.
- Actual implementations in representative languages.
- Memory overhead.
- Complexity.
- Cache/locality behaviour.
- Allocation and reclamation.
- Ownership and lifetime constraints.
- Growth and mutation behaviour.
- Concurrency considerations.
- Serialisation possibilities.
- FSMA configuration options.
- Benchmark evidence.
- Sources and implementation versions.
- Open questions.
- Proposed decision, if any.

---

## 14. Recommended research order

| Priority | Research topic | Why |
|---:|---|---|
| 1 | Arrays, AoS and SoA | Foundation of many structures |
| 2 | Bump allocation and paged regions | Foundation of region allocation |
| 3 | Slab allocation, slots and free lists | Reuse and mixed-lifetime allocation |
| 4 | Hash tables | General-purpose associative storage |
| 5 | Trees and tries | Nested and variable-sized data |
| 6 | Graph representations | Shared links, cycles and dynamic relationships |
| 7 | Strings, pools and ropes | String lifetime and representation |
| 8 | Sparse matrices and tensors | Scientific and AI workloads |
| 9 | Immutable/persistent structures | Shared ownership and versioning |
| 10 | Concurrent allocation | Services and multithreading |

Do not stop at this initial list. Expand the catalogue as research reveals relevant structures and representations.

---

## 15. Guidance for Claude Code

Treat this document as a research brief, not an approved technical specification.

### Rules for the research

1. **Do not treat the example Data Stack kinds as definitive.** They illustrate possible configurations and behaviours only.
2. **Do not assign one fixed Data Stack kind to each data structure.** Investigate configurable policies and combinations.
3. Keep data representation, allocation strategy and ownership/lifetime separate.
4. Preserve the distinction between facts from sources, technical inference and proposed Fusion design.
5. Do not silently convert proposals in the existing FSMA notes into accepted decisions.
6. Cite primary documentation, source code and papers wherever possible.
7. Record implementation/version details for language-specific claims.
8. Do not assume all implementations of a language use the same representation.
9. Do not assume contiguous memory is always best; evaluate mutation, growth, memory overhead and workload.
10. Do not assume heap allocation is inherently slow.
11. Do not assume Goose's reported benchmark results generalise to Fusion workloads.
12. Benchmark before accepting performance claims.
13. Keep unresolved questions in an open-questions document.
14. Record accepted design decisions separately from research.
15. Prefer small, independently reviewable research documents over one enormous document.
16. Keep the catalogue machine-readable as well as human-readable.
17. Consider FULL, STATIC and REGISTER-ONLY targets.
18. Consider safety, diagnostics, overflow, alignment and allocation failure as first-class requirements.

### Expected end result

The research should enable Fusion's compiler and FSMA runtime to select or validate suitable combinations of:

- Physical data representation.
- Allocation strategy.
- Region/page configuration.
- Growth and reuse policy.
- Handle/reference strategy.
- Ownership and lifetime.
- Concurrency policy.
- Target hardware profile.

The objective is a **configurable memory architecture capable of hosting a wide range of data structures**, not a fixed collection of special-purpose stacks.

---

## 16. Image and diagram references

The following links provide visual references for data structures and memory layouts. They are reference collections or source pages; individual diagrams may have different licences. Check each file's licence and attribution requirements before copying an image into Fusion documentation.

### General data structure diagrams

- [Wikimedia Commons — Data structures](https://commons.wikimedia.org/wiki/Category:Data_structures)
- [Wikimedia Commons — Data Structure Diagrams](https://commons.wikimedia.org/wiki/Category:Data_Structure_Diagrams)
- [Wikimedia Commons — Computer science diagrams](https://commons.wikimedia.org/wiki/Category:Computer_science_diagrams)
- [Wikipedia — List of data structures](https://en.wikipedia.org/wiki/List_of_data_structures)

### Useful specific diagram collections/files

- [Adjacency list diagrams — Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Adjacency_list)
- [Linked list diagrams — Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Linked_lists)
- [Array data structures — Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Array_data_structure)
- [Hash-based data structures — Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Hash-based_data_structures)
- [Queue data structures — Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Queue_data_structures)
- [Binary tree array indices — Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Binary_tree_array_indices.svg)
- [Trie representation — Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Trie_representation.png)
- [Quad tree structure — Wikimedia Commons](https://commons.wikimedia.org/wiki/File:StructureQuadTree.png)
- [Rope data structure diagrams — Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:String_data_structures)
- [Memory pool diagram — Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Memory_Pool.svg)
- [Free list diagram — Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Free_List_Diagram.svg)

### Teaching references with multiple diagrams

- [Stanford CS106X — Data structures lecture (PDF)](https://web.stanford.edu/class/archive/cs/cs106x/cs106x.1192/lectures/Lecture30/Lecture30.pdf) — includes vector, linked list, tree, graph, adjacency matrix and hash table illustrations.
- [The Shapes of Abstraction in Data Structure Diagrams (CHI 2025)](https://hci.ucsd.edu/papers/abstraction-moves.pdf) — examples of diagrams for arrays, trees, graphs, matrices and memory layouts.

### Image usage notes

- Prefer linking to the original file or source page rather than copying an image without attribution.
- Verify the licence on the individual Wikimedia file page.
- For diagrams created specifically for Fusion, prefer editable Mermaid, SVG or source diagrams stored in the repository.
- Keep external reference images separate from authoritative Fusion architecture diagrams.

---

## 17. Source material supplied for this brief

The following user-provided files were used as the starting references:

1. `Goose vs Rust vs cpp.md` — notes and transcript summary about Goose's memory model, benchmark claims, strengths and limitations.
2. `FSMA.md` — current Fusion Structured Memory Architecture research note, example Data Stack patterns, proposed rules, profiles, settings and open questions.

The supplied notes are research inputs. They do not establish that every described proposal is accepted or that every implementation detail of Goose has been independently verified.

---

**End of research brief.**
