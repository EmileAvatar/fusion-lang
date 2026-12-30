# Fusion design principles

The principles every design keeps to - moved from CLAUDE.md "Project notes" (user, 2026-12-30). Read before
designing anything (CLAUDE.md Rule 10); the decisions themselves are in `Decisions.md`.

- **Core concept:** an agnostic language - each project configures features, safety level,
  memory strategy and backend (`settings.toml`)
- **Long-term concurrency goal:** a million requests on one machine with many cores - no
  data races by construction, deadlocks and freezes prevented by rules (any that slip through
  become clear errors), no slowdown - with as small a memory and CPU footprint as
  possible, and very scalable. The core: a resource becomes a service (`service` keyword),
  instead of every caller updating it by hand; manual locking is a last resort
  (`files/Concurrency.md`, `files/Concurrency_Traps.md`, files/FEATURES.md Task 42)
- **Features become settings:** design each feature so a project can switch it in
  `settings.toml` where that makes sense, with a safe default (e.g. `[structs]`: holding
  List / Map on, functions on structs off; a struct may hold an object). Reviewing an idea
  means deciding: a setting, a fixed rule, or discarded (files/FEATURES.md, top)
- **Method names say what they do (user, 2026-10-27):** a verb where possible -
  `copyPart`, `removeLast`, `removeRange`, `insertAll`; a method that changes the
  collection says so, one that copies leaves the original alone. A short familiar name may
  be added as quick typing (sugar) for the clear one: `slice` / `copyPart`, `pop` /
  `removeLast`, `len()` / `length()`
- **Program to an interface, not an implementation (user, 2026-10-28):** code - Fusion's own
  and its libraries - uses an interface where it makes sense (`List`, `Collection`), so the
  implementation behind it can change later; an array is one fixed implementation, a `List`
  has a default one (never null) that can be swapped (the Dependency Inversion Principle)
- **Memory: OWNERSHIP first, always (user, 2026-10-29):** memory stability - no crashes where
  avoidable, no leaks (they cause instability and security holes); GC / MANUAL only where a
  project needs them (`files/Object_Lifetime.md`)
- **No outside price or rate lookups (user, 2026-10-29) - a hard rule:** the core and every
  module (Currency included) never call an external API to fetch prices or exchange rates;
  the developer using them fetches the data and passes it in
- **Guiding rule:** a simple working language first, advanced features after
  (`files/FutureFeaturesCaution.md`). Security principle: never trust code
- **Sugar and structs for readability (user, 2026-12-11):** when designing, look for where syntactic sugar or a
  struct makes Fusion code easier to read - `'ë':'e'` is sugar for `CharacterReplace('ë', "e")` (D.303); `money` and
  `string` are structs for value types where that makes sense. The goal: simple to use, read and understand, yet as
  flexible and as fast as needed - as fast as C or faster, and more capable; so good to use (fast, readable,
  reliable, fun) that developers naturally want to use more of it
- **Performance (user, 2026-11-23):** tune only what actively hinders compiling / building the language until
  self-hosting; then profile against Goose's benchmarks - the goal is nanosecond performance (FEATURES L16.0)
