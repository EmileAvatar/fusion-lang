# Fusion Versioning System and Package Manifest Proposal

**Status:** Research and implementation proposal\
**Audience:** Claude Code / Fusion compiler and package-manager
development\
**Purpose:** Define a practical versioning model for Fusion and identify
useful package-manifest features from other language ecosystems for
implementation review.

------------------------------------------------------------------------

## 1. Goals

Fusion should provide a consistent way to identify the version of:

-   Applications
-   Packages and libraries
-   Modules where independently versioned modules are supported
-   Public APIs
-   Build artifacts and deployed binaries
-   The Fusion compiler and runtime

The system should be simple for ordinary projects, extensible for larger
projects, and useful to tooling.

### Design principles

1.  Keep language semantics stable; make implementation strategy
    configurable.
2.  Store package and application release metadata in manifests rather
    than requiring developers to hardcode it in classes.
3.  Use structured version values for comparison, while supporting
    string formatting.
4.  Distinguish package release versions from API compatibility and
    build identity.
5.  Let the compiler/build system generate information that can be known
    reliably at build time.
6.  Start with a small required manifest and make advanced sections
    optional.

## 2. Versioning terminology

  -----------------------------------------------------------------------
  Term                    Example                 Meaning
  ----------------------- ----------------------- -----------------------
  Package version         `2.5.1`                 Published release
                                                  version of a package

  Application version     `1.4.0`                 Release version of an
                                                  application

  API version             `2.0.0`                 Compatibility version
                                                  of the public API

  Build identifier        `145`                   Identifies a particular
                                                  build

  Build metadata          `2.5.1+145`             Additional build
                                                  identity attached to a
                                                  SemVer version

  Prerelease version      `2.0.0-beta.1`          Release candidate or
                                                  development release

  Minimum Fusion version  `1.8.0`                 Minimum
                                                  compiler/toolchain
                                                  version required

  Runtime version         `1.8.2`                 Version of the Fusion
                                                  runtime used to execute
                                                  the program

  Dependency version      `^1.4.0`                Version requirement for
                                                  a dependency
  -----------------------------------------------------------------------

Do not assume these values are interchangeable. For example, a package's
release version does not necessarily describe its API compatibility or
the compiler version used to build it.

## 3. Semantic Versioning

Fusion should consider adopting Semantic Versioning 2.0.0 (SemVer).

The normal format is:

``` text
MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
```

  -----------------------------------------------------------------------
  Part                    Example                 Intended meaning
  ----------------------- ----------------------- -----------------------
  Major                   `2`                     Incompatible public API
                                                  changes

  Minor                   `5`                     Backwards-compatible
                                                  functionality

  Patch                   `13`                    Backwards-compatible
                                                  bug fixes

  Prerelease              `-alpha.1`              Pre-release identifier

  Build metadata          `+145`                  Build metadata; does
                                                  not affect SemVer
                                                  precedence
  -----------------------------------------------------------------------

Examples:

-   `1.0.0` --- first stable release
-   `1.1.0` --- backwards-compatible feature release
-   `1.1.1` --- patch release
-   `2.0.0` --- breaking release
-   `2.0.0-alpha.1` --- alpha release
-   `2.0.0-beta.1` --- beta release
-   `2.0.0-rc.1` --- release candidate
-   `2.0.0+build.145` --- build metadata

**Important:** SemVer is a convention and compatibility contract. The
compiler should not claim that an API is compatible merely because the
author increased the version correctly. Automated API compatibility
checking would be a separate feature.

Reference: <https://semver.org/spec/v2.0.0.html>

## 4. Proposed Fusion `Version` type

Prefer a structured type over storing every version as an arbitrary
string.

Illustrative Fusion syntax (adapt to the current compiler syntax and
naming conventions):

``` fusion
Struct Version {
    int major
    int minor
    int patch
    string prerelease
    string build
}
```

Expected capabilities:

``` fusion
Version installed = Version(1, 5, 0)
Version required = Version(1, 4, 0)

if installed >= required {
    // Installed version meets the requirement.
}

string display = installed.toString()
```

The exact constructor and comparison syntax are proposals, not
requirements.

### Required behaviour to investigate

-   Parse a valid SemVer string into a structured value.
-   Format a structured value as a SemVer string.
-   Compare versions according to SemVer precedence rules.
-   Validate numeric components and prerelease/build identifiers.
-   Distinguish prerelease identifiers from build metadata.
-   Define how invalid versions are reported.
-   Decide whether `Version` belongs in the core language, standard
    library, or package-management library.

### Comparison warning

Do not compare version strings lexicographically. For example, string
ordering can incorrectly place `1.10.0` before `1.9.0`. Compare numeric
components and SemVer prerelease rules instead.

## 5. Runtime interfaces

The original simple interface is useful as a lightweight runtime
contract:

``` fusion
Interface Version {
    string getVersion()
}
```

However, returning a string makes comparisons and structured access
inconvenient. A richer interface could return the `Version` type.

``` fusion
Interface VersionInfo {
    string getName()
    Version getVersion()
    Version getApiVersion()
}
```

An application or package could implement this interface when it needs a
custom runtime representation.

### Recommended distinction

-   Manifest metadata is the authoritative source for declared
    package/application version.
-   Generated build metadata makes manifest information available to
    compiled programs.
-   A runtime interface is an optional API for application code to query
    that information.
-   Developers should not have to manually implement an interface merely
    to expose metadata already known to the compiler.

## 6. Package and application manifest

Rust Cargo uses `Cargo.toml` as a project manifest. Fusion should
consider a similar role for `fusion.project.json`, or another manifest
format already selected by the project.

Illustrative minimal JSON manifest:

``` json
{
  "name": "my-application",
  "version": "1.4.0",
  "description": "Example Fusion application",
  "type": "application"
}
```

Illustrative package manifest:

``` json
{
  "name": "database",
  "version": "2.5.1",
  "description": "Database access package",
  "type": "library"
}
```

These are conceptual examples. Confirm the existing Fusion manifest
schema before implementing or changing field names.

### Suggested manifest responsibilities

-   Identify the project/package.
-   Declare its release version.
-   Declare dependencies and version requirements.
-   Describe the compiler/runtime requirements.
-   Configure build targets and features.
-   Optionally describe authorship, licensing, repository, documentation
    and publication information.
-   Support workspace/monorepo organisation if that becomes a Fusion
    requirement.

## 7. Proposed build information

The build system can embed reproducible, useful metadata into compiled
outputs.

Example diagnostic output:

``` text
Application: MyApplication
Version:     1.4.0
Build:       145
Fusion:      1.8.2
Target:      x86_64-windows

Packages:
    Database:   2.5.1
    Networking: 1.3.0
    Logging:    1.0.4
```

Potential fields:

  -----------------------------------------------------------------------
  Field                   Example                 Notes
  ----------------------- ----------------------- -----------------------
  Project version         `1.4.0`                 From the manifest

  Build number            `145`                   Usually supplied by CI
                                                  or build configuration

  Source revision         `a1b2c3d`               Optional source-control
                                                  commit identifier

  Build timestamp         ISO 8601 timestamp      Consider
                                                  reproducible-build
                                                  implications

  Compiler version        `1.8.2`                 Compiler that produced
                                                  the artifact

  Runtime requirement     `>=1.8.0`               Required runtime range

  Target                  `x86_64-windows`        Compilation target

  Dependency versions     Package/version list    Resolved dependency set

  Build profile           `release`               Such as
                                                  debug/release/custom

  Feature set             `networking,logging`    Features enabled for
                                                  the build
  -----------------------------------------------------------------------

Avoid embedding secrets, local absolute paths, usernames, or other
machine-specific/private information by default.

## 8. Manifest feature research matrix

The following table is a research checklist, not a decision to implement
every feature. Claude Code should inspect the current Fusion compiler,
package manager, build system and manifest schema, then classify each
candidate as **Implement now**, **Implement later**, **Not applicable**,
or **Needs design**.

  ----------------------------------------------------------------------------
  Manifest option /       Language or ecosystem   Why it may be useful for
  feature                 reference               Fusion
  ----------------------- ----------------------- ----------------------------
  `name`                  Rust Cargo, npm, Python Gives each project/package a
                          packaging               stable identity.

  `version`               Rust Cargo, npm, Python Declares the package or
                          packaging               application release version.

  `description`           Rust Cargo, npm, Python Short explanation for
                          packaging               package listings and
                                                  tooling.

  `authors` /             Rust Cargo, Python      Identifies project
  `maintainers`           packaging               maintainers; useful for
                                                  package registries.

  `license`               Rust Cargo, npm, Go     Declares the project's
                          modules                 licensing terms.

  `repository`            Rust Cargo, npm, Python Links to the source
                          packaging               repository.

  `homepage`              Rust Cargo, npm         Links to the project's main
                                                  information page.

  `documentation`         Rust Cargo, Python      Links to API documentation
                          packaging               or user guides.

  `readme`                Rust Cargo, npm, Python Identifies the project
                          packaging               introduction/documentation
                                                  file.

  `keywords` /            Rust Cargo, npm, Python Helps package discovery and
  `categories`            packaging               registry search.

  `edition`               Rust Cargo              Allows language edition or
                                                  compatibility rules to
                                                  evolve without silently
                                                  changing old projects.
                                                  Investigate whether Fusion
                                                  needs language editions.

  `dependencies`          Rust Cargo, npm, Go     Declares packages required
                          modules, Python         by the project.
                          packaging               

  `dev-dependencies`      Rust Cargo, Python      Separates development/test
                          packaging               tools from runtime
                                                  dependencies.

  `build-dependencies`    Rust Cargo              Declares tools/libraries
                                                  needed only while building.

  Dependency version      Rust Cargo, npm, Python Defines acceptable
  requirements            packaging               dependency version ranges.

  Optional dependencies   Rust Cargo, npm, Python Allows integrations or
                          packaging               features to be installed
                                                  only when needed.

  Dependency aliases      Rust Cargo, npm         Allows a dependency to be
                                                  referenced under a different
                                                  local name.

  Git dependencies        Rust Cargo, Go modules  Supports dependencies
                                                  sourced from version-control
                                                  repositories. Consider
                                                  pinning revisions for
                                                  reproducibility.

  Path dependencies       Rust Cargo, npm         Supports local packages
                          workspaces              during development and
                                                  monorepo work.

  Registry/source         Rust Cargo, npm         Allows public, private or
  configuration                                   organisation package
                                                  registries.

  `features`              Rust Cargo              Enables optional
                                                  functionality and groups
                                                  dependency/compile-time
                                                  options.

  Default features        Rust Cargo              Defines which optional
                                                  features are enabled by
                                                  default.

  Feature dependencies    Rust Cargo              Allows one feature to enable
                                                  another feature or optional
                                                  dependency.

  `workspace`             Rust Cargo, npm         Supports multiple related
                          workspaces, Go          packages in one repository.
                          workspaces              

  `members` / `exclude`   Rust Cargo              Defines which projects
                                                  belong to a workspace.

  `package` metadata      Rust Cargo              Provides package identity
                                                  and publication information.

  `lib` target            Rust Cargo              Configures library name,
                                                  source path and output
                                                  forms.

  `bin` targets           Rust Cargo              Supports one or more
                                                  executable targets in a
                                                  package.

  Examples                Rust Cargo              Defines example programs
                                                  that can be built and run.

  Tests                   Rust Cargo, Go          Defines test targets and
                                                  test-specific configuration.

  Benchmarks              Rust Cargo, Go          Supports performance
                                                  benchmark targets.

  Build script            Rust Cargo              Runs controlled build-time
                                                  logic, such as generating
                                                  source or checking native
                                                  dependencies. Requires
                                                  security and reproducibility
                                                  review.

  Compiler requirements   Rust Cargo              Declares the minimum
                          (`rust-version`),       supported Fusion compiler
                          Python packaging        version.

  Runtime requirements    Python packaging and    Declares the
                          other ecosystems        minimum/acceptable Fusion
                                                  runtime version.

  Target platform         Rust Cargo, Go          Describes supported
  restrictions                                    operating systems,
                                                  architectures or target
                                                  environments.

  Conditional             Rust Cargo, Python      Includes dependencies only
  dependencies            packaging               for selected platforms or
                                                  configurations.

  Environment-specific    Rust Cargo, npm and     Supports debug/release and
  configuration           build systems           other build environments.

  Build profiles          Rust Cargo              Defines optimisation, debug
                                                  information and other build
                                                  settings.

  Compiler flags/options  Rust Cargo and C/C++    Allows project-specific
                          build systems           compiler configuration;
                                                  should be constrained and
                                                  portable where possible.

  Linker configuration    Rust Cargo and C/C++    Supports native libraries
                          build systems           and platform-specific
                                                  linking.

  Native library          Rust Cargo, Go, Python  Supports integration with C
  dependencies            packaging               libraries and system
                                                  dependencies.

  Generated source/output Rust Cargo and build    Defines or configures
  directories             systems                 generated build artifacts.

  Environment variables   Rust Cargo and build    Allows controlled build
                          systems                 configuration; avoid storing
                                                  secrets in manifests.

  `include` / `exclude`   Rust Cargo, npm         Controls which files are
  publication files                               included in a package
                                                  release.

  Package metadata        Rust Cargo, Python      Allows ecosystem-specific
  extensions              packaging               metadata without changing
                                                  the core manifest schema for
                                                  every extension.

  Publish configuration   Rust Cargo, npm, Python Controls registry
                          packaging               publication, package
                                                  contents and publication
                                                  metadata.

  Version-control tag     Go modules and release  Helps connect releases to
  convention              tooling                 source-control tags.

  Checksums / lock data   Cargo lockfile, npm     Helps verify dependency
                          lockfiles, Go module    integrity and repeatable
                          checksums               installs. Usually belongs in
                                                  a lockfile or package
                                                  manager database, not the
                                                  main manifest.

  Lockfile policy         Rust Cargo, npm, Go     Defines how exact dependency
                          modules                 resolutions are recorded and
                                                  used.

  Overrides / patches     Rust Cargo, npm         Allows a dependency to be
                                                  replaced temporarily or
                                                  redirected to a maintained
                                                  fork.

  Dependency resolution   Rust Cargo, npm         Defines how conflicting or
  policy                                          compatible dependency
                                                  requirements are resolved.

  Security/advisory       Rust ecosystem, npm     Supports vulnerability
  policy                                          auditing and dependency
                                                  policy checks.

  API compatibility       .NET assembly           Separates public API
  metadata                versioning and SemVer   compatibility from package
                          practices               release numbering. Consider
                                                  whether this should be
                                                  manifest metadata or
                                                  generated API metadata.

  Build metadata          Go build information,   Records compiler, revision,
                          .NET assembly metadata  build number and target
                                                  information for diagnostics.

  Reproducible-build      Rust/Cargo and          Helps ensure the same source
  settings                reproducible-build      and configuration produce
                          ecosystems              equivalent artifacts.

  Signing/provenance      Modern package          Can support artifact
  metadata                registries and build    authenticity and
                          ecosystems              supply-chain verification.
                                                  Keep private signing keys
                                                  outside the manifest.
  ----------------------------------------------------------------------------

### Important manifest-design distinction

Not everything in the table belongs in the main manifest.

Consider three separate files or data sources:

  -----------------------------------------------------------------------
  Location                What belongs there      Examples
  ----------------------- ----------------------- -----------------------
  Project manifest        Developer-declared      Name, version,
                          project configuration   dependencies, targets,
                                                  features

  Lockfile                Exact resolved          Exact package versions,
                          dependency graph        registry checksums,
                                                  source revisions

  Generated build         Facts about a           Compiler version, build
  metadata                particular compiled     number, source
                          artifact                revision, target
  -----------------------------------------------------------------------

This separation avoids turning the project manifest into a mixture of
user configuration, dependency-resolution output and build-machine
state.

## 9. Suggested implementation phases

### Phase 1 --- Basic versioning

-   Define a `Version` structure or standard-library type.
-   Implement SemVer parsing, formatting and comparison.
-   Add a project/package `version` manifest field.
-   Validate the version during manifest loading.
-   Make the version available to compiler/build tooling.

### Phase 2 --- Runtime access

-   Define `VersionInfo` or an equivalent runtime API.
-   Generate application/package version constants or metadata.
-   Expose compiler and runtime versions.
-   Provide a simple diagnostic command or API to inspect versions.

### Phase 3 --- Dependencies and compatibility

-   Define dependency version requirements.
-   Implement version-range matching.
-   Separate package release version from API compatibility metadata.
-   Add minimum compiler/runtime requirements.
-   Consider a lockfile and deterministic dependency resolution.

### Phase 4 --- Advanced manifest features

-   Features and optional dependencies.
-   Workspace support.
-   Multiple library/executable targets.
-   Build profiles and target-specific configuration.
-   Native dependency/linker configuration.
-   Publication metadata and package registry support.

### Phase 5 --- Build provenance and supply-chain features

-   Build number and source revision.
-   Reproducible-build support.
-   Dependency checksums and integrity validation.
-   Artifact signing and provenance, if required.

## 10. Claude Code investigation tasks

Before implementing, inspect the existing Fusion repository and answer
these questions.

1.  What manifest format and schema currently exist? Locate the parser,
    validation logic, documentation and examples.
2.  Is `fusion.project.json` already used for compiler, executable,
    bytecode, interpreter, memory-safety or backend configuration?
3.  Where should package identity and version live: project manifest,
    package manifest, or both?
4.  Does Fusion already have a standard-library type suitable for
    `Version`?
5.  What integer types and string capabilities are available for a
    SemVer implementation?
6.  Can the compiler generate constants or metadata that applications
    can query at runtime?
7.  How are packages, modules and libraries currently identified and
    loaded?
8.  Is there already a dependency resolver or lockfile?
9.  How are compiler and runtime versions currently represented?
10. Which proposed manifest options can be implemented without changing
    language semantics?
11. Which options need a design/specification before implementation?
12. Which features should be postponed until package management and
    build tooling mature?

### Required output from the investigation

Produce a feature assessment table:

  ------------------------------------------------------------------------------
  Feature        Existing       Implementation   Dependencies   Recommendation
                 support        effort                          
  -------------- -------------- ---------------- -------------- ----------------
  Package        Yes / Partial  Low / Medium /   Required       Implement /
  `version`      / No           High             components     Postpone /
                                                                Reject

  SemVer type    Yes / Partial  Low / Medium /   Type system,   Implement /
                 / No           High             standard       Postpone /
                                                 library        Reject

  Runtime        Yes / Partial  Low / Medium /   Compiler       Implement /
  version access / No           High             metadata       Postpone /
                                                                Reject

  Dependency     Yes / Partial  Low / Medium /   Package        Implement /
  constraints    / No           High             resolver       Postpone /
                                                                Reject
  ------------------------------------------------------------------------------

Do not implement the entire manifest feature list automatically. First
inspect the repository, report existing capabilities, identify conflicts
with current design, and propose a staged implementation plan. Preserve
existing manifest compatibility unless a deliberate migration is
approved.

## 11. Reference documentation

### Rust / Cargo

-   Cargo Manifest Reference:
    https://doc.rust-lang.org/cargo/reference/manifest.html
-   Cargo Package ID Specification:
    https://doc.rust-lang.org/cargo/reference/pkgid-spec.html
-   Cargo Features:
    https://doc.rust-lang.org/cargo/reference/features.html
-   Cargo Workspaces:
    https://doc.rust-lang.org/cargo/reference/workspaces.html
-   Cargo Build Scripts:
    https://doc.rust-lang.org/cargo/reference/build-scripts.html
-   Cargo Profiles:
    https://doc.rust-lang.org/cargo/reference/profiles.html
-   Cargo Dependency Specification:
    https://doc.rust-lang.org/cargo/reference/specifying-dependencies.html

### Versioning standards and other ecosystems

-   Semantic Versioning 2.0.0: https://semver.org/
-   Python Packaging --- Project Metadata:
    https://packaging.python.org/en/latest/specifications/pyproject-toml/
-   Python Packaging --- Version Specifiers:
    https://packaging.python.org/en/latest/specifications/version-specifiers/
-   npm `package.json`:
    https://docs.npmjs.com/cli/v11/configuring-npm/package-json
-   Go Modules Reference: https://go.dev/ref/mod
-   Go Build Information: https://pkg.go.dev/runtime/debug#BuildInfo
-   .NET Assembly Versions:
    https://learn.microsoft.com/en-us/dotnet/standard/assembly/versioning

------------------------------------------------------------------------

## 12. Recommended initial direction

The recommended starting point is deliberately small:

1.  A structured SemVer-compatible `Version` type.
2.  A required `version` field for publishable packages and
    applications.
3.  Manifest validation.
4.  Compiler-generated version metadata available at runtime.
5.  Optional `api-version`, minimum compiler version and minimum runtime
    version fields, subject to compatibility design.

Keep the larger manifest feature matrix as a research backlog. Fusion
should adopt features because they solve a real project or ecosystem
requirement, not merely because another language has them.
