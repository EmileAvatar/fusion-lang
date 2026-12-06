# Strings - a configurable string type (Google AI, 2026-12-05)

> From a chat with Google's AI (the user, 2026-12-05), moved here from files/taskSummary2.md. Google's AI knows
> nothing of Fusion - its notes are input, not decisions (CLAUDE.md Rule 3c). For Task 71 (string settings).
>
> Where it differs from Fusion's decisions already made:
> - "safely truncates" on overflow: Fusion never cuts a value silently - past `fixed(n)` it is a
>   CapacityError (D.202; the user's rule: no silent changes)
> - `str[i]` indexing: Fusion's strings index characters and are changed in place (`s[i] = c`, STR.001)
> - Rust / TypeScript / C syntax in its options: Fusion's own form is decided when Task 71 is planned

## The notes as given
this was a chat with google ai to find out its take on various types, sizes, design at the time due to my claude session almost up. below is just reference and google has no knowledge on fusion

Here is a String Type Configuration Cheat Sheet for designing a configurable string type in your fusion language.
It maps out the core dimensions a developer needs to control—from encoding and capacity ceilings to memory layout and pooling.

1. Core String Configuration Dimensions


Setting	Options	Trade-offs & Use Cases
Encoding	UTF-8 (1–4B), UTF-16 (2 or 4B), UTF-32 (4B), ASCII (1B)	UTF-8: Best for network/disk I/O and memory efficiency.
UTF-16: Fast interop with JVM/.NET/Windows APIs; predictable 2-byte BMP indexing.
ASCII: Zero-overhead 1:1 byte-to-char indexing for protocol/systems code.
Length / Capacity Header	8-bit (255B), 16-bit (64KB), 32-bit (4GB), 64-bit (Unlimited)	Determines the maximum byte length and header overhead.
Example: A 16-bit header saves 6 bytes per string over 64-bit when strings never exceed 64 KB.
Allocation & Pooling	Heap (Standard), Interned / Pooled, Arena / Bump, Stack / SSO	Pooled (Interned): Deduplicates identical strings (great for JSON keys, symbols, enums); enables O(1) pointer equality.
Not Pooled: Faster creation/destruction for transient user input or large unique blobs.
SSO (Small String Optimization): Stores strings ≤ 15–23 bytes directly inside the struct with zero heap allocation.
Mutability	Immutable, Mutable (Buffer)	Immutable: Thread-safe, safe to pool/share slices.
Mutable: In-place appends without reallocating (like StringBuilder).
Growth Strategy	Fixed (Truncate/Error), Dynamic (1.5x–2x growth)	Fixed: Guarantees deterministic memory footprint (embedded/DB fields).
Dynamic: Ergonomic general-purpose text building.
Validation	Strict (Checked on creation), Unchecked / Raw	Strict: Guarantees valid Unicode at runtime.
Unchecked: Zero-cost C/FFI buffer wrapping when input is already trusted.


2. Recommended Preset Tiers (Size & Header Blueprint)

Give developers named presets alongside custom parameters so they don't have to calculate bit widths every time:

Preset Name	Header Width	Max Byte Size	Default Pooling	Best Real-World Fit
TinyStr / ShortStr	8-bit (u8)	255 B	SSO / Pooled	Tags, country codes, usernames, dictionary keys.
SmallStr / Text64	16-bit (u16)	64 KB (65,535 B)	Optional	Form inputs, chat messages, config values, SQL TEXT fields.
String (Default)	32-bit (u32)	4 GB (4,294,967,295 B)	Not Pooled	General application text, files, JSON payloads, novels.
BigStr / HugeStr	64-bit (u64)	Unlimited (RAM)	Not Pooled	Genome data, massive log dumps, multi-GB datasets.
Symbol / Atom	16-bit / 32-bit	64 KB	Always Pooled	Identifiers, AST tokens, repeated map keys (O(1) equality).


3. Syntax Design Ideas for Your Language

Depending on whether your language favors type parameters (generics), attributes/modifiers, or builder configs, here are three clean ways to expose this to developers:

Option A: Generic Type Parameters (Compile-time zero-cost)

rust
// String<Encoding, MaxSize, Pooling>
let id: String<UTF8, 64B, Pooled> = "usr_99482";
let body: String<UTF8, 64KB, Heap> = load_article();
let win_path: String<UTF16, 32KB, Stack> = "C:\\Program Files\\App";
Use code with caution.

Option B: Ergonomic Aliases + Custom Config Struct

typescript
// Everyday defaults + explicit power-user overrides
type Tag = StrConfig<{ encoding: "utf8", max: "256B", pooled: true }>;
type Doc = StrConfig<{ encoding: "utf8", max: "4GB", pooled: false, mutable: true }>;
Use code with caution.

Option C: Storage Modifiers (Systems-style)

c
utf8<64KB> pooled my_key = "content-type";
utf16<4GB> raw_buffer = read_file("book.txt");
Use code with caution.

4. Critical Edge Cases to Decide Early

• Index semantics: Decide whether str[i] indexes bytes (fast O(1), like Rust/Go), UTF-16 code units (like JS/Java), or Unicode scalar values / graphemes (O(n), like Swift). Mixing UTF-8 and UTF-16 in the same language makes indexing behavior a top source of developer bugs.
• Pool eviction: If a developer sets pooled = true on a 64KB dynamic string type, decide whether the pool is immortal (never freed, best for compile-time symbols) or reference-counted / weak-referenced (freed when no variables point to it, preventing memory leaks from dynamic user strings).
• Overflow behavior: When a 64KB capped string receives 65,537 bytes, specify whether it panics/throws, returns a Result/Error, or safely truncates at the last valid UTF-8/UTF-16 codepoint boundary.
• Cross-type coercion: Define zero-copy views (StrView / Slice) so a function accepting a generic read-only string can read from a UTF8<64B, Pooled> and a UTF8<4GB, Heap> without converting or copying memory.
If you want, I can:
• Help design the exact memory layout (in bytes/bits) for your string struct header (including SSO bit-packing tricks)
• Draft conversion and slicing rules so your different string configurations interoperate cleanly without excessive copying
