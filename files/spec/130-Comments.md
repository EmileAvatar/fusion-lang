[< 120 Errors](120-Errors.md) | [Index](index.md) | [131 AutoDocs >](131-AutoDocs.md) <!-- nav -->

# 130 Comments

**Contents**

- [Single-Line Comments](#single-line-comments)
- [Multi-Line Comments](#multi-line-comments)
- [Region Blocks](#region-blocks)
- [Documentation Comments](#documentation-comments)
- [Annotations](#annotations)

## Comments and Code Organization

**Status:** [PARTLY] `//` and `/* */` comments are built (01-04, SYN.029); `'` comments postponed (SYN.031);
region blocks and documentation comments designed (SYN.032 - D.281, D.282); annotations `@deprecated` / `@todo`
built (69.1, D.280); comment levels designed (SYN.036, D.284); `'''` is a block of text, never a comment (D.283)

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

**Features**:
* String literal displays in IDE when collapsed
* Can nest regions
* Helps navigate large files
* No effect on compilation
* IDE shows as: `[+] Initialization Code`

---

### Documentation Comments

Description: Special comments for API documentation generation - read by the documentation
generator ([131 AutoDocs](131-AutoDocs.md)). Designed (SYN.032).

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

[< 120 Errors](120-Errors.md) | [Index](index.md) | [131 AutoDocs >](131-AutoDocs.md) <!-- nav -->
