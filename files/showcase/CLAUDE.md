# files/showcase/ - sample showcase files (user, 2026-12-01)

**A sample showcase only - not the full definition of Fusion.** Each file shows specific features as a short sample,
tagged [built] / [designed] / [idea] / [rejected], so a reader sees at a glance what Fusion has and plans. The full,
developed definitions are elsewhere:

- The language: files/fusion-language-spec.md and files/spec/, files/fusion.ebnf, Decisions.md
- What works today, with examples that are built and run: files/SYNTAX_REFERENCE.md and examples/
- Every setting, its type, values and default: files/fusionSettings.xml (the compiler's master list) and
  src/config/project_config.py; files/spec/001-TomlSettings.md written from it
- The compiler itself: src/

| File | What it is |
|---|---|
| `Fusion_showcase.fusion` | A sample of every feature, each tagged - kept current (CLAUDE.md auto-update policy) |
| `Fusion_template.fusion` | Each construct's shape and its choices |
| `Ownership.fusion`, `Interfaces.fusion` | Samples for one topic each |
| `Events.fusion` | Events - a complete sample (built, D.277, 68.4); the site shows it on `files/tutorial/special/events.html`; the same program is examples/08_classes/syntax_events and the Learn lesson Fusion Events |
| `fusion.toml` | A sample settings file showing every setting at its default, tagged - not the file the compiler reads (D.227) |
