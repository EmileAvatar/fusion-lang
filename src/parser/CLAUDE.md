# src/parser/ - tokens -> AST

| File | What it does |
|---|---|
| `parser.py` | The recursive-descent `Parser`: expressions (by precedence), statements, functions, structs, enums |
| `properties.py` | Properties (68.1, D.273, D.274): a mixin of the Parser - both forms (`public string Name { get; set; }`, `property Name: string { ... }`), accessors in `{ }` or indented, indexed; `property_methods` makes each a `get_Name` / `set_Name` pair (indexed: `_at`) and an auto one's hidden field `__Name`; `PropertyInfo` - what the type checker needs; events (68.4, D.277) - `parse_event`: `event (Button) -> void clicked` becomes a hidden List of handlers, `add_` / `remove_` and a private `fire_` (over a copy), `EventInfo` |
| `annotations.py` | Annotations (69.1, D.280): a mixin of the Parser - `read_annotations` reads `@deprecated("why")` / `@todo("what")` (built-in ones only, `KNOWN`) before a top-level declaration, a class member or a struct member, and puts them on what follows as `annotations` (on every method a property or event makes); `annotation_of` |
| `sugar.py` | Notations - sugar declarations (72.3, D.332, D.334): `SugarRule` (its `word` - `notation` or `sugar`, interchangeable, used in messages); `is_sugar_line` / `read_rule` read `notation` / `sugar pattern : replacement` from tokens (its checks - holes only, a hole twice or never used, a replacement that isn't an expression); `collect` - every sugar of a module folder, from tokens alone (a file's parser needs it first); `expand` - the replacement with its holes filled, marked with its package (`sugar_module`). The Parser's `try_sugar` matches them (where a value or a statement starts) |
| `list_methods.py` | A List of your own (33.3d1, D.174): the List methods Fusion adds to a class implementing `List<T>`, written in Fusion from its core five |
| `ast_nodes.py` | Every AST node class (expressions, statements, declarations, types); the semantic pass fills in `inferred_type` |
| `__init__.py` | Exports `Parser`, `ParserError` and the AST node classes |
