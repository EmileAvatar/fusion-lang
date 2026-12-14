# src/modules/ - modules and `import` (Task 18.4)

| File | Job |
|---|---|
| `loader.py` | Finds module folders, parses each module once, rewrites every file's names to internal ones (`round` -> `money.round`), checks `public` / `internal` (the folder's namespace shares internal names - 32.2h, D.207), checks a file's namespace / module lines against its folder (57.1), `[libraries]` and import paths (57.3), namespace imports and full names (57.4), Fusion's own modules - `fusion_names` (57.5), merges everything into one program; `import dsl` (72.3, D.332) - `dsl_sugar_source` finds a DSL package's sugar for a file's parser, `make_file_parser` gives a module's files their own module's sugar, a dsl import's public names without the prefix, a name in expanded sugar resolved in its package; `load_program_file` (used by check.py / verify_examples) and module interfaces (`--interface`) |
| `docs.py` | `--docs` (69.2, D.281): `program_docs` - prog.docs.md from the doc comments: the program's public types and functions, then each module it imports; signatures, text, parameters, result, example, Why (69.3) |
| `todo.py` | `--todo` (69.3, D.284): `program_todo` - comment levels 4 (`// TODO`, a `/* */` line starting TODO, `@todo`) and 5 (`@deprecated`) with file and line, from the program and its modules |
| `__init__.py` | Exports `load_program`, `load_program_file`, `make_file_parser`, `ModuleLoader`, `module_interface`, `program_interfaces` |
