# Review - ChatGPT's versioning and manifest proposal (2026-12-18)

The proposal: [Fusion_Versioning_and_Manifest_Proposal.md](Fusion_Versioning_and_Manifest_Proposal.md) (ChatGPT, for
Task 72.13). Input, not a decision (CLAUDE.md Rule 3c) - where it differs from the user's answers (OpenQuestions
Q.213-Q.217), the user's answers stand.

**The sources, kept in full (user, 2026-12-18)** - the proposal links them but kept none of their text:
- Semantic Versioning 2.0.0 - <https://semver.org/spec/v2.0.0.html> - [Sources/semver-2.0.0.md](Sources/semver-2.0.0.md)
  (CC BY 3.0); the form D.363 follows where it can: major.minor.patch, `-` a pre-release, `+` build data
- The Cargo manifest format - <https://doc.rust-lang.org/cargo/reference/manifest.html> -
  [Sources/cargo-manifest.md](Sources/cargo-manifest.md) (MIT / Apache-2.0); `[package] name, version`, the model
  for `package.toml`; its other fields (`rust-version`, `license`, `authors` ...) the later lines below

#### Where it differs from Fusion's design
- **A structured SemVer type with `>=` comparisons** - the user (2026-12-18): a version stays a string - at least major.minor.patch, then anything (D.363);
  Fusion adds no matching rules - the developer's own code checks what it needs (Q.216). A string compared with `>`
  would put `1.10` before `1.9` (the proposal's warning) - so Fusion gives no ordering on it; the parts are a later
  line (72.13f)
- **`fusion.project.json`** - Fusion's manifest is `settings.toml` (any of .toml / .yaml / .json / .ini - SET);
  `[project] name` / `version` are built (70.3); a library's own is `package.toml` or its module line (Q.213)
- **Dependency ranges (`^1.4.0`), resolution policy, overrides** - not wanted: a build names the exact version of a
  library (Q.216)
- **`VersionInfo` with `getApiVersion()`** - one interface, `Version { string getVersion() }`, as the user designed

#### Taken now (72.13)
- A version on the application and on each library; checked when written (its form)
- Compiler-generated version data in the built program - the developer does not hand-write a class for it
  (the proposal's 5 "Recommended distinction" matches the user's design: Fusion makes each library's `Version`)
- No secrets, local paths or user names written into the built program (its section 7)

#### Later - FEATURES lines
- The Fusion compiler's own version in code and in `--version` - after self-hosting, 0.25 (D.319)
- Build facts in `--version`: build number, target (`x86_64-windows`), the libraries and their versions (section 7)
- The minimum Fusion version a program or library needs - `[language] version` (D.319)
- A lock file with checksums - with signed libraries (39)
- Description, authors, licence, repository in `package.toml` - when libraries are published (Task 39)

#### Not for now
- Features / optional dependencies, workspaces, several targets, build scripts, profiles, registries, publishing -
  package-manager work after 1.0 (D.346)
