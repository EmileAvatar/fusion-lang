

## 35.16 the stack and large values (approved by the user, 2026-12-29)

#### 35.16 The stack and large values (D.405 - Q.255; research files/Research/Memory/Stack_and_enum_layout.md)

**Settings:** `[build] stackSize` (in fusionSettings.xml, designed - default 8MB); **proposed:** `[memory] boxLargerThan`
(bytes, default 128) - a variant bigger than this is kept on the heap. Both added to the settings files once approved.

| Step | What | Tests |
|---|---|---|
| 35.16a | `[build] stackSize` built in main.py and the self-hosted driver. `[OS]` windows: `-Wl,--stack,N`; macos: `-Wl,-stack_size,0xN`; linux / other: the program raises its own limit at start (`setrlimit`, as GCC does) - the system's own is 8 MB already | a program recursing deeper than 1 MB allows runs; one past the setting is a StackOverflowError |
| 35.16b | An enum with data a C union - the tag, then each variant's fields in a struct of their own inside the union - in the Python compiler (its enum code, every field read) and in codegen.fusion's `enumStruct` | every enum example and test as before; `sizeof` of the self-hosted compiler's Node from about 1.5 KB to under 128 bytes |
| 35.16c | Large on the heap: a variant whose fields take more than `boxLargerThan` boxed, as the enum inside itself already is (35.13d) | an enum with one big variant: the value small, the big one copied and freed right (the leak check) |
| 35.16d | Measured: the parser's frames (`-fstack-usage`), how deep an expression can go, the bootstrap time; the 8 MB stack kept or lowered | the numbers in the research file |

**Order:** 35.16a, b, c, d - before list B (35.1); then HP.6.7.

Done 2026-12-30 (35.16a-d) - the numbers in files/Research/Memory/Stack_and_enum_layout.md section 6.
