# Fusion Language Research Proposal
## Language Ecosystem, Build Tooling, Package Distribution, Integrity and Swappable Toolchains

**Document type:** Research proposal and architectural investigation brief  
**Project:** Fusion programming language  
**Status:** Proposed design direction — research and validation required  
**Audience:** Claude Code / Fusion architecture research  
**Date:** 2026-12-24

---

## 1. Purpose

This document consolidates the research discussion about C++, Rust and the development ecosystems of major programming languages. It proposes research areas and architectural directions for Fusion.

The central question is not simply which language has the best compiler. It is:

> How can Fusion provide a coherent, modular and configurable development ecosystem in which developers can select the appropriate implementation of each toolchain capability for a particular product, build stage, security requirement or target device?

Fusion should learn from existing ecosystems rather than recreate every tool from scratch.

The ideas in this document are proposals and research questions, not claims that Fusion already implements these capabilities.

## 2. Executive summary

C++ remains an exceptionally capable systems language. Its difficulty is not a lack of performance or capability, but the fragmented experience around project configuration, dependency acquisition, building, packaging and cross-platform compatibility.

Rust's Cargo, Go's integrated command-line tooling, .NET's project system, Java's Maven and Gradle, Python's evolving tools, Zig's build integration and C++ tools such as CMake, Conan and vcpkg offer useful lessons.

Fusion's proposed direction is to provide:

- A single `fusion` console command as the main user-facing entry point.
- Separate, specialised applications or services for individual capabilities.
- A common interface and contract through which implementations can be selected or swapped.
- Different toolchain profiles for development speed, strict security, release builds and constrained devices.
- Package distribution that can support source builds, prebuilt binaries and bundled dependency packages.
- Cryptographic hashes, signatures and provenance checks to detect accidental corruption and malicious substitution.
- Compiler-aware memory, ownership, concurrency and resource diagnostics.
- A project model that can be used consistently by the compiler, build engine, package manager, IDE and other tools.

The console is an interface and orchestrator. It should not need to contain every implementation itself.

## 3. Is C++ really that bad?

No. C++ is not inherently a bad language. It has excellent performance, hardware access, memory control, mature libraries and extensive use in game engines, embedded systems, graphics, high-performance computing and operating systems.

The major issue discussed in the supplied video transcript is ecosystem friction.

The video describes a small comparison in which a Rust example used Cargo to add dependencies and run, while the C++ example used vcpkg and additional build configuration. The video reports approximately 20 seconds for the Rust workflow and 2 minutes 14 seconds for the C++ workflow. This is an example, not a universal compilation benchmark: package caching, build configuration, dependency count and whether dependencies are compiled from source all affect the result.

The transcript also notes that the Rust example used 108 packages compared with five in the C++ example. This illustrates an important trade-off: convenience and ecosystem breadth can introduce a larger third-party software supply chain.

### 3.1 C++ strengths

- Excellent native performance and hardware control.
- Mature compilers and tooling.
- Broad library and platform support.
- Strong suitability for systems, games, graphics and embedded development.
- Multiple build and package-management choices.
- Extensive legacy interoperability.

### 3.2 C++ friction points

- No single universally adopted package manager and project workflow.
- Different compilers, ABIs, platforms and build configurations complicate dependency distribution.
- Source dependencies can require complex platform-specific configuration.
- Build scripts and dependency graphs can become difficult to maintain.
- The integration between compiler, build system, package manager and IDE varies.

### 3.3 Important qualification

Do not treat one short demonstration as proof that one language always builds faster. Separate:
- Dependency resolution time.
- Download time.
- Configuration time.
- Compilation time.
- Linking time.
- Cache effects.
- Reproducibility and clean-build time.

Fusion research should benchmark equivalent workloads and record all these measurements.

## 4. Major language ecosystems to study

The following are representative tools and roles. They are not all direct equivalents: some combine several responsibilities, while others focus on one.

### 4.1 C and C++

| Tool | Main purpose | Advantages | Trade-offs / limitations |
|---|---|---|---|
| GCC | C/C++ compiler | Mature, broad target support, open source | Toolchain and platform differences require management |
| Clang / LLVM | Compiler and compiler infrastructure | Modular compiler infrastructure, diagnostics, multiple backends | More components to integrate; LLVM is not itself a complete project ecosystem |
| MSVC | Microsoft's C/C++ compiler | Strong Windows and Visual Studio integration | Strongest integration is within Microsoft's ecosystem |
| CMake | Build configuration and generation | Cross-platform, widely adopted | Configuration language and generated build workflows can be complex |
| Ninja | Build execution | Fast, focused build executor | Usually needs another tool to generate build files |
| Make | Build automation | Simple, mature, widely available | Large projects can become difficult to maintain |
| vcpkg | C/C++ dependency management | Broad package catalogue, integrates with CMake | Triplets, ports and build configuration need understanding |
| Conan | C/C++ package and binary management | Configurable profiles, binary packages and package recipes | Additional ecosystem and configuration complexity |
| Meson | Build system | Declarative approach, works with Ninja | Smaller ecosystem than CMake |
| Bazel | Build and dependency system | Reproducibility, caching, large monorepo support | More concepts and setup; can be excessive for small projects |
| build2 | C/C++ build and package ecosystem | Attempts a more integrated C++ workflow | Smaller adoption and ecosystem |

### 4.2 Rust

| Tool | Main purpose | Advantages | Trade-offs / limitations |
|---|---|---|---|
| rustc | Compiler | Strong diagnostics and language integration | Normally used through Cargo for projects |
| Cargo | Project, package and build manager | Unified commands, workspaces, tests, docs and dependencies | Defaults may not suit every specialised build |
| crates.io | Public package registry | Large, accessible package ecosystem | Supply-chain and dependency quality risks |
| rustup | Toolchain installer/version manager | Multiple compiler versions and targets | Another component to manage |
| rustfmt | Formatting | Consistent automated formatting | Project-specific style flexibility is limited by formatter design |
| Clippy | Linting and static analysis | Useful compiler-aware checks | Not a substitute for all security analysis |
| rust-analyzer | IDE language intelligence | Type and code navigation integration | IDE integration must track language/toolchain versions |
| Miri | Interpreter-based checking | Finds certain undefined behaviour in supported code | Not a complete proof of correctness |
| Criterion | Benchmarking | Statistical benchmarking support | Requires disciplined benchmark design |

### 4.3 Go

| Tool | Main purpose | Advantages | Trade-offs / limitations |
|---|---|---|---|
| `go` CLI | Unified development interface | Consistent standard commands | Less customisable than a general plugin build system |
| Go Modules | Dependency/version management | Integrated and predictable | Module proxy and version policies still need configuration |
| GOPROXY | Module distribution | Caching and proxy control | Proxy availability and trust matter |
| `go build` | Build | Straightforward cross-compilation workflows | Complex native dependencies can complicate targets |
| `go test` | Testing | Built into standard workflow | Advanced testing still uses external tools |
| `go fmt` | Formatting | Consistent formatting | Limited formatting customisation |
| `go vet` | Static checks | Integrated diagnostics | Not a full static-analysis/security suite |
| pprof | Profiling | Runtime profiling | Requires suitable instrumentation and workload |
| Delve | Debugging | Go-aware debugger | Platform and runtime compatibility considerations |

### 4.4 Java and Kotlin

| Tool | Main purpose | Advantages | Trade-offs / limitations |
|---|---|---|---|
| `javac` | Java compiler | Standard compiler | Usually combined with a build system |
| JVM | Runtime | Portable execution and mature ecosystem | Runtime and garbage collection overhead |
| Maven | Build and dependency management | Convention-based project lifecycle | XML configuration can be verbose |
| Gradle | Build automation and dependency management | Extensible, incremental build capabilities | Build scripts and plugins can become complex |
| Maven Central | Package registry | Large ecosystem | Dependency trust and version control remain necessary |
| JUnit | Testing | Mature testing ecosystem | Additional frameworks may be needed |
| JDK diagnostic tools | Profiling and diagnostics | Mature runtime visibility | Requires knowledge of JVM tooling |
| IntelliJ IDEA | IDE | Strong language and build integration | IDE is a separate product and may have licensing considerations |

### 4.5 C# and .NET

| Tool | Main purpose | Advantages | Trade-offs / limitations |
|---|---|---|---|
| `dotnet` CLI | Project and developer interface | Integrated project lifecycle | Closely aligned with .NET conventions |
| MSBuild | Build engine | Mature, extensible build model | Project files and targets can become complex |
| NuGet | Package management | Mature package ecosystem | Package compatibility and supply-chain checks required |
| Roslyn | Compiler platform and analysis APIs | Syntax trees, semantic model, diagnostics and tooling APIs | .NET-specific; integration patterns need adaptation |
| CLR | Runtime | Managed execution and services | Runtime/GC model may not fit every low-level workload |
| xUnit / NUnit | Testing | Mature test frameworks | Multiple framework choices |
| BenchmarkDotNet | Benchmarking | Reliable .NET benchmark practices | Requires benchmark-specific project setup |
| Visual Studio | IDE | Strong integrated experience | Large IDE; separate from compiler architecture |

### 4.6 Python

| Tool | Main purpose | Advantages | Trade-offs / limitations |
|---|---|---|---|
| CPython | Main implementation/runtime | Mature and widely supported | Runtime performance limitations for CPU-bound code |
| pip | Package installer | Broad compatibility | Often combined with other environment tools |
| PyPI | Package registry | Huge ecosystem | Dependency and package integrity risks |
| uv | Python/project/environment/dependency tooling | Fast, integrated workflows | Ecosystem and behaviour continue to evolve |
| Poetry | Project and dependency management | Project-centric workflow | Adds its own conventions |
| `pyproject.toml` | Project/tool configuration | Shared configuration location | Different tools use different sections and conventions |
| pytest | Testing | Flexible and widely adopted | External tool |
| mypy | Static type checking | Helps validate typed Python | Gradual typing cannot guarantee all runtime behaviour |
| Ruff | Linting and formatting | Fast integrated checks | Rule configuration still matters |
| PyInstaller | Application packaging | Packages Python applications | Platform-specific packaging and native dependencies need care |

### 4.7 JavaScript and TypeScript

| Tool | Main purpose | Advantages | Trade-offs / limitations |
|---|---|---|---|
| Node.js | Runtime | Large server-side ecosystem | Runtime is separate from browser execution |
| npm | Package manager | Default, broad ecosystem | Dependency trees and package scripts require control |
| pnpm | Package manager | Efficient storage and dependency handling | Different layout/behaviour can expose assumptions in packages |
| Yarn | Package manager | Workspaces and dependency management | Multiple versions and modes add ecosystem variation |
| Vite | Development server and build tooling | Fast development experience | Often part of a larger toolchain |
| Webpack | Bundler | Highly configurable | Configuration can be complex |
| esbuild | Bundler/transpiler | Very fast | Not a complete replacement for every bundler workflow |
| TypeScript compiler | Type checking/transformation | Static checking for JavaScript projects | Types are generally erased at runtime |
| Vitest | Testing | Integrates with modern JS tooling | Ecosystem-specific |
| ESLint | Static analysis | Extensive rules and plugins | Configuration and plugin compatibility matter |

### 4.8 Swift

| Tool | Main purpose | Advantages | Trade-offs / limitations |
|---|---|---|---|
| swiftc | Compiler | Native compilation | Usually integrated through SwiftPM/Xcode |
| Swift Package Manager | Package/build manager | Integrated dependency and target model | Ecosystem strongest around Swift platforms |
| XCTest | Testing | Standard Apple testing integration | Platform-specific conventions |
| LLDB | Debugging | Powerful debugger | Toolchain/platform integration matters |
| Xcode | IDE and development suite | Integrated Apple workflow | Apple-centric |

### 4.9 Zig

| Tool | Main purpose | Advantages | Trade-offs / limitations |
|---|---|---|---|
| `zig` | Compiler and build interface | Strong compiler/build integration | Language and ecosystem are evolving |
| Zig Build System | Build configuration | Programmatic and integrated | Different model from conventional declarative build files |
| Zig packages | Dependency distribution | Potentially integrated package workflow | Smaller package ecosystem |
| Zig standard library | Core library | Low-level capabilities and portability goals | Not as broad as mature ecosystems |

## 5. Toolchain capability taxonomy

Fusion should explicitly identify the capabilities required by a complete development environment. A language's single CLI may expose all of them, but the underlying implementations can remain separate.

| Capability / toolchain part | What it does | Why Fusion needs it | Possible implementation examples |
|---|---|---|---|
| Console / command interface | Accepts commands and presents results | One consistent user entry point | Custom Fusion CLI |
| Project creation | Creates standard project structures | Consistent project layout and defaults | Cargo, `dotnet new`, Go |
| Project configuration | Defines targets, features, modules and build settings | Reproducible project behaviour | Cargo.toml, go.mod, csproj, Package.swift |
| Workspace management | Groups related projects/packages | Supports large modular applications | Cargo workspaces, Gradle, npm workspaces |
| Package discovery | Finds available libraries and versions | Makes libraries discoverable | crates.io, NuGet, PyPI, npm, Maven Central |
| Package installation | Retrieves packages and required dependencies | Makes dependencies usable | Cargo, NuGet, npm, vcpkg, Conan |
| Dependency resolution | Selects compatible versions and dependency graph | Avoids incompatible or ambiguous dependency combinations | Cargo resolver, Maven, NuGet |
| Lockfile generation | Records exact resolved versions and sources | Reproducible builds | Cargo.lock, package-lock.json, uv.lock |
| Package cache | Stores downloaded and built artefacts | Faster builds and offline use | Cargo cache, npm cache, compiler caches |
| Package integrity / trust | Checks hashes, signatures and provenance | Detects corruption and malicious substitution | Checksums, signed registries, Sigstore concepts |
| Source package builder | Builds a library from source | Portability, custom targets and source auditability | Cargo, Conan, CMake |
| Binary package manager | Retrieves precompiled libraries | Faster installation and builds | Conan binaries, vcpkg binary caching, NuGet |
| Build configuration | Describes build targets and rules | Controls how projects are built | CMake, Meson, Gradle, MSBuild |
| Build graph engine | Determines dependency order and affected targets | Efficient and correct builds | Ninja, Bazel, Buck-style systems |
| Compiler | Checks and translates source | Produces executable code | GCC, Clang, rustc, `javac` |
| Linker | Combines compiled objects and libraries | Produces final native executable/library | lld, gold, link.exe |
| Runtime | Provides execution services where required | Supports managed or runtime-assisted features | JVM, CLR, Fusion runtime |
| Standard library | Supplies common language facilities | Consistent base functionality | Rust std, Go stdlib, .NET libraries |
| Formatter | Applies consistent source formatting | Reduces style friction | rustfmt, gofmt, Ruff |
| Linter / static analyser | Detects suspicious or incorrect code | Finds problems before execution | Clippy, ESLint, Roslyn analysers |
| Type checker | Validates type rules | Enforces static correctness | Compiler type systems, mypy |
| Ownership/resource checker | Analyses lifetimes and resource use | Supports Fusion ownership and FSMA goals | Rust borrow checker concepts; Fusion compiler |
| Test runner | Discovers and executes tests | Repeatable quality checks | `cargo test`, pytest, JUnit |
| Benchmark runner | Measures performance | Prevents regressions and compares implementations | Criterion, BenchmarkDotNet |
| Debugger | Inspects execution and state | Diagnoses failures | GDB, LLDB, Delve |
| Profiler | Measures CPU, memory and execution behaviour | Optimises real workloads | pprof, perf, Instruments |
| Memory diagnostics | Detects leaks, invalid access and allocation issues | Supports safe and efficient memory use | ASan, Valgrind, Miri; Fusion FSMA tools |
| Concurrency diagnostics | Detects races, deadlocks and contention | Validates service/worker behaviour | ThreadSanitizer, runtime tracing |
| Documentation generator | Produces API and project documentation | Keeps library documentation close to code | rustdoc, Javadoc, DocFX |
| IDE language service | Provides completion, navigation and diagnostics | Enables editor and IDE integration | LSP, rust-analyzer, Roslyn |
| Code generation | Generates source, bindings and interfaces | Supports HIDL and language interoperability | Protobuf, bindgen, compiler generators |
| Cross-compilation manager | Selects target architecture/OS/toolchain | Supports multiple deployment targets | rustup targets, Zig, LLVM |
| SDK / toolchain manager | Installs compiler versions, sysroots and target tools | Reproducible developer and CI environments | rustup, SDKMAN, .NET SDK |
| Packaging / bundling | Produces deployable application packages | Distributes applications | MSIX, installers, archives, containers |
| Release manager | Produces versioned release artefacts | Repeatable release process | CI release pipelines |
| Registry / publishing | Publishes libraries and packages | Enables ecosystem sharing | crates.io, NuGet, npm, PyPI |
| Security scanner | Checks vulnerabilities and policy violations | Reduces dependency and code risks | OSV scanners, audit tools |
| SBOM generator | Records software components in a build | Supports audit and supply-chain visibility | SPDX, CycloneDX tooling |
| Build cache / remote execution | Reuses build outputs across machines | Speeds up large projects and CI | Bazel remote cache, sccache |
| CI integration | Automates builds, tests and releases | Consistent quality gates | GitHub Actions, GitLab CI, Jenkins |

Research should identify which capabilities Fusion needs initially, which can be provided by existing tools, and which require Fusion-specific implementations.

## 6. Proposed Fusion console and modular tool architecture

### 6.1 The `fusion` command is the main interface

The proposed command structure is intentional:

```bash
fusion new MyProject
fusion init
fusion add LibraryName
fusion remove LibraryName
fusion update
fusion build
fusion run
fusion test
fusion check
fusion fmt
fusion lint
fusion doc
fusion bench
fusion debug
fusion profile
fusion package
fusion publish
fusion clean
fusion target
```

`fusion` is the user-facing console command. It routes each action to the selected implementation.

The command interface should remain stable even if the underlying application or implementation changes.

### 6.2 Separate specialised applications

Each capability may be implemented as a separate executable, service or module.

Illustrative architecture:

```text
Developer
    |
    v
fusion  (console / orchestrator)
    |
    +-- Project Manager
    |
    +-- Package Manager
    |
    +-- Dependency Resolver
    |
    +-- Build Engine
    |
    +-- Compiler
    |
    +-- Linker
    |
    +-- Runtime Manager
    |
    +-- Test Runner
    |
    +-- Debugger
    |
    +-- Profiler
    |
    +-- Formatter / Linter
    |
    +-- Documentation Generator
    |
    +-- Security / Integrity Manager
    |
    +-- Target / SDK Manager
    |
    +-- Packaging / Release Manager
```

These are logical responsibilities, not a requirement that every item must be a separate process. Research should compare:
- Separate executable per capability.
- Shared libraries loaded by the console.
- Long-running local services.
- In-process plugins.
- Remote build or package services.

The best boundary depends on performance, isolation, deployment complexity and the need to swap implementations.

### 6.3 Stable contracts and swappable implementations

The console should communicate with each capability through a defined contract.

For example, a build-engine contract could define:
- Input project model.
- Target platform and architecture.
- Build profile.
- Dependency graph.
- Environment/toolchain requirements.
- Output artefacts.
- Diagnostics and exit status.
- Cache behaviour.
- Reproducibility metadata.

Different implementations could satisfy the same contract.

Illustrative configuration:

```toml
[toolchains]
project = "fusion-project-default"
packages = "fusion-packages"
build = "fusion-build-fast"
compiler = "fusion-compiler-default"
linker = "fusion-linker-default"
tests = "fusion-test-default"
security = "fusion-security-standard"

[targets]
default = "linux-x64"
```

The names are illustrative. The actual configuration format should be researched.

The console resolves the selected implementation, verifies compatibility and invokes it. An implementation should not be swappable unless it satisfies the relevant contract and declares its capabilities.

### 6.4 Hot-swapping and implementation selection

The goal is not simply to change a global toolchain. Different parts of a project may need different implementations.

For example:
- A developer may use a fast build engine during local development.
- A release pipeline may use a strict, isolated and reproducible build engine.
- A constrained embedded target may use a minimal compiler/linker/runtime combination.
- A security-sensitive component may require stricter dependency and integrity policies.
- A graphics component may use a specialised compiler or toolchain.
- A test target may use sanitizers and extra runtime diagnostics.

The selection can happen at several levels:

1. Global machine defaults.
2. Project defaults.
3. Build profile.
4. Target platform.
5. Module or package.
6. Individual build task, where safe and meaningful.

Illustrative configuration:

```toml
[profiles.development]
build = "build-fast"
compiler = "compiler-dev"
security = "security-basic"
debug = true
incremental = true

[profiles.release]
build = "build-reproducible"
compiler = "compiler-optimised"
security = "security-strict"
debug = false
incremental = false

[profiles.embedded]
build = "build-minimal"
compiler = "compiler-small"
runtime = "runtime-none"
security = "security-verified"
debug = false
```

This is a conceptual example, not a proposed final schema.

### 6.5 Important distinction: hot-swapping versus reproducible builds

Hot-swapping an implementation must not silently change the meaning of a build.

Fusion should distinguish:

- **Development selection:** convenience and speed are priorities.
- **Validation selection:** extra checking and diagnostics are enabled.
- **Release selection:** pinned, reproducible and policy-controlled implementations are used.
- **Target selection:** implementation is compatible with the target hardware and operating system.

A release should record exactly which implementation versions, configuration, dependencies and compiler options produced it.

A developer should be able to reproduce or audit that release later.

A plugin or toolchain implementation should be selected before its task starts. Replacing a compiler or build engine halfway through an active build is unsafe unless the system explicitly supports a transactional handover.

## 7. Toolchain profiles and implementation selection

Fusion should research a capability-based profile system rather than relying only on hard-coded names such as `fast` or `secure`.

| Profile | Primary objective | Likely choices | Trade-offs |
|---|---|---|---|
| Development-fast | Short feedback loop | Incremental builds, local caches, reduced optional analysis | Some checks deferred until validation |
| Development-debug | Easier diagnosis | Debug symbols, assertions, tracing | Larger binaries and slower execution |
| Validation | Detect errors early | Strict type/resource checks, tests, sanitizers | Longer build and test time |
| Security-strict | Minimise supply-chain and runtime risk | Verified packages, pinned tools, sandboxing, strict policies | More setup and slower dependency acquisition |
| Reproducible-release | Repeatable artefacts | Locked dependencies, pinned compiler and build tools, controlled environment | Less flexibility and potentially slower builds |
| Performance-release | Runtime performance | Optimisation, link-time optimisation, profile-guided optimisation where suitable | Longer build time and harder debugging |
| Small-binary | Reduce output size | Dead-code elimination, minimal runtime, size optimisation | May reduce diagnostics or flexibility |
| Embedded-constrained | Fit device limits | Cross compiler, minimal runtime, fixed memory budgets | Restricted libraries and platform-specific work |
| Sanitised-test | Find memory/thread issues | Address/undefined/thread sanitizers where supported | Runtime and memory overhead |
| Benchmark | Reliable measurement | Controlled build flags and stable test environment | More expensive execution and setup |

Profiles should be composable, but Fusion must define conflict rules. For example, a profile requesting no runtime cannot be combined with a module that requires a managed runtime without an explicit error or alternative.

### 7.1 Per-module and per-component selection

The requirement is that each part of an application may use an appropriate implementation, not that every component must use the same profile.

Research questions:
- Can one project compile different modules with different optimisation levels?
- Can different modules use different compiler backends?
- What ABI and calling conventions are required at module boundaries?
- How are shared types, ownership and error handling represented across boundaries?
- Can a module use a minimal runtime while another uses a richer runtime?
- How are dependency versions and compiler compatibility constraints expressed?
- How does the build graph prevent incompatible artefacts from being linked?
- Can a component be rebuilt independently without invalidating unrelated components?

A common interface/ABI and explicit compatibility metadata are essential.

## 8. Library package distribution: source, prebuilt binaries and bundled dependencies

Fusion should support more than one library distribution model.

A package may be shared as source, built locally, distributed as a prebuilt binary, or provided as a package containing prebuilt dependencies.

### 8.1 Model A: Source distribution

The package contains source code, build metadata and dependency declarations. The consumer's build system resolves dependencies and builds the package for its target.

**Advantages**
- Portable across supported targets where source and dependencies support them.
- Consumer can compile with its own optimisation and target settings.
- Easier to inspect and audit source.
- Can adapt to different compiler versions and configurations.
- Avoids requiring the package author to publish every binary combination.

**Disadvantages**
- Builds take longer.
- Requires compatible compiler/build tools.
- Native dependencies may need platform-specific setup.
- Build scripts are executable supply-chain inputs and need sandboxing/policy.
- Different compiler flags can produce different behaviour or ABI.

### 8.2 Model B: Prebuilt binary distribution

The package provides compiled artefacts for specific target platforms, architectures, compiler/ABI versions and build configurations.

**Advantages**
- Faster installation and project builds.
- Consumer does not need to rebuild every dependency.
- Can distribute carefully tested and optimised artefacts.
- Useful for large libraries and constrained build environments.

**Disadvantages**
- Must publish and maintain multiple target variants.
- Compiler, ABI, standard library and runtime compatibility must be managed.
- Binary artefacts are harder to inspect than source.
- A binary may not match the consumer's desired optimisation, instrumentation or security profile.
- Storage and registry costs can increase.

### 8.3 Model C: Package with prebuilt dependencies

A library package includes its own required dependency packages or references an immutable, prebuilt dependency closure.

For example:

```text
LibraryA
|
+-- LibraryA source / binary
|
+-- Dependencies/
    |
    +-- LibraryB prebuilt package
    +-- LibraryC prebuilt package
    +-- LibraryD prebuilt package
```

The intended benefit is that a consumer can acquire a complete, already-resolved set of dependencies without independently discovering and building each one.

**Advantages**
- Faster and more predictable installation.
- Reduces repeated dependency resolution and compilation.
- Can support offline or restricted environments.
- The package can be tested with its exact dependency set.
- A complete dependency closure can be verified before use.

**Disadvantages**
- Package duplication and storage growth.
- Bundled versions can become stale or vulnerable.
- Multiple packages may bundle different copies of the same dependency.
- Security updates require republishing affected packages.
- Platform/ABI variants multiply package size.
- Dependency conflicts can arise if the application and bundled package require incompatible versions.
- Bundling can obscure the actual dependency graph unless metadata is retained.

**Important design recommendation:** do not make opaque bundling the only dependency model. A package should preserve a complete, inspectable dependency manifest and graph, including exact versions, origins, hashes, licences and compatibility constraints.

Fusion should investigate content-addressable storage and deduplication. A registry can store a dependency artefact once and let multiple package manifests reference it by immutable identity, rather than physically duplicating it in every package.

### 8.4 Model D: Hybrid distribution

A package can provide:
- Source code.
- Prebuilt binaries for common targets.
- Build recipes for unsupported targets.
- Exact dependency metadata.
- Optional bundled dependency closures.
- Debug symbols and separate development artefacts.

The package manager selects the best compatible artefact according to the active profile and target.

This is likely the most flexible direction, but it increases registry and compatibility complexity.

### 8.5 Package selection policy

The package manager should be able to choose between source and binary artefacts according to explicit policy.

Example:

| Situation | Preferred artefact | Reason |
|---|---|---|
| Normal development on supported desktop | Prebuilt binary, if compatible | Faster iteration |
| Custom compiler flags | Source | Rebuild with requested settings |
| Strict security audit | Source build or independently verified binary | Allows policy-specific verification |
| Offline deployment | Preloaded binary/dependency closure | No network required |
| New embedded target | Source | Target-specific compilation |
| Reproducible release | Pinned, verified binary or controlled source build | Exact artefact provenance |
| Debugging library internals | Source plus debug symbols | Better diagnostics |
| Performance-sensitive release | Profile-compatible prebuilt or optimised source build | Match optimisation requirements |

Do not assume that source builds are automatically safe or binaries automatically unsafe. Both require provenance, integrity, policy and reproducibility controls.

## 9. Cryptographic integrity, hashes and package security

The proposed `#hash` idea should be developed into a formal package-integrity system.

A cryptographic hash can detect whether content has changed relative to a trusted expected hash. It does not, by itself, prove that the original package was trustworthy.

### 9.1 Hashing

Research SHA-256 and SHA-512 as widely supported cryptographic hash functions. Consider modern alternatives such as BLAKE3 for performance, while evaluating ecosystem compatibility and security requirements.

Each package artefact should have a content hash.

Illustrative metadata:

```toml
[package]
name = "LibraryA"
version = "1.2.0"

[artifacts]
source = "sha256:..."
linux_x64_release = "sha256:..."
windows_x64_release = "sha256:..."

[dependencies.LibraryB]
version = "2.4.1"
artifact = "sha256:..."
```

The actual manifest format and hash algorithm policy require research.

### 9.2 What hashes can detect

- Accidental file corruption.
- Download truncation or modification.
- Unexpected changes to source archives.
- Unexpected changes to prebuilt binaries.
- Mismatches between a lockfile and retrieved artefact.
- Changes in a dependency closure.

### 9.3 What hashes cannot prove

A hash alone cannot establish:
- Who created the package.
- Whether the original package was malicious.
- Whether a trusted publisher account was compromised before publication.
- Whether a build process inserted malicious code.
- Whether the source corresponds to the published binary.

For those, Fusion needs signatures, publisher identity, provenance and policy checks.

### 9.4 Proposed package trust layers

| Layer | Mechanism | Purpose |
|---|---|---|
| Content integrity | Cryptographic hash | Detect content changes |
| Publisher identity | Digital signature | Verify who signed a package |
| Registry trust | Trusted registry keys/policies | Establish which registries are accepted |
| Provenance | Build attestation | Record where/how an artefact was built |
| Source-to-binary relationship | Reproducible build or verifiable build evidence | Increase confidence that binary corresponds to source |
| Dependency transparency | SBOM and dependency graph | Show included components |
| Vulnerability intelligence | Advisory database/scanner | Identify known vulnerable versions |
| Policy enforcement | Allow/deny rules | Reject unapproved publishers, licences or dependencies |
| Build isolation | Sandboxing | Limit damage from untrusted build scripts |
| Update control | Lockfiles and review | Prevent unexpected dependency changes |

### 9.5 Package verification workflow

Proposed sequence:

1. Resolve package identity, version, source and target.
2. Retrieve package metadata from an accepted registry.
3. Verify registry metadata and publisher signature.
4. Download source/binary artefacts.
5. Verify content hashes.
6. Verify dependency hashes recursively.
7. Check compatibility and declared build provenance.
8. Evaluate vulnerability, licence and organisation policies.
9. Store verified content in a content-addressable cache.
10. Record exact identities and hashes in the project lockfile.
11. Reverify cached artefacts when required by policy.

A changed hash should cause a hard failure by default. Do not silently accept a changed package under the same immutable version.

### 9.6 Further supply-chain research

Investigate:
- Sigstore and keyless signing concepts.
- TUF (The Update Framework).
- in-toto attestations.
- SPDX and CycloneDX SBOM formats.
- OSV vulnerability database.
- Reproducible Builds project.
- SLSA supply-chain levels.
- Registry compromise and account recovery.
- Package yanking/deprecation and immutable version rules.

Fusion should not invent a cryptographic system if established standards can be integrated.

## 10. Fusion language architecture

Fusion is intended to be more than a convenient syntax layered over C. Its design goals include native performance, explicit resource management, structured memory, concurrency abstractions and interoperability.

### 10.1 Compiler architecture

Proposed conceptual pipeline:

```text
Fusion source
    |
    v
Parser
    |
    v
AST / semantic analysis
    |
    +-- Type checking
    +-- Ownership/resource analysis
    +-- Interface/trait resolution
    +-- Concurrency analysis
    +-- HIDL / external module integration
    |
    v
Intermediate Representation (IR)
    |
    +-- Optimisation
    +-- Memory layout planning
    +-- Execution planning
    |
    v
Backend
    |
    +-- C backend (initial prototype)
    +-- LLVM / native backend (future research)
    +-- Other backends (subject to feasibility)
    |
    v
Executable / library / target artefact
```

The current prototype direction is a Python-based compiler/tool that emits C, with a longer-term goal of Fusion becoming self-hosting. The research should preserve this practical staged approach rather than assume an immediate native backend.

### 10.2 Strong typing

- Catch type errors at compile time.
- Support explicit and inferred types where appropriate.
- Define predictable conversion rules.
- Support generic and composite types.
- Integrate type information with reflection and tooling.

### 10.3 Ownership and resource management

- Ownership as a default design principle.
- Defined cleanup when owned values leave scope.
- Clear rules for borrowing, sharing and transfer.
- Resource-aware diagnostics.
- Explicit rules at external ABI boundaries.

Do not assume Rust's exact borrow checker is necessarily the right model. Research the trade-offs and identify the rules Fusion actually needs.

### 10.4 FSMA – Fusion Structured Memory Architecture

FSMA aims to provide structured, configurable RAM management rather than relying entirely on arbitrary heap allocation.

Potential configurations include:
- Single-value Data Stacks.
- Mixed-type Data Stacks.
- General-purpose Data Stacks.
- String pools.
- Object pools.
- Reusable memory grids.
- Arrays, nested structures, graphs and other configurable layouts.

These are examples of configurations, not a fixed list of built-in stack types. The configuration determines how a Data Stack is used.

Research should investigate:
- Allocation and reclamation strategies.
- Memory locality and cache behaviour.
- Alignment and padding.
- AoS, SoA and AoSoA layouts.
- SIMD/vector access.
- Thread-local and shared pools.
- Fragmentation.
- Ownership and lifetime integration.
- Memory budgets and constrained devices.
- Compiler visualisation and runtime profiling.

### 10.5 Services and concurrency

Fusion's Service concept aims to encapsulate related state, workers and communication.

Potential capabilities:
- Mailboxes and message queues.
- Worker pools.
- Shared-state management.
- Controlled transaction ordering.
- Atomic multi-variable operations.
- Resource expiry and reset policies.
- Partitioned transaction buckets to reduce contention.

Research must distinguish logical atomicity from CPU-level atomic instructions, database transactions and distributed transactions. Define exactly what guarantees Fusion can provide.

### 10.6 Interfaces, traits and reflection

Investigate:
- Interfaces and trait-like contracts.
- Compile-time versus runtime polymorphism.
- Generic constraints.
- Reflection and type metadata.
- JSON typing/marshalling.
- External language bindings.
- ABI compatibility.

### 10.7 Language interoperability and HIDL

Fusion aims to expose external language and hardware functionality through compiler-integrated modules.

Potential sources include:
- C and C++ libraries.
- Existing system libraries.
- Java or other managed-language integrations where practical.
- HIDL supplier/hardware XML definitions that generate Fusion structures, classes and functions.

Research should focus on ABI boundaries, ownership transfer, exception/error mapping, data layout and build integration. Integration must not imply that external code automatically inherits Fusion's safety guarantees.

## 11. Fusion-specific development tools

The following are proposed capabilities. Each may be a separate application, plugin or service behind the `fusion` console.

| Proposed command | Responsibility | Potential separate implementation |
|---|---|---|
| `fusion new` | Create a project | Project generator |
| `fusion init` | Initialise project metadata | Project manager |
| `fusion add` | Add a dependency | Package manager |
| `fusion remove` | Remove a dependency | Package manager |
| `fusion update` | Resolve/update dependencies | Dependency resolver |
| `fusion build` | Build project | Build engine |
| `fusion run` | Build and execute | Runner/runtime manager |
| `fusion test` | Execute tests | Test runner |
| `fusion check` | Type, ownership and resource checks | Compiler analysis service |
| `fusion fmt` | Format source | Formatter |
| `fusion lint` | Static analysis | Linter |
| `fusion doc` | Generate documentation | Documentation generator |
| `fusion bench` | Run benchmarks | Benchmark runner |
| `fusion debug` | Debug an application | Debugger adapter |
| `fusion profile` | Profile CPU/memory/concurrency | Profiler |
| `fusion package` | Create deployment package | Packaging service |
| `fusion publish` | Publish a library/package | Registry client |
| `fusion clean` | Remove generated artefacts | Build/cache manager |
| `fusion target` | Select target and SDK | Target manager |

The console should offer consistent command syntax and output, while individual implementations can be optimised independently.

## 12. Suggested Fusion project structure

Illustrative structure:

```text
MyFusionProject/
|
+-- Fusion.toml
+-- Fusion.lock
+-- README.md
|
+-- src/
|   +-- main.fusion
|   +-- account.fusion
|   +-- transaction.fusion
|
+-- modules/
|   +-- external/
|
+-- tests/
|   +-- account_tests.fusion
|   +-- transaction_tests.fusion
|
+-- benches/
|
+-- docs/
|
+-- config/
|   +-- memory.toml
|   +-- toolchains.toml
|   +-- security.toml
|
+-- build/
```

Research whether generated output should live in `build/`, a hidden tool directory, or a configurable artefact location.

The manifest should describe:
- Project identity and version.
- Fusion compiler compatibility.
- Modules and targets.
- Dependencies and constraints.
- Build profiles.
- Selected toolchain implementations.
- Memory and runtime configuration where applicable.
- Security policy.
- Feature flags.
- Package metadata.

The lockfile should record resolved dependency identities, exact versions, sources, hashes and relevant artefact/build metadata.

## 13. Research questions and required investigations

Claude should investigate these areas in detail.

### 13.1 Ecosystem architecture

1. How does Cargo combine project management, dependency management, building, testing and documentation?
2. Which parts of Cargo are tightly coupled, and which are replaceable?
3. How does Go achieve a simple developer workflow?
4. What can Fusion learn from .NET CLI, MSBuild, NuGet and Roslyn?
5. How do Maven and Gradle model build lifecycles and plugins?
6. What does Zig gain by integrating compiler and build functionality?
7. Should Fusion use a custom build graph, integrate Ninja, or use another engine?
8. When is Bazel-style hermetic and remote building worthwhile?
9. What can CMake, Conan, vcpkg and build2 teach Fusion about native libraries?

### 13.2 Modular and swappable implementations

1. What interface should each toolchain capability expose?
2. Should implementations be processes, libraries, plugins or services?
3. How should version and capability negotiation work?
4. How should the console discover and validate implementations?
5. How can implementations be swapped globally, per project, per profile, per target or per module?
6. How are incompatible implementations rejected?
7. How are diagnostics and output normalised?
8. How are third-party plugins sandboxed?
9. How can remote implementations be supported without making local development dependent on a server?
10. What is the minimum stable contract for the first Fusion CLI?

### 13.3 Development and release profiles

1. How can a fast development profile defer expensive checks without hiding errors until release?
2. Which checks must always run?
3. How should strict security profiles verify dependencies and toolchains?
4. How should release builds be pinned and reproduced?
5. How should constrained devices select minimal compilers, runtimes and libraries?
6. How should profile conflicts be detected?
7. Can a project use different implementations for different modules safely?
8. What compatibility metadata is required at module boundaries?

### 13.4 Package distribution

1. Compare source-only, binary-only, bundled dependency and hybrid package formats.
2. How do Conan and vcpkg handle binary package variants?
3. How does Cargo manage source dependencies and build scripts?
4. How do NuGet and Maven handle transitive dependencies?
5. How can Fusion avoid duplicated bundled dependencies through content-addressable storage?
6. How should the package manager select a compatible binary or fall back to source?
7. How should packages declare target, ABI, compiler and runtime compatibility?
8. How should debug symbols and development artefacts be distributed?
9. How should private registries and offline mirrors work?
10. How should package revocation, deprecation and vulnerability updates be handled?

### 13.5 Package security and integrity

1. Compare SHA-256, SHA-512 and BLAKE3 for package integrity.
2. Define the distinction between content hashes, publisher signatures and build provenance.
3. Research Sigstore, TUF, in-toto and SLSA.
4. Research SPDX and CycloneDX SBOMs.
5. Research OSV vulnerability data.
6. How can Fusion detect a package changing under an immutable version?
7. How should the package cache be verified?
8. How can build scripts be sandboxed?
9. How can a binary be linked to its source and build environment?
10. What trust policy should be enforced by default?

### 13.6 Compiler, memory and concurrency integration

1. How should the compiler expose AST, IR, type and ownership information?
2. What APIs should IDEs and external tools consume?
3. How should FSMA layouts be represented in compiler metadata?
4. How can memory allocation and lifetimes be visualised?
5. How should Services and worker pools expose concurrency diagnostics?
6. Which existing sanitizers and profilers can be integrated?
7. How can compiler backends preserve Fusion's ownership and resource semantics?
8. How should external libraries declare ownership and ABI requirements?

## 14. Recommended phased implementation

Avoid attempting to build a complete ecosystem before the language/compiler foundation is stable.

| Phase | Focus | Expected result |
|---|---|---|
| 1 | Compiler foundation | Parser, types, IR, C backend, diagnostics and basic ownership |
| 2 | Minimal console and project model | `fusion new`, `init`, `check`, `build`, `run` |
| 3 | Basic build engine | Dependency graph, incremental build and target configuration |
| 4 | Package manager foundation | Package metadata, source packages, lockfile and local cache |
| 5 | Integrity and security | Hash verification, signatures, trusted sources and policy |
| 6 | Binary and hybrid packages | Prebuilt artefacts, compatibility selection and source fallback |
| 7 | Modular toolchain contracts | Replaceable build, compiler, linker and test implementations |
| 8 | FSMA tooling | Memory configurations, diagnostics and profiler integration |
| 9 | Concurrency tooling | Service inspection, worker tracing and contention diagnostics |
| 10 | Ecosystem integration | External language modules, HIDL and package registry |
| 11 | Advanced targets | Cross-compilation, constrained devices and additional backends |
| 12 | IDE and visualisation | Compiler APIs, language service and visual tooling |

The phases can overlap where practical, but each should have clear acceptance criteria.

## 15. Architectural principles to preserve

1. **One entry point, modular internals.** `fusion` should be the common console, not a monolithic application.
2. **Stable contracts.** Separate implementations must satisfy explicit interfaces.
3. **Capability-based selection.** Select tools based on declared features and compatibility, not names alone.
4. **Reproducibility.** Record exact dependencies, tools, settings and outputs for release builds.
5. **Security by verification.** Hashes, signatures, provenance and policy checks are separate controls.
6. **Source and binary support.** Do not force every package into one distribution model.
7. **Dependency transparency.** Bundled packages must retain visible dependency metadata.
8. **Target awareness.** Compiler, runtime and package choices must account for platform and hardware constraints.
9. **Compiler integration.** Memory, ownership, types and concurrency information should be accessible to tooling.
10. **Reuse before reinvention.** Integrate mature tools and standards where they fit.
11. **Independent evolution.** The console and contracts should remain stable while implementations improve.
12. **Explicit trade-offs.** Faster development profiles must not be confused with strict release assurance.

## 16. Expected research deliverables from Claude

Produce the following outputs as separate sections or documents.

### A. Ecosystem comparison
- Detailed comparison of the major languages and their toolchains.
- Identify best ideas and recurring weaknesses.
- Distinguish integrated tools from standalone tools.

### B. Fusion toolchain capability specification
- Complete capability taxonomy.
- Which capabilities are essential, optional or future.
- Proposed interfaces and responsibilities.

### C. Modular console architecture
- How `fusion` discovers, selects and invokes implementations.
- Process/plugin/service alternatives.
- Capability negotiation and version compatibility.
- Example project and profile configurations.

### D. Package and dependency architecture
- Source, binary, bundled and hybrid package models.
- Dependency graph and content-addressable storage.
- Lockfile and package manifest proposal.
- Platform/ABI compatibility strategy.

### E. Security architecture
- Hash and signature strategy.
- Registry and publisher trust.
- Provenance and SBOM.
- Build sandboxing.
- Vulnerability policy and update handling.

### F. Build profiles and per-module selection
- Development-fast.
- Development-debug.
- Validation.
- Security-strict.
- Reproducible-release.
- Performance-release.
- Small-binary.
- Embedded-constrained.
- Sanitised-test and benchmark.
- Rules for safe per-module implementation selection.

### G. Phased implementation plan
- Dependencies between phases.
- Minimum viable implementation.
- Risks and complexity.
- Reuse/integration opportunities.
- Acceptance criteria and test strategy.

### H. Architecture decision records
For major decisions, provide:
- Context.
- Options considered.
- Advantages and disadvantages.
- Recommendation.
- Consequences.
- Open questions.

## 17. Research quality requirements

- Use current official documentation and primary sources where possible.
- Cite sources for technical claims.
- Distinguish established capabilities from proposals and assumptions.
- Do not assume all languages or tools have equivalent features.
- Do not assume a single tool is best for all targets.
- Include security, performance, maintenance and implementation-cost trade-offs.
- Do not recommend custom cryptography.
- Do not design a monolithic Fusion CLI that contains every capability.
- Do not make hot-swapping a mechanism for bypassing build reproducibility or security policy.
- Keep the first implementation achievable with the existing Python-to-C compiler prototype.

## 18. Supplied source

The research should use the supplied transcript:

**The President of the C++ Alliance Just Chose Rust. Not for Safety.**

The transcript's central argument is that C++ library management and ecosystem friction can outweigh language-level considerations in some projects. It also highlights the trade-off between convenient dependency ecosystems and the risk introduced by large third-party dependency graphs.

Treat its timing and survey claims as claims made by the video, not independently established universal measurements. Verify important claims against primary sources before using them as architectural evidence.

---

## Closing direction

Fusion should aim for a unified developer experience without forcing a single implementation underneath it.

The proposed model is:

- `fusion` is the console and orchestration entry point.
- Each capability has a defined contract.
- Each capability may have multiple interchangeable implementations.
- Profiles and targets select implementations according to speed, security, size, performance and platform requirements.
- Packages can be built from source, distributed as binaries or supplied with a verified dependency closure.
- Hashes, signatures, provenance and dependency metadata establish integrity and trust.
- The compiler exposes Fusion-specific type, ownership, FSMA and concurrency information to the wider toolchain.

The long-term goal is a language ecosystem that is as convenient to use as Cargo, as modular as a well-designed toolchain, and capable of the low-level control and resource awareness required by Fusion.
