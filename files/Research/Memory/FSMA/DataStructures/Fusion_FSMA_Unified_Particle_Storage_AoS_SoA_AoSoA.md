# Fusion / FSMA: Unified Particle Storage — AoS, SoA and AoSoA

## 1. Goal

Design a configurable FSMA Data Stack that gives developers a **single logical collection of particles** while allowing both:

1. Efficient access to an individual particle and its fields.
2. Efficient bulk processing of one or more fields using SIMD/vector instructions.

The target use case is a particle collection with four `Float32` fields:

- `x`
- `y`
- `vx`
- `vy`

For 1,000 particles, the logical data set is 4 × 1,000 = 4,000 floats, or 16,000 bytes (excluding metadata and any padding).

The intended memory-management goal is to allocate and manage this data as one coordinated storage unit, rather than requiring four unrelated allocations. The application should work with particles as logical records, while the compiler/runtime accesses the physical field arrays directly for bulk operations.

**Important performance requirement:** avoid unnecessary copying, temporary arrays, per-element allocation, and hidden conversion between layouts. Do not promise that every access pattern has zero overhead or that one physical layout is always fastest. Measure representative workloads and let the compiler/runtime select or configure the layout.

## 2. Terminology: distinguish the layouts

These layouts are related, but they are not interchangeable names.

### 2.1 Array of Structures (AoS)

```c
typedef struct {
    float x;
    float y;
    float vx;
    float vy;
} Particle;

Particle particles[1000];
```

Typical memory order:

```text
x0 y0 vx0 vy0 | x1 y1 vx1 vy1 | x2 y2 vx2 vy2 | ...
```

Each particle's fields are adjacent in memory.

**Advantages**
- Natural representation for an individual particle.
- Convenient when most operations read or write several fields of the same particle.
- Straightforward indexing: `particles[i].x`.

**Trade-offs**
- Values for one field are separated by the size of the whole structure.
- Bulk processing of only `x`, for example, has a strided access pattern.
- SIMD across particles can be less convenient and may require gathers, shuffles, or compiler transformations.

### 2.2 Structure of Arrays (SoA)

```c
typedef struct {
    float x[1000];
    float y[1000];
    float vx[1000];
    float vy[1000];
} ParticleData;
```

Typical memory order:

```text
x0 x1 x2 x3 ... x999
y0 y1 y2 y3 ... y999
vx0 vx1 vx2 vx3 ... vx999
vy0 vy1 vy2 vy3 ... vy999
```

Each field is stored as a contiguous array.

**Advantages**
- Excellent access pattern when processing one field across many particles.
- Natural input layout for SIMD operations across a field.
- Avoids loading unrelated fields when an operation only needs one field.
- Can improve cache use for column/field-oriented workloads.

**Trade-offs**
- An individual particle's fields are in different memory regions.
- Code that frequently processes all fields of one particle may touch multiple regions.
- If implemented as four independent allocations, allocation management and alignment are more complicated than one allocation. This is not required: all four arrays can live in one allocation.

### 2.3 Array of Structures of Arrays (AoSoA)

AoSoA divides the collection into blocks. Each block contains a small SoA group.

```c
#define BLOCK_SIZE 8

typedef struct {
    float x[BLOCK_SIZE];
    float y[BLOCK_SIZE];
    float vx[BLOCK_SIZE];
    float vy[BLOCK_SIZE];
} ParticleBlock;

ParticleBlock blocks[(1000 + BLOCK_SIZE - 1) / BLOCK_SIZE];
```

Conceptual layout:

```text
Block 0:
    x[0..7]
    y[0..7]
    vx[0..7]
    vy[0..7]

Block 1:
    x[8..15]
    y[8..15]
    vx[8..15]
    vy[8..15]

...
```

**Advantages**
- Supports SIMD-friendly contiguous field groups within each block.
- Keeps a bounded group of particles together, which can help cache locality and working-set management.
- Can be a useful compromise for workloads mixing per-particle and bulk operations.

**Trade-offs**
- Indexing and handling the final partial block are more involved.
- A block size that suits one CPU/vector width may not suit another.
- It is not automatically faster than SoA or AoS. Benchmark it.

## 3. The requested unified design: one allocation, four field arrays

The core requirement is best expressed as:

> One logical Particle collection, backed by one coordinated memory allocation containing four contiguous field regions, each with 1,000 Float32 values.

This is physically a **single-allocation SoA layout**. It achieves the requested 4 × 1,000 organisation without requiring four separately allocated buffers.

Conceptual memory layout:

```text
One allocation
+----------------------+  offset 0
| x[0] ... x[999]      |
+----------------------+
| y[0] ... y[999]      |
+----------------------+
| vx[0] ... vx[999]    |
+----------------------+
| vy[0] ... vy[999]    |
+----------------------+  end
```

For 1,000 particles and four 32-bit floats per particle:

```text
4 fields × 1000 elements × 4 bytes = 16,000 bytes
```

The runtime stores metadata such as:
- Base allocation address.
- Element count and capacity.
- Element type and size.
- Field offsets.
- Alignment.
- Optional block size / layout policy.
- Ownership and lifetime information.

The field arrays are not separate allocations. They are regions within the same allocation.

### 3.1 C illustration: one allocation with field offsets

This is an illustrative implementation. Production code must check allocation failure, overflow, alignment requirements, and object lifetime rules.

```c
#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>

typedef struct {
    void *allocation;
    size_t count;
    float *x;
    float *y;
    float *vx;
    float *vy;
} ParticleData;

int particle_data_init(ParticleData *data, size_t count)
{
    if (data == NULL || count == 0)
        return 0;

    if (count > SIZE_MAX / (4 * sizeof(float)))
        return 0;

    size_t bytes = count * 4 * sizeof(float);
    float *base = (float *)malloc(bytes);

    if (base == NULL)
        return 0;

    data->allocation = base;
    data->count = count;

    data->x  = base;
    data->y  = base + count;
    data->vx = base + (2 * count);
    data->vy = base + (3 * count);

    return 1;
}

void particle_data_destroy(ParticleData *data)
{
    if (data == NULL)
        return;

    free(data->allocation);

    data->allocation = NULL;
    data->x = NULL;
    data->y = NULL;
    data->vx = NULL;
    data->vy = NULL;
    data->count = 0;
}
```

This gives the application one owner/allocation, while exposing four typed field pointers. The pointers are views into the same allocation; they do not own separate memory.

For production Fusion/FSMA, use the allocator's alignment-aware allocation facility where required. The example uses ordinary `malloc` only to keep the layout easy to understand.

## 4. Accessing one particle and processing arrays

### 4.1 Individual particle access

A logical particle at index `i` is represented by the values at the same index in each field region:

```c
float px  = data.x[i];
float py  = data.y[i];
float pvx = data.vx[i];
float pvy = data.vy[i];
```

A Fusion-level accessor could present this as one logical particle:

```text
particle = particles[i]
particle.x
particle.y
particle.vx
particle.vy
```

The compiler/runtime should lower these accesses directly to the relevant field offsets and index. It should not construct a temporary heap object for every access.

If the language supports mutable references/proxies, an indexed particle view could refer to the four underlying values without copying them. The view should be lightweight and should not outlive the owning Data Stack unless ownership/lifetime rules explicitly allow it.

### 4.2 Bulk field access

The same collection exposes contiguous field spans:

```c
for (size_t i = 0; i < data.count; ++i) {
    data.x[i] += data.vx[i] * delta_time;
    data.y[i] += data.vy[i] * delta_time;
}
```

This is a compiler-friendly loop. With suitable target support, compiler flags, aliasing guarantees, alignment, and loop conditions, the compiler may vectorise it.

The layout makes values for each field contiguous. It does not, by itself, guarantee vectorisation. The compiler must still prove that vector execution is safe or use explicit vector operations.

## 5. SIMD example

With AVX2, a 256-bit vector register can hold eight 32-bit floats. With AVX-512, a 512-bit vector register can hold sixteen 32-bit floats.

For the X update:

```text
x[i..i+7] = x[i..i+7] + vx[i..i+7] * delta_time
```

The CPU can load eight adjacent `x` values and eight adjacent `vx` values, perform vector arithmetic, and store eight results.

The SoA field regions are a natural layout for this operation.

Do not hard-code a universal vector width into the logical data type. The compiler should target the actual CPU and choose an appropriate vector width, including scalar fallback and handling of remaining elements.

## 6. Does this combine AoS and SoA with no slowdown?

It combines the **logical convenience** of AoS with the **physical field-contiguous layout** of SoA:

- The application can treat each index as a particle with named fields.
- The compiler/runtime can access each field as a contiguous array.
- All fields can be managed as one allocation.
- Bulk field loops can be SIMD-friendly.
- Individual field reads/writes do not require assembling or copying a complete particle.

However, there is no layout that guarantees zero slowdown for every possible workload.

Important distinctions:

1. **Individual field access** such as `particles[i].x` can be lowered to one indexed field load. It need not create a temporary particle.
2. **Reading all fields of one particle** requires reading from four field regions. AoS may have better locality for this specific access pattern.
3. **Bulk operations on one or two fields** often favour SoA because each field is contiguous.
4. **Mixed workloads** may favour AoSoA, depending on block size and access patterns.
5. **Conversion between layouts** costs time and should not happen implicitly on every access.
6. **SIMD** depends on compiler analysis, alignment, aliasing, target CPU, and the operation itself.

Therefore, define the goal as **low-overhead dual access**, not an absolute promise of no slowdown. Avoid hidden copies and measure both scalar particle workloads and SIMD bulk workloads.

## 7. Optional extension: blocked AoSoA in one allocation

The one-allocation SoA design above is the simplest interpretation of the requested `4 × 1000` layout.

If testing shows that blocked access improves a workload, FSMA can also support AoSoA while still using one allocation.

For example, with a block size of eight:

```text
One allocation:
    Block 0: x[0..7],   y[0..7],   vx[0..7],   vy[0..7]
    Block 1: x[8..15],  y[8..15],  vx[8..15],  vy[8..15]
    ...
```

This is genuinely AoSoA. It differs from the single-allocation SoA layout because the fields are grouped per block rather than each field occupying one collection-wide contiguous region.

Support both as configurable physical layouts if benchmarks justify it:

- `SOA_CONTIGUOUS`: one allocation, one full contiguous region per field.
- `AOSOA_BLOCKED`: one allocation, repeated blocks of per-field arrays.
- `AOS_INTERLEAVED`: one allocation, complete records stored consecutively.

Do not label the collection-wide four-region layout AoSoA; it is SoA stored in one allocation.

## 8. Proposed Fusion / FSMA abstraction

The language-level data declaration should describe the logical data and desired storage policy separately.

Illustrative syntax (proposal only; adapt to Fusion's actual grammar):

```text
datastack ParticleStack {
    element_count: 1000

    fields {
        x: Float32
        y: Float32
        vx: Float32
        vy: Float32
    }

    storage {
        layout: SOA_CONTIGUOUS
        allocation: SINGLE
        alignment: AUTO
    }
}
```

Potential optional settings:

| Setting | Purpose |
|---|---|
| `layout` | `AOS_INTERLEAVED`, `SOA_CONTIGUOUS`, or `AOSOA_BLOCKED` |
| `allocation` | Single coordinated allocation or another explicitly supported policy |
| `block_size` | Number of logical elements per AoSoA block |
| `alignment` | Requested base/field alignment, or `AUTO` |
| `vector_width` | Optional hint; compiler should normally derive this from target |
| `capacity` | Reserved element capacity |
| `count` | Current number of valid elements |
| `padding` | Whether padding is permitted to satisfy alignment/layout requirements |

These are design candidates, not mandatory language keywords. Keep the logical field declaration independent of the chosen physical layout.

### 8.1 Logical API

The application should be able to express both access patterns without manually managing offsets:

```text
// Individual logical particle access
particles[12].x = 100.0
particles[12].vx = 2.5

// Bulk field operation
particles.x.each_parallel {
    x += particles.vx * delta_time
}
```

The syntax above is illustrative. The final API must define:
- Whether indexed access returns a value, reference, or proxy/view.
- How mutable access is represented.
- How bounds checks work.
- How parallel writes and data races are handled.
- How field spans/slices are exposed.
- How a Data Stack's ownership and lifetime are enforced.

Avoid returning a copied particle when a mutable view/reference is intended.

## 9. Compiler and runtime responsibilities

### Compiler
- Preserve the logical particle/record abstraction.
- Lower field access to the correct physical field offset.
- Recognise bulk loops and attempt safe vectorisation.
- Generate scalar fallback and vector remainder handling.
- Respect alignment and aliasing guarantees.
- Avoid silently materialising temporary arrays or per-particle objects.
- Make layout conversions explicit or clearly visible in generated diagnostics/plans.

### FSMA runtime / allocator
- Allocate and free the complete storage unit as one owned allocation when `allocation: SINGLE`.
- Calculate field offsets safely, including overflow checks.
- Apply requested alignment.
- Track element count, capacity, field types, layout and ownership.
- Ensure views/references cannot outlive the Data Stack.
- Support growth policy explicitly. Resizing may require a new allocation and copying; do not imply that growth is free.
- Handle partial final AoSoA blocks safely.

## 10. Performance and correctness test plan

Do not assume a layout is faster based on its name. Benchmark equivalent implementations using the same compiler, target CPU, data size, and operations.

Test at minimum:

1. Read one particle's four fields repeatedly.
2. Update one particle's position and velocity.
3. Read only the X field sequentially.
4. Update X using VX for all particles.
5. Update both X and Y using VX and VY.
6. Process all four fields for every particle.
7. Run a mixed workload: random individual particle access plus periodic bulk updates.
8. Test small, medium, and large collections.
9. Test counts that are not multiples of the SIMD width or AoSoA block size.
10. Compare single-allocation SoA, AoS, and AoSoA.

Measure:
- Throughput / elapsed time.
- Cache misses where hardware counters are available.
- Memory bandwidth.
- Vectorisation reports or generated assembly.
- Allocation count and bytes allocated.
- Any hidden copies or temporary materialisation.
- Correctness for boundary indices and partial blocks.

Use realistic application workloads. A microbenchmark that only updates X may favour SoA and fail to represent a workload that repeatedly reads all fields of one particle.

## 11. Design recommendation

Implement the first version as **single-allocation SoA with a logical particle view**:

- One Data Stack owns one allocation.
- The allocation contains four contiguous `Float32` field regions.
- `particles[i].x` and similar syntax accesses the corresponding field element directly.
- Bulk operations expose contiguous field spans to the compiler.
- No per-particle heap objects and no implicit conversion/copying.
- Alignment and vectorisation are compiler/runtime concerns, not assumptions embedded in the logical type.

Then add blocked AoSoA as a second physical storage strategy only when benchmarks demonstrate a benefit for mixed access patterns.

This is the clearest starting point for the requested `4 × 1000` memory organisation. It provides one coordinated memory unit and both logical per-particle access and SIMD-friendly field access, while keeping the door open for alternative layouts.

## 12. Key terminology to preserve in design discussions

- **AoS:** array of complete structures.
- **SoA:** structure containing separate arrays for each field.
- **Single-allocation SoA:** all field arrays are regions of one allocation; this is the primary proposed design.
- **AoSoA:** array of blocks, where each block contains arrays for its fields.
- **Logical particle view:** a language-level way to access fields at one index without requiring a copied AoS record.
- **Physical layout:** how the data is actually arranged in RAM.
- **SIMD/vectorisation:** executing one operation across multiple data elements in parallel within CPU vector registers.

The central Fusion principle is:

> Keep the logical data model independent from its physical memory layout. Let the application work with individual logical elements or bulk field operations, while FSMA and the compiler manage the underlying allocation, offsets, alignment, and vectorisation.
