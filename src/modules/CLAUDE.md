# src/modules/ - modules and `import` (Task 18.4)

| File | Job |
|---|---|
| `loader.py` | Finds module folders, parses each module once, rewrites every file's names to internal ones (`round` -> `money.round`), checks `public` / `internal` (the folder's namespace shares internal names - 32.2h, D.207), checks a file's namespace / module lines against its folder (57.1), `[libraries]` and import paths (57.3), namespace imports and full names (57.4), Fusion's own modules - `fusion_names` (57.5), merges everything into one program; `load_program_file` (used by check.py / verify_examples) and module interfaces (`--interface`) |
| `docs.py` | `--docs` (69.2, D.281): `program_docs` - prog.docs.md from the doc comments: the program's public types and functions, then each module it imports; signatures, text, parameters, result, example, Why (69.3) |
| `__init__.py` | Exports `load_program`, `load_program_file`, `make_file_parser`, `ModuleLoader`, `module_interface`, `program_interfaces` |
