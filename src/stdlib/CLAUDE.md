# src/stdlib/ - Fusion's own library modules, written in Fusion

A file here is added to a program by the compiler when the program needs it - nothing to import. The folders are the
namespace Fusion (reserved for these - D.210) and its modules: `Fusion/Currency/` is module Fusion.Currency (57.5).
Any other folder of `Fusion/` is a library module, loaded when a program imports it (`import dsl Fusion.Rules` -
72.8a, D.341; `library_modules()` in src/modules/loader.py lists them).
ASCII only (Rule 2): a character past ASCII is written as a `\uXXXX` escape.

| File | What it is |
|---|---|
| `Fusion/Currency/Currency.fusion` | The Currency module - `Fusion.Currency` (Task 47.2b, D.186): every active ISO 4217 currency (its places and its symbol, at most 4 bytes), and money's rules as statics - divide (`m / n`), split / splitBy (parts that add up), percent, round / roundWith / settle, convert (the developer's rate - never fetched), format. Added by `src/semantic/currency.py` when a program uses money |
| `Fusion/StateMachine/StateMachine.fusion` | Fusion.StateMachine (72.8, D.338, D.339) - a DSL package loaded by `import dsl Fusion.StateMachine`: classes StateMachine, State, Move; notations `machine {name} start {first} {block}`, `state {name} {block} in StateMachine`, `on {event} go {target} [when {test}] in State`; `fire` (an Error when no move), `canFire`, `current`, `history`, `validate` - implements Built, so a mistake is thrown as the machine's block ends (72.10) |
| `Fusion/Rules/Rules.fusion` | Fusion.Rules (72.8, D.340) - `import dsl Fusion.Rules`: `DecisionTable<I, O>`; notations `table {name} {block}`, `when {test...} give {value} in DecisionTable`, `otherwise give {value}`; `decide` (the first true row, else otherwise's; none - it throws), `rowFor`, `complete`, `validate` - implements Built: no `otherwise` is thrown as the table's block ends (72.10) |
| `Fusion/Units/Units.fusion` | Units of measure (72.11, D.354) - built in, not imported: the toy kind `Distance` (um, mm, cm, m, km), each unit with its factor; read for its kinds by `src/semantic/units.py`; the note on why units are explicit (the Mars Climate Orbiter, the Gimli Glider) |
| `Fusion/notations.fusion` | Fusion's own notations (72.7, D.303, D.335-D.337) - the `'x':'y'` replacement pair as a notation of `CharacterReplace(from, to)`, in arguments, in a List and as a value. Read by `src/parser/sugar.py` `builtin_rules()` for every program - notation lines only, no other code |
