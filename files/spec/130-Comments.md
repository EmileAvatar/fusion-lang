[< 120 Errors](120-Errors.md) | [Index](index.md) | [131 AutoDocs >](131-AutoDocs.md) <!-- nav -->

# 130 Comments

**Contents**

- [Single-Line Comments](#single-line-comments)
- [Multi-Line Comments](#multi-line-comments)
- [Region Blocks](#region-blocks)
- [Documentation Comments](#documentation-comments)
- [Annotations](#annotations)
- [Comment levels](#comment-levels)

## Comments and Code Organization

**Status:** [PARTLY] `//` and `/* */` comments are built (01-04, SYN.029); `'` comments postponed (SYN.031);
region blocks and documentation comments built (69.2, SYN.032 - D.281, D.282); annotations `@deprecated` / `@todo`
built (69.1, D.280); comment levels built - `--docs`, `--todo` (69.3, SYN.036, D.284); `'''` is a block of text, never a comment (D.283)

Description: Code documentation and organizational features.

---

### Single-Line Comments

Description: Two comment styles based on user preference.

* **Double Slash** (Stored as `//` in Fusion)

```
// This is a single-line comment
int count = 10  // End-of-line comment

// Multiple single-line comments
// can be used for longer
// explanations
```

* **Single Quote** (VB style) - **postponed** (SYN.031): off, so that a char literal `'c'` works; maybe only
  at the start of a line

```
' This is a single-line comment
int count = 10  ' End-of-line comment

' Multiple single-line comments
' using single quotes
```

**Note** (once `'` comments are on):
- Both styles work the same
- Fusion stores every comment as `//`
- The editor shows the style the developer prefers

---

### Multi-Line Comments

Description: Block comments spanning multiple lines.

```
/* 
 * This is a multi-line comment
 * Spanning multiple lines
 * Useful for longer explanations
 */

void function processData(Data data)
    /* Quick inline multi-line comment */
    data.process()

/*
 * Function: calculateDistance
 * Parameters:
 *   - x1, y1: First point
 *   - x2, y2: Second point
 * Returns: Distance between points
 */
float function calculateDistance(float x1, float y1, float x2, float y2)
    float dx = x2 - x1
    float dy = y2 - y1
    return sqrt(dx * dx + dy * dy)
```

---

### Region Blocks

Description: Collapsible code sections for IDE organization.

* **Purpose**: Organize large files into logical sections
* **IDE Support**: Regions can be collapsed/expanded in IDE
* **No Runtime Effect**: Pure organizational feature

```
#Region Initialization Code
void function initialize()
    setupSystem()
    loadConfiguration()
    connectDatabase()

void function setupSystem()
    // System setup code
#End Region

#Region Helper Functions
void function helper1()
    // Helper implementation

void function helper2()
    // Helper implementation

private void function internalHelper()
    // Internal helper
#End Region

#Region Data Structures
class DataCache
    // Cache implementation

struct CacheEntry
    string key
    string value
#End Region
```

**Rules** (built - 69.2, D.282):
* A line of its own: `#Region <name>` ... `#End Region`; the case is the developer's (`#region`, `#REGION`,
  `#endregion` too) - Fusion's own code writes `Region`
* Regions nest; one never closed, or an `#End Region` with nothing open - a warning, never an error
* No effect on the program - the line is a comment to the compiler, every line keeps its number
* An editor folds them (the VS Code extension: `[+] Initialization Code`)

**Truth table** - regions (`tests/test_doc_comments.py`, rows 9-13):

| # | Written | Result |
|---|---|---|
| 9 | `#Region` / `#region` / `#REGION`, `#End Region` / `#endregion` around code | the same program as without them |
| 10 | regions nested, each closed | no warning |
| 11 | a `#Region` never closed | a warning naming it |
| 12 | an `#End Region` with nothing open | a warning |
| 13 | code after a region | its line numbers unchanged |

---

### Documentation Comments

Description: `/** ... */` right above a declaration - a function, class, struct, field, property, method or
constructor (built - 69.2, D.281). What an editor shows for it; where a parameter or the result has no doc line,
the editor shows its type and name. Read by `--interface` and by `--docs` ([131 AutoDocs](131-AutoDocs.md)).

```
/**
 * Calculates the distance between two points in 2D space.
 * 
 * @param x1 X coordinate of first point
 * @param y1 Y coordinate of first point
 * @param x2 X coordinate of second point
 * @param y2 Y coordinate of second point
 * @return Distance between the points
 * @example
 *   float dist = calculateDistance(0, 0, 3, 4)  // Returns 5.0
 */
float function calculateDistance(float x1, float y1, float x2, float y2)
    float dx = x2 - x1
    float dy = y2 - y1
    return sqrt(dx * dx + dy * dy)
```

* Its text first, then the tags: `@param name what`, `@return what`, `@example` (the lines after it, until the next
  tag); any other `@tag` kept as written
* Only right above: a blank line between the comment and the declaration parts them; `/* ... */` is no doc comment
* `[docs] checkParams` (default true): an `@param` naming no parameter of its function is a warning; a parameter
  with no `@param` is fine
* A doc comment starting `WHY:` is level 3 - an implementation decision, in a "Why" part of `--docs` (69.3, D.284)

**Truth table** - documentation comments (`tests/test_doc_comments.py`, rows 1-8 and 14-16):

| # | Written | Result |
|---|---|---|
| 1 | text, `@param`, `@return`, `@example` above a function | each read; the example's indentation kept relative |
| 2 | above a class, a field, a property, a method with an annotation between | each its own; a property's on its get / set |
| 3 | a blank line between the comment and the declaration | no doc |
| 4 | `/* ... */` | no doc |
| 5 | `@param c` - no parameter `c` | a warning listing the parameters |
| 6 | the same with `[docs] checkParams = false` | no warning |
| 7 | a parameter with no `@param` | no warning |
| 8 | `[docs] checkParams` in settings.toml; a misspelt setting | read; an error naming the known one |
| 14 | `--docs` | prog.docs.md: signatures, text, parameters, result, example, Why; not main, not get / set |
| 15 | `--docs` on a program that doesn't lex | the error, exit 1 |
| 16 | `--interface` | a module's doc comments as `//` lines above each declaration |

### Annotations

Description: a mark right before a declaration (69.1, D.280) - built-in ones only for now; more may be added
(your own with the capability permissions, R13.2).

```
@deprecated("use area() instead")
int function oldArea(int w, int h)
    return w * h

class Ship
    @deprecated("use crewCount")
    public int crew = 3
    @todo("make it faster")
    public void function sail()
        print("sailing")
```

| Annotation | What it does |
|---|---|
| `@deprecated` / `@deprecated("why")` | a warning at each use: `'oldArea' is deprecated: use area() instead` |
| `@todo("what")` | nothing while compiling; listed by `--todo` (69.3, D.284) |

**Truth table** - each row a test in `tests/test_annotations.py`:

| # | Written | Result |
|---|---|---|
| 1 | a `@deprecated` function called | a warning at the call, naming why |
| 2 | a `@deprecated` class written as a type and made (`Box b = Box()`) | one warning on that line |
| 3 | a `@deprecated` field of a class or a struct read | a warning naming `Ship.crew` / `Point.x` |
| 4 | a `@deprecated` property set and read; no text | a warning at each, without a reason |
| 5 | a `@deprecated` method called outside its class / inside it | a warning / none |
| 6 | a `@deprecated` class const or module const read | a warning naming `Ship.OLD_MAX` / `OLD_LIMIT` |
| 7 | one of two constructors `@deprecated` | a warning only where that one is used |
| 8 | a `@deprecated` class as a parameter's type | a warning at the parameter |
| 9 | `@todo("what")` on a method that is called | no warning |
| 10 | `@pure` - a name Fusion doesn't know | an error listing the known ones |
| 11 | `@todo` without its text | an error |
| 12 | a text with `{...}` in it | an error - written as it is |
| 13 | the same annotation twice on one declaration | an error |
| 14 | an annotation before a statement inside a function | an error |
| 15 | an annotation at the end of the file or the class | an error |
| 16 | an annotation before a class's `static` block | an error |
| 17 | a program with `@deprecated` uses | built and run; the warnings shown |

---

### Comment levels

Description: the six levels of files/future/062-CommentLevels.md - how the documentation sorts what it finds, with
no new syntax and no setting (69.3, D.284).

| Level | What | Written | Where it goes |
|---|---|---|---|
| 0 | names that explain themselves | `userAge`, not `x` | the code |
| 1 | inline comments | `// check the user exists` | the code |
| 2 | documentation comments | `/** ... */` | `--docs`, `--interface`, the editor |
| 3 | implementation decisions | a doc comment starting `WHY:` | the "Why" part of `--docs` |
| 4 | to do | `// TODO ...`, a `/* */` line starting `TODO`, `@todo("what")` | `--todo` |
| 5 | deprecated - to remove | `@deprecated("why")` | `--todo`, and a warning at each use |

```
python main.py prog.fusion --todo
To do (level 4):
  prog.fusion:1: TODO add rate limiting
  prog.fusion:14: @todo Ship.sail - make it faster

Deprecated - to remove (level 5):
  prog.fusion:2: @deprecated oldArea - use area() instead
```

`'''` is a block of text, never a comment - `/* ... */` is the block comment (D.283). Coding hints (an editor
suggesting simpler structure) wait for fusionlib.IDE (SYN.051).

**Truth table** - `--todo` (`tests/test_todo.py`):

| # | Written | Result |
|---|---|---|
| 1 | a `// TODO` line | listed, level 4, its line |
| 2 | `// TODO` at the end of a line of code | listed |
| 3 | a `/* */` comment with a line starting `TODO` | listed |
| 4 | `@todo("what")` on a method | listed as `@todo Ship.sail - what` |
| 5 | `@deprecated` on a function, a field, a property | listed once each, level 5 |
| 6 | `"// TODO"` inside a string | not listed |
| 7 | a TODO in an imported module | listed with the module file's path |
| 8 | nothing marked | `Nothing to do: ...` |
| 9 | a program that doesn't parse | the error, exit 1 |

[< 120 Errors](120-Errors.md) | [Index](index.md) | [131 AutoDocs >](131-AutoDocs.md) <!-- nav -->
