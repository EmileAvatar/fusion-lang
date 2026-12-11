# src/parser/ - tokens -> AST

| File | What it does |
|---|---|
| `parser.py` | The recursive-descent `Parser`: expressions (by precedence), statements, functions, structs, enums |
| `properties.py` | Properties (68.1, D.273, D.274): a mixin of the Parser - both forms (`public string Name { get; set; }`, `property Name: string { ... }`), accessors in `{ }` or indented, indexed; `property_methods` makes each a `get_Name` / `set_Name` pair (indexed: `_at`) and an auto one's hidden field `__Name`; `PropertyInfo` - what the type checker needs |
| `list_methods.py` | A List of your own (33.3d1, D.174): the List methods Fusion adds to a class implementing `List<T>`, written in Fusion from its core five |
| `ast_nodes.py` | Every AST node class (expressions, statements, declarations, types); the semantic pass fills in `inferred_type` |
| `__init__.py` | Exports `Parser`, `ParserError` and the AST node classes |
