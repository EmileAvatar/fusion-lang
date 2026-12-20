[< 100 Concurrency](100-Concurrency.md) | [Index](index.md) | [120 Errors >](120-Errors.md) <!-- nav -->

# 110 Generics

## Generics and Templates

**Status:** [PARTLY] the built-in `List<T>` and `Map<K, V>` (18.5); generic functions and types of your own [PLANNED 33]

Description: Type-safe generic programming.

---

### Generic Classes

Description: Parameterized types for reusable code.

```
class Container<T>
    private List<T> items
    
    constructor()
        items = List<T>()
    
    void function add(T item)
        items.append(item)
    
    T function get(int index)
        return items[index]
    
    property Count: int
        get
            return items.length

// Usage
Container<int> intContainer = Container<int>()
intContainer.add(42)

Container<Spaceship> shipContainer = Container<Spaceship>()
shipContainer.add(Spaceship("Alpha", 100.0))
```

---

### Generic Functions

Description: Type-parameterized functions with constraints.

```
// Generic function with constraints
T function findMax<T>(List<T> items) where T implements Comparable<T>
    if items.isEmpty()
        throw Exception("Cannot find max of empty list")
    
    T max = items[0]
    for item in items
        if item.compareTo(max) > 0
            max = item
    end loop
    
    return max

// Usage
List<int> numbers = [1, 5, 3, 9, 2]
int maxNum = findMax<int>(numbers)  // 9
```

---

### Multiple Type Parameters

Description: Functions and classes with multiple generic types.

```
class Dictionary<K, V>
    void function put(K key, V value)
        // Implementation
    
    V function get(K key)
        // Implementation

// Usage
Dictionary<string, int> ages = Dictionary<string, int>()
ages.put("Alice", 30)
int age = ages.get("Alice")
```

### Default type arguments (72.8f, D.372)

`class StateMachine<S = string, E = string>` - a type parameter may name its default; one without a default may not
follow one with (a parse error). Filled in before anything else looks at the types (`fill_type_defaults`,
src/semantic/generics.py).

| # | Written | Result |
|---|---|---|
| 1 | `Box b` / `Box("a", 2)` of `Box<T = string, U = int>` | `Box<string, int>`; the call's types worked out first |
| 2 | `Box<bool>` | `Box<bool, int>` - the rest take their defaults |
| 3 | `class Pair<A = int, B>` | parse error - B has no default after one with a default |
| 4 | `Box<T, U>` - no defaults, `Box` alone | as before - an error |
| 5 | a generic class holding `List<Item<T>>` | its copy holds `List<Item<string>>` - the copy made (fixed 72.8f) |

[< 100 Concurrency](100-Concurrency.md) | [Index](index.md) | [120 Errors >](120-Errors.md) <!-- nav -->
