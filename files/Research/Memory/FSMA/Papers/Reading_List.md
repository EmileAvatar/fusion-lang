# Fusion Structured Memory Architecture (FSMA) — Research Reading List

A curated list of research papers and projects relevant to Fusion's memory architecture.

- **CPU / main-memory research** is listed first.
- **GPU memory research** is separated into its own section.
- Links prefer publisher pages, conference pages, institutional repositories, or author-hosted PDFs.
- The short notes describe the research focus; they are not claims that a paper implements FSMA.

## 1. CPU / Main-memory and programming-language research

### 1.1 When Lifetimes Liberate: A Type System for Arenas with Higher-Order Reachability Tracking (2026)

**Authors:** Siyuan He, Songlin Jia, Yuyan Bao, Tiark Rompf  
**Venue:** Proceedings of the ACM on Programming Languages, OOPSLA 2026  
**DOI:** [10.1145/3798254](https://doi.org/10.1145/3798254)

- [ACM / DOI landing page](https://doi.org/10.1145/3798254)
- [Paper PDF / full-text access](https://doi.org/10.1145/3798254)

**Research focus:** Combines first-class non-lexical resources, lexically scoped resources, and coallocation into shadow arenas. Uses reachability types to reason about individual and grouped resources, sharing, cyclic structures, and safe deallocation. Formalised and mechanised in Rocq.

**FSMA relevance:** Very high — arena grouping, mixed lifetime granularities, reachability, coallocation, and static memory safety.

### 1.2 Spegion: Implicit and Non-Lexical Regions with Sized Allocations (2025)

**Authors:** Jack Oliver Hughes, Michael Vollmer, Mark Batty  
**Venue:** ECOOP 2025  
**DOI:** [10.4230/LIPIcs.ECOOP.2025.15](https://doi.org/10.4230/LIPIcs.ECOOP.2025.15)

- [Dagstuhl publication page (includes PDF)](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ECOOP.2025.15)
- [ECOOP 2025 conference page](https://2025.ecoop.org/details/ecoop-2025-technical-papers/44/Spegion-Implicit-and-Non-Lexical-Regions-with-Sized-Allocations)

**Research focus:** Implicit non-lexical regions, sized allocations, and static memory-safety guarantees without requiring the programmer to manually annotate every region.

**FSMA relevance:** Very high — region lifetimes that are not simply lexical, sub-region design, and compiler-managed placement.

### 1.3 Reference Capabilities for Flexible Memory Management (OOPSLA 2024)

**Authors:** Ellen Arvidsson, Elias Castegren, Sylvan Clebsch, Sophia Drossopoulou, Matthew J. Parkinson, James Noble, Tobias Wrigstad  
**Project:** Project Verona  
**Venue:** OOPSLA 2024

- [Author-hosted full-text PDF](https://www.diva-portal.org/smash/get/diva2%3A1791730/FULLTEXT01.pdf)
- [Project Verona publications page](https://microsoft.github.io/verona/publications.html)

**Research focus:** Verona organises objects into isolated regions. Each region can have its own memory-management strategy. A thread mutates objects only in its active region (its “window of mutability”); moving that window is explicit.

**FSMA relevance:** Very high — service-owned memory, region isolation, per-region strategies, ownership transfer, and concurrency.

### 1.4 Dynamic Region Ownership for Concurrency Safety (PLDI 2025)

**Project:** Project Verona

- [Project Verona publications page](https://microsoft.github.io/verona/publications.html)

**Research focus:** Dynamic region ownership and concurrency safety.

**FSMA relevance:** High — useful alongside the Reference Capabilities paper when investigating how services or threads can own, access, and transfer memory regions safely.

### 1.5 Oxidizing OCaml with Modal Memory Management (2024)

**Authors:** Anton Lorenzen, Leo White, Stephen Dolan, Richard A. Eisenberg, Sam Lindley  
**Venue:** Proceedings of the ACM on Programming Languages, ICFP 2024  
**DOI:** [10.1145/3674642](https://doi.org/10.1145/3674642)

- [ACM / DOI landing page](https://doi.org/10.1145/3674642)
- [Author-hosted PDF](https://antonlorenzen.de/oxidizing-ocaml-modal-memory-management.pdf)
- [ICFP 2024 conference page](https://icfp24.sigplan.org/details/icfp-2024-papers/19/Oxidizing-OCaml-with-Modal-Memory-Management)

**Research focus:** Modal memory management using affinity, uniqueness, and locality. Supports safe stack allocation and in-place updates, with modes that can be inferred by the compiler.

**FSMA relevance:** Very high — compiler-inferred allocation modes and selecting stack/heap/in-place strategies without requiring extensive manual annotations.

### 1.6 Garbage Collection for Mostly Serialized Heaps (ISMM 2024)

**Authors:** Chaitanya S. Koparkar, Vidush Singhal, Aditya Gupta, Michael Rainey, Michael Vollmer, Artem Pelenitsyn, Sam Tobin-Hochstadt, Milind Kulkarni, Ryan R. Newton  
**Venue:** ISMM 2024  
**DOI:** [10.1145/3652024.3665512](https://doi.org/10.1145/3652024.3665512)

- [Purdue research page](https://engineering.purdue.edu/~milind/publications/ismm2024/)
- [ISMM 2024 conference page](https://conf.researchr.org/details/ismm-2024/ismm-2024-papers/8/Garbage-Collection-for-Mostly-Serialized-Heaps)
- [Author-hosted PDF](https://a.pelenitsyn.top/Papers/2024-gibbon-gc.pdf)

**Research focus:** A hybrid generational memory-management strategy for mostly serialized heaps, including region-level bump allocation, object-level bump allocation, copying/compaction, and region-level reference counting.

**FSMA relevance:** High — structured data layouts, region/page allocation, and the question of when objects need independent addressability.

### 1.7 Going Where No GC Has Gone Before: A No-Tradeoff Memory System for Bosque (ISMM 2026)

**Authors:** Anthony Arnold, Mark Marron  
**Venue:** ISMM 2026  
**DOI:** [10.1145/3814942.3816138](https://doi.org/10.1145/3814942.3816138)

- [ACM / DOI landing page](https://doi.org/10.1145/3814942.3816138)
- [ISMM 2026 conference page](https://conf.researchr.org/details/ismm-2026/ismm-2026-papers/9/Going-Where-No-GC-Has-Gone-Before-)

**Research focus:** Language/runtime co-design for a collector with provably bounded collection pauses, fixed-constant memory overhead, and starvation freedom.

**FSMA relevance:** High — demonstrates how language semantics and runtime memory management can be designed together to obtain predictable behaviour.

### 1.8 Integrating Region Memory Management and Tag-Free Generational Garbage Collection (2021)

**Authors:** Martin Elsman, Niels Hallenberg  
**Venue:** Journal of Functional Programming  
**Published:** 22 February 2021

- [Cambridge University Press article](https://www.cambridge.org/core/journals/journal-of-functional-programming/article/integrating-region-memory-management-and-tagfree-generational-garbage-collection/782D317A9B811CD99FA0E924A35B6A58)

**Research focus:** Compile-time region inference combined with generational garbage collection. Region types are used at runtime to avoid write-barrier overhead and support partly tag-free collection.

**FSMA relevance:** High — hybrid approaches where region allocation and garbage collection coexist rather than being mutually exclusive.

### 1.9 EMD: Fair and Efficient Dynamic Memory De-bloating of Transparent Huge Pages (ISMM 2025)

**Authors:** Parth Gangar, Ashish Panwar, K. Gopinath  
**Venue:** ISMM 2025  
**DOI:** [10.1145/3735950.3735952](https://doi.org/10.1145/3735950.3735952)

- [ISMM 2025 conference page](https://conf.researchr.org/details/ismm-2025/ismm-2025-papers/3/EMD-Fair-and-Efficient-Dynamic-Memory-De-bloating-of-Transparent-Huge-Pages)
- [ISMM 2025 proceedings overview](https://sigplan-pages.sigplan.hosting.acm.org/OpenTOC/ismm25.html)

**Research focus:** Operating-system-level reclamation of excess physical memory associated with transparent huge pages. It observes that memory bloat differs across regions of an application's address space and reclaims selectively.

**FSMA relevance:** Medium — more OS/physical-memory oriented than language-level allocation, but relevant to pages, physical memory use, and locality.

## 2. GPU memory research

These papers address GPU-specific allocation and memory safety. Their execution model and hardware constraints differ from CPU/RAM, so they should be studied as a separate target architecture.

### 2.1 GPUArmor: A Hardware-Software Co-design for Efficient and Scalable Memory Safety on GPUs (2025)

**Authors:** Mohamed Tarek Ibn Ziad, Sana Damani, Mark Stephenson, Stephen W. Keckler, Aamer Jaleel  
**Preprint:** arXiv, 25 February 2025

- [arXiv abstract and PDF](https://arxiv.org/abs/2502.17780)

**Research focus:** Compiler analysis combined with lightweight hardware support (a Memory Lookaside Buffer) to detect spatial and temporal memory violations on GPUs.

**FSMA relevance:** GPU-specific memory safety and compiler/hardware cooperation.

### 2.2 AlignMalloc: Warp-Aware Memory Rearrangement Aligned With UVM Prefetching for Large-Scale GPU Dynamic Allocations (2025)

**Authors:** Jiajian Zhang et al.  
**Venue:** IEEE Transactions on Parallel and Distributed Systems, 36(7), 1444–1459  
**DOI:** [10.1109/TPDS.2025.3568688](https://doi.org/10.1109/TPDS.2025.3568688)

- [IEEE / DOI landing page](https://doi.org/10.1109/TPDS.2025.3568688)

**Research focus:** GPU dynamic allocation organised around warp access patterns and Unified Virtual Memory prefetching.

**FSMA relevance:** GPU allocation layout, access locality, and allocator design for massively parallel execution.

## 3. Research venues to monitor

These venues regularly publish work relevant to memory management, compiler design, type systems, and runtime architecture.

- [ISMM — International Symposium on Memory Management](https://conf.researchr.org/series/ismm) — the most directly relevant venue for memory-management research.
- [PLDI — Programming Language Design and Implementation](https://pldi26.sigplan.org/) — compiler and language implementation.
- [OOPSLA — Object-Oriented Programming, Systems, Languages & Applications](https://sigplan.org/Conferences/OOPSLA/) — language semantics, type systems, ownership, and runtime design.
- [ECOOP — European Conference on Object-Oriented Programming](https://2025.ecoop.org/) — language design, type systems, and memory safety.
- [ICFP — International Conference on Functional Programming](https://icfp24.sigplan.org/) — type systems, compiler implementation, and memory models.

## 4. Suggested reading order for FSMA

1. **When Lifetimes Liberate (2026)** — arenas, coallocation, reachability, and mixed lifetime granularity.
2. **Spegion (2025)** — implicit non-lexical regions and sized allocation.
3. **Reference Capabilities for Flexible Memory Management (2024)** — isolated regions, ownership, and per-region memory strategies.
4. **Oxidizing OCaml (2024)** — compiler-inferred memory modes.
5. **Garbage Collection for Mostly Serialized Heaps (2024)** — structured layouts and hybrid region/GC management.
6. **Bosque (2026)** — language/runtime co-design and predictable reclamation.
7. **Integrating Region Memory Management and Tag-Free Generational GC (2021)** — hybrid region and GC architecture.
8. **GPUArmor (2025)** — separate GPU memory-safety direction.
9. **AlignMalloc (2025)** — separate GPU allocation and locality direction.
10. **EMD (2025)** — OS and physical-memory behaviour.

## 5. Bibliographic corrections and scope notes

- The Project Verona paper **Reference Capabilities for Flexible Memory Management** is an **OOPSLA 2024** paper, not OOPSLA 2023.
- **Dynamic Region Ownership for Concurrency Safety** is listed by Project Verona under PLDI 2025.
- The GPU papers are intentionally separated from CPU/main-memory research.
- This is a focused reading list, not an exhaustive systematic literature review. A paper being relevant to one FSMA idea does not mean it implements the whole FSMA architecture.
