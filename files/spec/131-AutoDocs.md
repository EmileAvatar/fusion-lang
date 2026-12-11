[< 130 Comments](130-Comments.md) | [Index](index.md) | [140 Collections >](140-Collections.md) <!-- nav -->

# 131 AutoDocs

## Auto-Documentation

**Status:** [PARTLY] `--docs` built (69.2, D.281) - one Markdown file; HTML with the site later (L15); documentation
comments themselves: [130 Comments](130-Comments.md)

Description: Generate documentation from source comments.

**Documentation Format**:
```
/**
 * @title Spaceship Class
 * @description Main spaceship entity
 * @category Game/Entities
 * @example
 *   Spaceship ship = Spaceship("Enterprise", 100.0)
 */
class Spaceship
```

**Generate** (built - 69.2):
```bash
python main.py prog.fusion --docs      # writes prog.docs.md next to it
```
* The program's own public types and functions first, then each module it imports (Fusion's own library left out)
* Each: its signature, the doc comment's text, the parameters (the doc's words, else type and name), what it returns,
  an example, and a `WHY:` comment in a "Why" part (level 3, D.284)
* Private and protected members never shown (D.115); a property as a property, not its get / set
* Designed: `[docs] generate` / `output` - on every build, into a folder - with self-hosting (35.9, user 2026-12-11)

[< 130 Comments](130-Comments.md) | [Index](index.md) | [140 Collections >](140-Collections.md) <!-- nav -->
