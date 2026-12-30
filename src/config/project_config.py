"""Project-level configuration for the Fusion compiler (Task 12.12).

Fusion's core concept is per-project configurability (memory model, safety level, backend,
block style - see CLAUDE.md "Core Concept"), but until now the compiler hardcoded its lexer
settings directly (src/lexer/lexer.py used to construct
IndentationTracker(tab_width=4, allow_mixed=True) with no way to override it). This module
reads an optional `settings.toml` file and produces a ProjectConfig the rest of the compiler
reads instead of hardcoding values.

v1 scope (decided 2026-09-13): only the [indentation] section is actually wired to real
behavior (the lexer's tab_width/allow_mixed). Since then [source] (Task 19.6) reaches the
lexer and [structs] (Task 18.2) reaches the semantic analyzer. [safety] and [backend] are parsed and
validated here but not yet enforced anywhere else in the compiler - reserved for future
work, the same "recognized, not yet implemented" status as the Unique/Shared/Weak keywords
(see Task 12.7). See files/spec/170-Build.md's "Project Configuration" section for
the full schema and the rationale behind each decision (format, lookup order, v1 scope).

A missing settings.toml is not an error - it just means every setting uses its default,
matching the compiler's previous hardcoded behavior exactly (existing single-file examples
and tests are unaffected). A *present but malformed* settings.toml IS an error - deliberately
not silently falling back to defaults, so a typo in the config doesn't silently compile with
different settings than the user intended.
"""

import os
import re
from dataclasses import dataclass, field
from typing import Dict, Optional

from .settings_files import (SettingsFileError, convert, find_in_folder,
                             format_of, read_settings, read_template, FORMAT_FILES, not_built_error)


CONFIG_FILENAME = "settings.toml"

DEFAULT_TAB_WIDTH = 4
DEFAULT_ALLOW_MIXED = True
DEFAULT_SAFETY_MODE = "safe"
DEFAULT_BACKEND = "c"

# Identifiers are ASCII-only by default to block homoglyph attacks (Task 19.6) - a project
# that wants non-English identifiers opts in explicitly.
DEFAULT_ALLOW_UNICODE_IDENTIFIERS = False

# "strict" is referenced by files/fusion-language-spec.md (e.g. Weak<T> causing a compile
# error in strict mode) but not enforced by any pass yet - accepted here so a project can
# already declare its intent, same status as the Unique/Shared/Weak keywords.
# safe (default); strict: every warning is an error; unsafe: the whole project may take direct
# control (memory, assembly, devices - Task 32.0, user 2026-10-28). "normal" is the old "safe"
VALID_SAFETY_MODES = ("safe", "strict", "unsafe")

# "llvm" is Task 11's planned backend - not implemented yet, so not accepted as a value
# until that lands. Keeping the set explicit (rather than accepting anything) means a typo
# like "C" or "clang" fails fast instead of silently doing nothing.
VALID_BACKENDS = ("c",)

# [structs] (Task 18.2, user decisions 2026-10-08). Nesting depth counts levels of structs: a
# struct of plain fields is depth 1, a struct holding one of those is depth 2, and so on.
# Defaults: depth 3 compiles with a warning, depth 4 is an error - a project can lower the
# maximum (1 = no struct inside a struct) or raise it.
DEFAULT_MAX_NESTING_DEPTH = 3
DEFAULT_WARN_NESTING_DEPTH = 3
# A string field holds its own value (not pooled) and can be changed, by default. "pooled" is
# accepted here so a project can declare its intent, but compiling with it is an error until
# Task 17 builds string pooling.
VALID_STRING_STORAGE = ("owned", "pooled")
DEFAULT_STRING_STORAGE = "owned"
DEFAULT_STRING_MUTABLE = True
# string_warn_length is only a guideline (a longer string is kept in full, with a warning).
# The hard limit moved to [strings] max_length in Task 18.3.4b.
DEFAULT_STRING_WARN_LENGTH = 64

# [strings] (Task 18.3.2b, user decision 2026-10-09): text is Unicode stored as UTF-8 by
# default; "ascii" (English only, one byte per character) is for very small or legacy
# devices. utf-16 / utf-32 are named for the future but not implemented yet.
VALID_ENCODINGS = ("utf-8", "ascii")
RESERVED_ENCODINGS = ("utf-16", "utf-32")
DEFAULT_ENCODING = "utf-8"

# [strings] max_length (Task 18.3.4b, user decisions 2026-10-09): strings grow as large as the
# machine allows ("max", the default). A project for a memory-constrained device can set a
# number; a string longer than that is always an error - never cut, because a silent cut
# causes more problems than it solves.
MAX_LENGTH_UNLIMITED = "max"


class ProjectConfigError(Exception):
    """Raised when settings.toml exists but is malformed or contains an invalid value."""


DEFAULT_LOOP_LIMIT = 1000000     # [safety] loopLimit (Task 61.2, D.230)

@dataclass
class IndentationConfig:
    """Mirrors src/lexer/indentation.py's IndentationTracker constructor parameters."""
    tab_width: int = DEFAULT_TAB_WIDTH
    allow_mixed: bool = DEFAULT_ALLOW_MIXED


@dataclass
class SourceConfig:
    """Source-text rules passed to the lexer (Task 19.6)."""
    allow_unicode_identifiers: bool = DEFAULT_ALLOW_UNICODE_IDENTIFIERS
    case_sensitive: bool = True   # false: names that differ only in case are an error (32.11)
    shadowing: bool = False       # a name already used further out: false an error, true the nearest wins (47.12, D.200)
    strict_types: bool = False    # let / var an error - every type written (70.7, D.249)
    max_chain_on_line: int = 0    # a warning for more chained calls than this on one line; 0 off (70.8, D.250)
    min_name_length: int = 3      # strict mode: a shorter variable or parameter name an error; 0 off (70.6, SYN.038)
    nesting_bytes: int = 1        # how deep code may go by the counter's size - 1: 255, 2: 65,535, 4, 8 (HP.10, D.413)
    max_nesting: Optional[int] = None   # a specific limit below the byte size's most; None: "max" (HP.10)

    @property
    def nesting_limit(self) -> int:
        """The deepest brackets and blocks may go - the smaller of the byte size's most and maxNesting."""
        most = (1 << (8 * self.nesting_bytes)) - 1
        return most if self.max_nesting is None else min(most, self.max_nesting)


@dataclass
class StructsConfig:
    """Struct rules passed to the semantic analyzer (Task 18.2).

    Attributes:
        max_nesting_depth: Deepest allowed struct nesting (1 = no nested structs).
        warn_nesting_depth: Warn when a struct reaches this depth (0 = never warn).
        string_storage: "owned" (each struct holds its own string value) or "pooled"
            (reserved - Task 17).
        string_mutable: False makes a string field unchangeable after construction.
        string_warn_length: Warn when a string field holds more characters than this
            (0 = never warn). The string is still kept in full.
        hold_collections: A struct field may be a List or Map (user decision 2026-10-24: on
            by default, since it is built); False makes such a field a compile error.
    """
    max_nesting_depth: int = DEFAULT_MAX_NESTING_DEPTH
    warn_nesting_depth: int = DEFAULT_WARN_NESTING_DEPTH
    string_storage: str = DEFAULT_STRING_STORAGE
    string_mutable: bool = DEFAULT_STRING_MUTABLE
    string_warn_length: int = DEFAULT_STRING_WARN_LENGTH
    hold_collections: bool = True
    functions: bool = False   # methods inside a struct (Task 32.1; decided 2026-10-24: off)


@dataclass
class StringsConfig:
    """How text is stored (Task 18.3.2b).

    Attributes:
        encoding: "utf-8" (default - any Unicode character; len counts characters, lenb
            bytes) or "ascii" (English only; non-ASCII text is a compile error)
        max_length: The most any string may hold, in size_unit (D.312), or None for no limit ("max",
            the default) - a longer string is an error (Task 18.3.4b)
        null_becomes_empty: `s = null` makes s "" (Task 52.12) - false (the default): a compile
            error, since a string is never null (D.138) and nothing changes silently (D.003)
    """
    encoding: str = DEFAULT_ENCODING
    max_length: Optional[int] = None
    size_unit: str = "characters"  # what a string's size counts - "characters" (default) or "bytes" (71.1d, D.312)
    null_becomes_empty: bool = False
    assignment: str = "copy"        # "copy" (default) or "move" - a string owned as a List is (70.2, D.244)


# Standard-library layers (Task 18.5.6): each adds to the one before it
STDLIB_LAYERS = ('core', 'alloc', 'std')


@dataclass
class StdlibConfig:
    """How much of the standard library a project may use (Task 18.5.6).

    Attributes:
        layer: "std" (default - everything: console, files, arguments), "alloc" (no operating
            system: text, bytes, lists, maps, but no print or files) or "core" (no heap:
            numbers, chars, bools, arrays) - for embedded devices
    """
    layer: str = 'std'


@dataclass
class NumbersConfig:
    """How numbers convert (Task 27.2f, user decision 2026-10-17).

    Attributes:
        auto_widening: False (default) - an int used as a float must fit exactly (a float
            holds whole numbers exactly only up to 16,777,216): a written number that doesn't
            is a compile error, any other value is checked while running (PrecisionError).
            True - the int becomes a float automatically; every place it happens gets a
            warning
    """
    auto_widening: bool = False
    overflow_wrap: bool = False   # overflowWrap (Task 32.0): whole-number + - * wraps around
    rounding: str = 'halfEven'    # rounding (47.8, D.177): a decimal's * / and round without a mode written


@dataclass
class BuildConfig:
    """What the built program does (user decision 2026-10-28).

    Attributes:
        wait_at_exit: True - the program waits for a key before its window closes, so its
            output (or an error) can be read when it was started by double-clicking - for
            development, the examples and testing, or an app that should show its details to
            the customer. False (the default) - it closes at once, as a finished app should.
            --headless and redirected input / output never wait
    """
    wait_at_exit: bool = False
    mode: str = "debug"         # [build] mode - debug / release: release leaves the running asserts out (62.3)
    stack_size: int = 8 * 1024 * 1024   # [build] stackSize - the main thread's stack, the same on every system (35.16a, D.405)


@dataclass
class ConditionsConfig:
    """Numbers as conditions (Task 30.9, user decisions 2026-10-27).

    Attributes:
        numbers: "positive" (default) - in an `if` / `while` condition a number is true when
            above zero (zero and negatives false); "nonzero" - true when not zero (C, Python,
            JavaScript); "off" - a condition must be a bool. Only conditions: `bool b =
            count` is always an error
        not_around_guard: `!` around a `?.` test (Task 52.7, D.116) - false (the default): a
            compile error, null is handled on its own; true: allowed, with a warning
    """
    numbers: str = "positive"
    not_around_guard: bool = False


CONDITION_NUMBERS = ("positive", "nonzero", "off")


@dataclass
class CollectionsConfig:
    """Collections (Task 32.4, user decision 2026-10-31 - Decisions.md D.058).

    Attributes:
        allow_change_while_looping: True lets a collection class of your own be changed
            inside a loop over it (its own rules decide). False (the default): blocked, as
            Fusion's own collections always are.
    """
    allow_change_while_looping: bool = False


@dataclass
class ArraysConfig:
    """Arrays (Task 45.13, D.145) - in bytes.

    Attributes:
        stack_warn: an array on the stack larger than this is a warning (16KB); also the line
            between a small and a large array
        stack_limit: larger than this on the stack is a compile error (64KB)
    """
    stack_warn: int = 16 * 1024
    stack_limit: int = 64 * 1024
    order: str = "columns"      # which dimension first - "columns" / "rows" / "depthRows" (45.12, 45.15, D.148)
    csv_many_dimensions: bool = True   # toCSV on 3 dimensions or more (45.11b, D.151)
    storage: str = "flat"       # how many dimensions are stored - "flat"; "rect" later (45.15, D.144, D.164)


@dataclass
class GenericsConfig:
    """Generics of the program's own (Task 33, D.168).

    Attributes:
        enabled: generic functions, structs and classes allowed (default true); off - a generic
            declaration is an error (the built-in List<T> / Map<K, V> stay)
        shared_statics: a generic class's statics - false (default) one set per copy (`Box<int>.made`),
            true one set for all copies (`Box.made`) (33.3c, D.173)
    """
    enabled: bool = True
    shared_statics: bool = False


@dataclass
class EnumsConfig:
    """Enums (Task 47.3, D.194).

    Attributes:
        upper_case_names: a value name not in capitals (`Mars`) - "false" (default) allowed, no warning;
            "true" a warning; "strict" an error
    """
    upper_case_names: str = "false"


@dataclass
class UnitsConfig:
    """Units of measure (72.11, D.355).

    Attributes:
        convert: a value in another unit of the same kind going into a fixed unit (`double<Units.Distance<m>>`) -
            "error" (default): a compile error, converted by hand with .to(m); "auto": converted
    """
    convert: str = "error"


@dataclass
class RangesConfig:
    """Ranges in a loop: `for i in 0...13 step 5` (Task 33.2g, D.170).

    Attributes:
        strict_step: a step that doesn't land on the range's end - false (default) a warning, only the
            values within the range run; true a compile error
        decimals: ranges over float, double, decimal and money (47.6) - false (default) an error saying
            how to turn them on
        step_required: a range of decimals must write its step - true (default); false uses default_step
        default_step: the step of a range of decimals written without one (when not required) - 0.1
        range_max_step: how many places the finest step has - 3 (0.001); finer is an error
    """
    strict_step: bool = False
    decimals: bool = False
    step_required: bool = True
    default_step: str = "0.1"
    range_max_step: int = 3


@dataclass
class MemoryConfig:
    """Memory (Task 48, files/Ownership.md - Decisions.md D.014, D.102).

    Attributes:
        assignment: "move" (the default since Task 48.9, D.102) - `Car b = a` hands the
            object over and `a` can't be used until it gets a new value (`byVal a` copies,
            `byRef a` borrows); "share" - two names, one object. Written in settings.toml as
            `[memory] ownership` since Task 48.11 (D.124): "strict" = "move" with every
            ownership rule, "relaxed" = "share" with the rules loosened.
        move_field_out: a field may be moved out of a struct the function owns, as in Rust -
            the struct can't be used afterwards until it gets a new value. False (the
            default): a struct's fields are only borrowed (D.026, user 2026-11-03).
    """
    assignment: str = "move"
    move_field_out: bool = False
    copy: str = "deep"              # what copy(x) makes - "deep" or "shallow" (70.1, D.033); copyDeep / byVal always deep
    box_larger_than: int = 128      # [memory] boxLargerThan - an enum value's data above it on the heap (35.16c, D.405)

    @property
    def ownership(self) -> str:
        """`[memory] ownership` (Task 48.11, D.124): "strict" (default) or "relaxed"."""
        return "strict" if self.assignment == "move" else "relaxed"


@dataclass
class InterfacesConfig:
    """Interfaces (Task 32.5a, user decision 2026-10-28 - Decisions.md D.006).

    Attributes:
        default_methods: True lets an interface's function have code - used by a class that
            doesn't give its own. False (the default): an interface names its functions only.
    """
    default_methods: bool = False


@dataclass
class DocsConfig:
    """Documentation comments (Task 69.2, D.281).

    Attributes:
        check_params: True (the default) - an `@param` naming no parameter of its function is a warning.
    """
    check_params: bool = True


@dataclass
class VisibilityConfig:
    """Who can use what (Task 32.2h, user decisions 2026-10-30).

    Attributes:
        required: True makes writing the level (public / internal / private) on every
            top-level item and class member mandatory - a missing one is an error. False
            (the default): nothing written means the default for that item.
    """
    required: bool = False


@dataclass
class ModulesConfig:
    """Module settings (Task 44.1, user decision 2026-10-26).

    Attributes:
        variables: Module-level variables - state shared by a module's functions (`int count
            = 0` outside any function). Allowed by default; false makes them a compile error.
            Module-level constants are always allowed
    """
    variables: bool = True


@dataclass
class ErrorsConfig:
    """Which ways of handling errors a project uses (Task 26.5, user decision 2026-10-09:
    both on by default, both can be turned off).

    Attributes:
        returns: Go-style error returns - `T, Error function`, `return Error(...)`, capturing
            `T x, Error err = f()`
        exceptions: try / catch / finally / throw. With both off, an error nobody can
            capture still stops the program with its message
    """
    returns: bool = True
    exceptions: bool = True
    stack_traces: bool = True       # [errors] stackTraces - every error carries a stack trace (67.1, FUN.013)
    mark_failing: bool = False      # [errors] markFailing - a call whose error can leave needs `?` (67.3, D.269)
    fallback: bool = False          # [errors] fallback - `f() ? default` allowed (67.3, D.269)
    max_trace_lines: int = 64       # [errors] maxTraceLines - lines a trace keeps; 0 = "max", no cap (70.0, D.268)


@dataclass
class ProjectConfig:
    """Resolved project configuration - either loaded from settings.toml or all defaults.

    Attributes:
        indentation: Wired to the lexer (Task 12.12 v1 scope).
        source: Wired to the lexer - Unicode identifier opt-in (Task 19.6).
        structs: Wired to the semantic analyzer - nesting depth and string field rules
            (Task 18.2).
        safety_mode: Reserved for future strict-mode enforcement - not yet read by any pass.
        backend: Reserved for Task 11's LLVM backend - not yet read by any pass (only "c"
            exists today, so there is only one legal value right now).
        source_path: Path to the settings.toml that was loaded, or None if no file was found
            and every field above is a default.
    """
    indentation: IndentationConfig = field(default_factory=IndentationConfig)
    source: SourceConfig = field(default_factory=SourceConfig)
    structs: StructsConfig = field(default_factory=StructsConfig)
    strings: StringsConfig = field(default_factory=StringsConfig)
    stdlib: StdlibConfig = field(default_factory=StdlibConfig)
    errors: ErrorsConfig = field(default_factory=ErrorsConfig)
    numbers: NumbersConfig = field(default_factory=NumbersConfig)
    modules: ModulesConfig = field(default_factory=ModulesConfig)
    # `[libraries]` (Task 57.3, D.206, D.213): a namespace -> its folder, relative to the settings file's folder
    libraries: Dict[str, str] = field(default_factory=dict)
    # `[libraries] Tax = { folder = "...", version = "1.4.2" }` (72.13, D.361): the version the build uses, by namespace
    library_versions: Dict[str, str] = field(default_factory=dict)
    visibility: VisibilityConfig = field(default_factory=VisibilityConfig)
    interfaces: InterfacesConfig = field(default_factory=InterfacesConfig)
    docs: DocsConfig = field(default_factory=DocsConfig)
    memory: MemoryConfig = field(default_factory=MemoryConfig)
    collections: CollectionsConfig = field(default_factory=CollectionsConfig)
    arrays: ArraysConfig = field(default_factory=ArraysConfig)
    generics: GenericsConfig = field(default_factory=GenericsConfig)
    ranges: RangesConfig = field(default_factory=RangesConfig)
    enums: EnumsConfig = field(default_factory=EnumsConfig)
    units: UnitsConfig = field(default_factory=UnitsConfig)
    conditions: ConditionsConfig = field(default_factory=ConditionsConfig)
    build: BuildConfig = field(default_factory=BuildConfig)
    safety_mode: str = DEFAULT_SAFETY_MODE
    max_call_depth: Optional[int] = None   # [safety] max_call_depth - None: "max" (Task 27.2c)
    max_iterations: int = 0                # [safety] maxIterations - 0: no limit (Task 56.5, D.218)
    loop_limit: int = 1000000              # [safety] loopLimit - a `loop` without a sure end (Task 61.2, D.230)
    backend: str = DEFAULT_BACKEND
    source_path: Optional[str] = None
    settings_format: str = "TOML"   # [project] fusionSettingFormat (Task 31)
    project_name: str = ""          # [project] name - the program's file name; "" the source file's (70.3)
    project_version: str = ""       # [project] version - "" none; set, the program answers --version (70.3)
    version_libraries: bool = False   # [project] versionLibraries - --version lists each library's too (72.13, D.365)
    project_main: str = ""          # [project] main - the file `python main.py` builds when given none (70.3)
    messages: list = field(default_factory=list)   # created / converted - main.py prints them
    warnings: list = field(default_factory=list)   # main.py prints them (errors in strict mode)


def find_config_file(source_path: str) -> Optional[str]:
    """Look for settings.toml next to `source_path`, then in the current working directory.

    This lookup order (source file's own directory first, then cwd) matches Fusion's
    current single-file compilation model - there is no multi-file project/workspace
    concept yet, so a parent-directory walk (like git's .git or npm's package.json) would
    be solving a problem that doesn't exist yet. Revisit if/when Fusion gains a real
    multi-file project structure.
    """
    # Task 31: settings.toml, settings.yaml / .yml, settings.json or settings.ini - in each folder the
    # first of TOML, YAML, JSON, INI wins
    source_dir = os.path.dirname(os.path.abspath(source_path))
    return find_in_folder(source_dir) or find_in_folder(os.getcwd())


def _require_table(data: dict, key: str, config_path: str) -> dict:
    section = data.get(key, {})
    if not isinstance(section, dict):
        raise ProjectConfigError(f"{config_path}: [{key}] must be a table")
    return section


def _is_int(value) -> bool:
    # bool is a subclass of int in Python - `true` must not pass as the number 1
    return isinstance(value, int) and not isinstance(value, bool)


def _load_structs_section(data: dict, config_path: str) -> StructsConfig:
    """Parse and validate the [structs] section (Task 18.2)."""
    structs = StructsConfig()
    section = _require_table(data, "structs", config_path)

    known = {"maxNestingDepth", "warnNestingDepth", "stringStorage", "stringMutable",
             "stringWarnLength", "holdCollections", "functions"}
    if "string_max_length" in section:
        raise ProjectConfigError(
            f"{config_path}: structs.string_max_length has moved to [strings] maxLength (it now "
            f"limits every string, and defaults to \"max\" = no limit)")
    for key in section:
        if key not in known:
            raise ProjectConfigError(
                f"{config_path}: unknown setting structs.{key} (known: {sorted(known)})"
            )

    if "maxNestingDepth" in section:
        value = section["maxNestingDepth"]
        if not _is_int(value) or value < 1:
            raise ProjectConfigError(
                f"{config_path}: structs.maxNestingDepth must be an integer of at least 1 "
                f"(1 = no struct inside another struct), got {value!r}"
            )
        structs.max_nesting_depth = value
    if "warnNestingDepth" in section:
        value = section["warnNestingDepth"]
        if not _is_int(value) or value < 0:
            raise ProjectConfigError(
                f"{config_path}: structs.warnNestingDepth must be an integer of at least 0 "
                f"(0 = never warn), got {value!r}"
            )
        structs.warn_nesting_depth = value
    if "stringStorage" in section:
        value = section["stringStorage"]
        if value not in VALID_STRING_STORAGE:
            raise ProjectConfigError(
                f"{config_path}: structs.stringStorage must be one of "
                f"{list(VALID_STRING_STORAGE)}, got {value!r}"
            )
        structs.string_storage = value
    if "stringMutable" in section:
        value = section["stringMutable"]
        if not isinstance(value, bool):
            raise ProjectConfigError(
                f"{config_path}: structs.stringMutable must be a boolean, got {value!r}"
            )
        structs.string_mutable = value
    if "stringWarnLength" in section:
        value = section["stringWarnLength"]
        if not _is_int(value) or value < 0:
            raise ProjectConfigError(
                f"{config_path}: structs.stringWarnLength must be an integer of at least 0 "
                f"(0 = never warn), got {value!r}"
            )
        structs.string_warn_length = value
    if "functions" in section:
        value = section["functions"]
        if not isinstance(value, bool):
            raise ProjectConfigError(
                f"{config_path}: structs.functions must be a boolean, got {value!r}")
        structs.functions = value
    if "holdCollections" in section:
        value = section["holdCollections"]
        if not isinstance(value, bool):
            raise ProjectConfigError(
                f"{config_path}: structs.holdCollections must be a boolean, got {value!r}")
        structs.hold_collections = value
    return structs


def _load_strings_section(data: dict, config_path: str) -> StringsConfig:
    """Parse and validate the [strings] section (Task 18.3.2b)."""
    strings = StringsConfig()
    section = _require_table(data, "strings", config_path)
    known = {"encoding", "maxLength", "nullBecomesEmpty", "assignment", "sizeUnit"}
    for key in section:
        if key not in known:
            raise ProjectConfigError(
                f"{config_path}: unknown setting strings.{key} (known: {sorted(known)})")
    if "sizeUnit" in section:                                           # Task 71.1d (D.312)
        value = section["sizeUnit"]
        if value not in ("characters", "bytes"):
            raise ProjectConfigError(
                f"{config_path}: strings.sizeUnit must be \"characters\" or \"bytes\", got {value!r}")
        strings.size_unit = value
    if "assignment" in section:                                         # Task 70.2 (D.244)
        value = section["assignment"]
        if value not in ("copy", "move"):
            raise ProjectConfigError(
                f"{config_path}: strings.assignment must be \"copy\" or \"move\", got {value!r}")
        strings.assignment = value
    if "nullBecomesEmpty" in section:                                   # Task 52.12
        value = section["nullBecomesEmpty"]
        if not isinstance(value, bool):
            raise ProjectConfigError(
                f"{config_path}: strings.nullBecomesEmpty must be a boolean, got {value!r}")
        strings.null_becomes_empty = value
    if "maxLength" in section:
        value = section["maxLength"]
        if value == MAX_LENGTH_UNLIMITED:
            strings.max_length = None
        elif _is_int(value) and value >= 1:
            strings.max_length = value
        else:
            raise ProjectConfigError(
                f"{config_path}: strings.maxLength must be \"{MAX_LENGTH_UNLIMITED}\" (no limit) or a "
                f"positive number, in sizeUnit (TOML can't calculate, so write 64 * 64 as "
                f"4096), got {value!r}")

    if "encoding" in section:
        value = section["encoding"]
        if value in RESERVED_ENCODINGS:
            raise ProjectConfigError(
                f"{config_path}: strings.encoding = {value!r} is reserved for the future, not "
                f"implemented yet - use 'utf-8' or 'ascii'")
        if value not in VALID_ENCODINGS:
            raise ProjectConfigError(
                f"{config_path}: strings.encoding must be one of {list(VALID_ENCODINGS)} "
                f"(utf-16 / utf-32 reserved), got {value!r}")
        strings.encoding = value
    return strings


def _load_stdlib_section(data: dict, config_path: str) -> StdlibConfig:
    """Parse and validate the [stdlib] section (Task 18.5.6)."""
    stdlib = StdlibConfig()
    section = _require_table(data, "stdlib", config_path)
    for key in section:
        if key != "layer":
            raise ProjectConfigError(
                f"{config_path}: unknown setting stdlib.{key} (known: ['layer'])")
    if "layer" in section:
        if section["layer"] not in STDLIB_LAYERS:
            raise ProjectConfigError(
                f"{config_path}: stdlib.layer must be one of {list(STDLIB_LAYERS)}, "
                f"got {section['layer']!r}")
        stdlib.layer = section["layer"]
    return stdlib


def _load_numbers_section(data: dict, config_path: str) -> NumbersConfig:
    """Parse and validate the [numbers] section (Task 27.2f)."""
    numbers = NumbersConfig()
    section = _require_table(data, "numbers", config_path)
    for key, value in section.items():
        if key not in ("autoWidening", "overflowWrap", "rounding"):
            raise ProjectConfigError(
                f"{config_path}: unknown setting numbers.{key} (known: ['autoWidening', "
                f"'overflowWrap', 'rounding'])")
        if key == "rounding":
            modes = ("halfEven", "halfUp", "down", "up", "exact")
            if value not in modes:
                raise ProjectConfigError(
                    f"{config_path}: numbers.rounding must be one of {list(modes)}, got {value!r}")
            numbers.rounding = value
            continue
        if not isinstance(value, bool):
            raise ProjectConfigError(
                f"{config_path}: numbers.{key} must be true or false, got {value!r}")
        if key == "autoWidening":
            numbers.auto_widening = value
        else:
            numbers.overflow_wrap = value   # 255 + 1 in a byte: 0 instead of an OverflowError
    return numbers


def _load_modules_section(data: dict, config_path: str) -> ModulesConfig:
    """Parse and validate the [modules] section (Task 44.1)."""
    modules = ModulesConfig()
    section = _require_table(data, "modules", config_path)
    for key, value in section.items():
        if key != "variables":
            raise ProjectConfigError(
                f"{config_path}: unknown setting modules.{key} (known: ['variables'])")
        if not isinstance(value, bool):
            raise ProjectConfigError(
                f"{config_path}: modules.variables must be true or false, got {value!r}")
        modules.variables = value
    return modules


def _load_libraries_section(data: dict, config_path: str, versions: Optional[Dict[str, str]] = None) -> Dict[str, str]:
    """Parse the [libraries] section (Task 57.3, D.206, D.213): each external library the project imports - its
    namespace and its folder (`SQL = "C:/vendor/SQL"`); a relative folder is from the settings file's folder. A
    library may also name the version the build uses (72.13): `{ folder = "...", version = "1.4.2" }` - into
    `versions`."""
    section = _require_table(data, "libraries", config_path)
    libraries = {}
    for namespace, folder in section.items():
        if isinstance(folder, dict):          # `Tax = { folder = "libs/Tax", version = "1.4.2" }` (72.13, D.361)
            unknown = sorted(set(folder) - {'folder', 'version'})
            version = folder.get('version')
            if unknown or 'folder' not in folder:
                raise ProjectConfigError(
                    f"{config_path}: libraries.{namespace} - a library is its folder, or {{ folder = \"...\", "
                    f"version = \"1.4.2\" }}" + (f" - not {', '.join(unknown)}" if unknown else ""))
            if version is not None:
                from src.modules.loader import VERSION_FORM
                if not isinstance(version, str) or not VERSION_FORM.fullmatch(version):
                    raise ProjectConfigError(
                        f"{config_path}: libraries.{namespace}.version = {version!r} - a version is at least three "
                        f"numbers, major.minor.patch (\"1.4.2\"), then anything after (\"1.4.2.0\", \"1.4.2-beta\") "
                        f"(D.363)")
                if versions is not None:
                    versions[namespace] = version
            folder = folder['folder']
        if not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)*', namespace):
            raise ProjectConfigError(
                f"{config_path}: libraries.{namespace} - a library is named by its namespace, as SQL or "
                f"com.example.SQL")
        if namespace.split('.')[0] == 'Fusion':
            raise ProjectConfigError(
                f"{config_path}: libraries.{namespace} - the namespace Fusion is reserved for Fusion's own "
                f"modules (D.210)")
        if not isinstance(folder, str) or not folder.strip():
            raise ProjectConfigError(
                f"{config_path}: libraries.{namespace} must be the library's folder, as \"C:/vendor/SQL\"")
        libraries[namespace] = os.path.join(os.path.dirname(os.path.abspath(config_path)), folder)
    return libraries


def _load_collections_section(data: dict, config_path: str) -> CollectionsConfig:
    """Parse and validate the [collections] section (Task 32.4)."""
    collections = CollectionsConfig()
    section = _require_table(data, "collections", config_path)
    for key, value in section.items():
        if key != "allowChangeWhileLooping":
            raise ProjectConfigError(
                f"{config_path}: unknown setting collections.{key} (known: ['allowChangeWhileLooping'])")
        if not isinstance(value, bool):
            raise ProjectConfigError(
                f"{config_path}: collections.allowChangeWhileLooping must be true or false, got {value!r}")
        collections.allow_change_while_looping = value
    return collections


def parse_bytes(value, where: str) -> int:
    """A size in bytes (Task 45.13): a whole number, or text with a unit - "512B", "16KB", "1MB"
    (KB = 1024 bytes). Never below 1."""
    import re
    if isinstance(value, int) and not isinstance(value, bool):
        number = value
    else:
        found = (re.fullmatch(r'\s*(\d+)\s*(b|kb|mb)?\s*', value, re.IGNORECASE)
                 if isinstance(value, str) else None)
        if found is None:
            raise ProjectConfigError(
                f"{where} must be a size in bytes - a whole number, or e.g. \"512B\", \"16KB\", \"1MB\" - "
                f"got {value!r}")
        unit = (found.group(2) or 'b').lower()
        number = int(found.group(1)) * {'b': 1, 'kb': 1024, 'mb': 1024 * 1024}[unit]
    if number < 1:
        raise ProjectConfigError(f"{where} must be at least 1 byte, got {value!r}")
    return number


def _load_arrays_section(data: dict, config_path: str) -> ArraysConfig:
    """Parse and validate the [arrays] section (Task 45.13, D.145)."""
    arrays = ArraysConfig()
    section = _require_table(data, "arrays", config_path)
    known = {"stackWarn": "stack_warn", "stackLimit": "stack_limit", "order": "order",
             "csvManyDimensions": "csv_many_dimensions", "storage": "storage"}
    for key, value in section.items():
        if key not in known:
            raise ProjectConfigError(
                f"{config_path}: unknown setting arrays.{key} (known: {sorted(known)})")
        if key == "storage":
            # 45.15: "flat" (one block, the default); RECT comes later (D.164); JAGG is per array only (D.153)
            if value == "rect":
                raise ProjectConfigError(
                    f"{config_path}: arrays.storage = \"rect\" comes later (D.164) - \"flat\" for now")
            if value == "jagg":
                raise ProjectConfigError(
                    f"{config_path}: arrays.storage can't be \"jagg\" - a jagged array says so where it is made: "
                    f"a growable array, then j.setStorage(JAGG) (D.153)")
            if value != "flat":
                raise ProjectConfigError(
                    f"{config_path}: arrays.storage must be \"flat\" (\"rect\" comes later), got {value!r}")
            arrays.storage = value
            continue
        if key == "csvManyDimensions":
            if not isinstance(value, bool):
                raise ProjectConfigError(
                    f"{config_path}: arrays.csvManyDimensions must be true or false, got {value!r}")
            arrays.csv_many_dimensions = value
            continue
        if key == "order":
            if value not in ("columns", "rows", "depthRows"):
                raise ProjectConfigError(
                    f"{config_path}: arrays.order must be \"columns\" (the outer dimension first: depth, "
                    f"columns, rows), \"rows\" (rows first, as C and Java) or \"depthRows\" (depth, rows, "
                    f"columns), got {value!r}")
            arrays.order = value
            continue
        setattr(arrays, known[key], parse_bytes(value, f"{config_path}: arrays.{key}"))
    if arrays.stack_warn > arrays.stack_limit:
        raise ProjectConfigError(
            f"{config_path}: arrays.stackWarn ({arrays.stack_warn:,} bytes) is above arrays.stackLimit "
            f"({arrays.stack_limit:,} bytes) - the warning comes before the error")
    return arrays


def _load_generics_section(data: dict, config_path: str) -> GenericsConfig:
    """Parse and validate the [generics] section (Task 33, D.168)."""
    generics = GenericsConfig()
    section = _require_table(data, "generics", config_path)
    names = {"enabled": "enabled", "sharedStatics": "shared_statics"}     # sharedStatics: 33.3c (D.173)
    for key, value in section.items():
        if key not in names:
            raise ProjectConfigError(f"{config_path}: unknown setting generics.{key} (known: {sorted(names)})")
        if not isinstance(value, bool):
            raise ProjectConfigError(f"{config_path}: generics.{key} must be true or false, got {value!r}")
        setattr(generics, names[key], value)
    return generics


def _load_ranges_section(data: dict, config_path: str) -> RangesConfig:
    """Parse and validate the [ranges] section (Task 33.2g, D.170)."""
    ranges = RangesConfig()
    section = _require_table(data, "ranges", config_path)
    flags = {"strictStep": "strict_step", "decimals": "decimals", "stepRequired": "step_required"}
    known = sorted(list(flags) + ["defaultStep", "rangeMaxStep"])
    for key, value in section.items():
        if key in flags:
            if not isinstance(value, bool):
                raise ProjectConfigError(f"{config_path}: ranges.{key} must be true or false, got {value!r}")
            setattr(ranges, flags[key], value)
        elif key == "defaultStep":
            # a number as written (0.1, 0.25) - its digits kept, so the range stays exact (47.6)
            text = str(value).strip()
            if isinstance(value, bool) or not _plain_number(text) or float(text) <= 0:
                raise ProjectConfigError(f"{config_path}: ranges.defaultStep must be a number above 0, got {value!r}")
            ranges.default_step = text
        elif key == "rangeMaxStep":
            if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 18:
                raise ProjectConfigError(f"{config_path}: ranges.rangeMaxStep must be a whole number 0-18 "
                                         f"(the finest step's places), got {value!r}")
            ranges.range_max_step = value
        else:
            raise ProjectConfigError(f"{config_path}: unknown setting ranges.{key} (known: {known})")
    return ranges


def _load_enums_section(data: dict, config_path: str) -> EnumsConfig:
    """Parse and validate the [enums] section (Task 47.3, D.194)."""
    enums = EnumsConfig()
    section = _require_table(data, "enums", config_path)
    for key, value in section.items():
        if key != "upperCaseNames":
            raise ProjectConfigError(f"{config_path}: unknown setting enums.{key} (known: ['upperCaseNames'])")
        text = str(value).lower() if isinstance(value, (bool, str)) else None
        if text not in ("false", "true", "strict"):
            raise ProjectConfigError(f"{config_path}: enums.upperCaseNames must be false, true or \"strict\", "
                                     f"got {value!r}")
        enums.upper_case_names = text
    return enums


def _load_units_section(data: dict, config_path: str) -> UnitsConfig:
    """Parse and validate the [units] section (72.11, D.355)."""
    units = UnitsConfig()
    section = _require_table(data, "units", config_path)
    for key, value in section.items():
        if key != "convert":
            raise ProjectConfigError(f"{config_path}: unknown setting units.{key} (known: ['convert'])")
        if value not in ("error", "auto"):
            raise ProjectConfigError(f"{config_path}: units.convert must be \"error\" or \"auto\", got {value!r}")
        units.convert = value
    return units


def _plain_number(text: str) -> bool:
    """A number written plainly - digits with at most one '.' (0.1, 2, 0.25)."""
    whole, _, places = text.partition('.')
    return bool(whole) and whole.isdigit() and (places == '' or places.isdigit())


OWNERSHIP_VALUES = {"strict": "move", "relaxed": "share"}   # Task 48.11 (D.124)


def _load_memory_section(data: dict, config_path: str, warnings: list = None) -> MemoryConfig:
    """Parse and validate the [memory] section (Task 48.1; `ownership` since 48.11 - D.124).

    `ownership = "strict"` (default) | "relaxed" covers every ownership rule; the older
    `assignment = "move" | "share"` is still read, with a warning that the name changed."""
    memory = MemoryConfig()
    section = _require_table(data, "memory", config_path)
    if "ownership" in section and "assignment" in section:
        raise ProjectConfigError(
            f"{config_path}: memory.assignment and memory.ownership are the same setting - "
            f"keep ownership only")
    for key, value in section.items():
        if key == "moveFieldOut":
            if not isinstance(value, bool):
                raise ProjectConfigError(
                    f"{config_path}: memory.moveFieldOut must be a boolean, got {value!r}")
            memory.move_field_out = value
            continue
        if key == "copy":
            if value not in ("deep", "shallow"):
                raise ProjectConfigError(
                    f"{config_path}: memory.copy must be \"deep\" or \"shallow\", got {value!r}")
            memory.copy = value
            continue
        if key == "boxLargerThan":
            memory.box_larger_than = parse_bytes(value, f"{config_path}: memory.boxLargerThan")
            if memory.box_larger_than < 16:
                raise ProjectConfigError(
                    f"{config_path}: memory.boxLargerThan must be at least 16 bytes, got {value!r}")
            continue
        if key == "ownership":
            if value not in OWNERSHIP_VALUES:
                raise ProjectConfigError(
                    f"{config_path}: memory.ownership must be \"strict\" or \"relaxed\", got {value!r}")
            memory.assignment = OWNERSHIP_VALUES[value]
            continue
        if key != "assignment":
            raise ProjectConfigError(
                f"{config_path}: unknown setting memory.{key} (known: ['ownership', 'moveFieldOut', 'copy', 'boxLargerThan'])")
        if value not in ("move", "share"):
            raise ProjectConfigError(
                f"{config_path}: memory.assignment must be \"move\" or \"share\", got {value!r}")
        memory.assignment = value
        new = "strict" if value == "move" else "relaxed"
        if warnings is not None:
            warnings.append(f"{config_path}: memory.assignment = \"{value}\" is now written "
                            f"memory.ownership = \"{new}\" (Task 48.11, D.124)")
    return memory


def _load_docs_section(data: dict, config_path: str) -> DocsConfig:
    """Parse and validate the [docs] section (Task 69.2, D.281)."""
    docs = DocsConfig()
    section = _require_table(data, "docs", config_path)
    for key, value in section.items():
        if key != "checkParams":
            raise ProjectConfigError(
                f"{config_path}: unknown setting docs.{key} (known: ['checkParams'])")
        if not isinstance(value, bool):
            raise ProjectConfigError(
                f"{config_path}: docs.checkParams must be true or false, got {value!r}")
        docs.check_params = value
    return docs


def _load_interfaces_section(data: dict, config_path: str) -> InterfacesConfig:
    """Parse and validate the [interfaces] section (Task 32.5a)."""
    interfaces = InterfacesConfig()
    section = _require_table(data, "interfaces", config_path)
    for key, value in section.items():
        if key != "defaultMethods":
            raise ProjectConfigError(
                f"{config_path}: unknown setting interfaces.{key} (known: ['defaultMethods'])")
        if not isinstance(value, bool):
            raise ProjectConfigError(
                f"{config_path}: interfaces.defaultMethods must be true or false, got {value!r}")
        interfaces.default_methods = value
    return interfaces


def _load_visibility_section(data: dict, config_path: str) -> VisibilityConfig:
    """Parse and validate the [visibility] section (Task 32.2h)."""
    visibility = VisibilityConfig()
    section = _require_table(data, "visibility", config_path)
    for key, value in section.items():
        if key != "required":
            raise ProjectConfigError(
                f"{config_path}: unknown setting visibility.{key} (known: ['required'])")
        if not isinstance(value, bool):
            raise ProjectConfigError(
                f"{config_path}: visibility.required must be true or false, got {value!r}")
        visibility.required = value
    return visibility


def _load_build_section(data: dict, config_path: str) -> BuildConfig:
    """Parse and validate the [build] section."""
    build = BuildConfig()
    section = _require_table(data, "build", config_path)
    for key, value in section.items():
        if key == "mode":                       # debug / release (Task 62.3, D.238)
            if value not in ("debug", "release"):
                raise ProjectConfigError(
                    f"{config_path}: build.mode must be \"debug\" or \"release\", got {value!r}")
            build.mode = value
            continue
        if key == "stackSize":                  # the main thread's stack (Task 35.16a, D.405)
            build.stack_size = parse_bytes(value, f"{config_path}: build.stackSize")
            if build.stack_size < 64 * 1024:
                raise ProjectConfigError(
                    f"{config_path}: build.stackSize must be at least 64KB, got {value!r}")
            continue
        if key != "waitAtExit":
            raise ProjectConfigError(
                f"{config_path}: unknown setting build.{key} (known: ['mode', 'stackSize', 'waitAtExit'])")
        if not isinstance(value, bool):
            raise ProjectConfigError(
                f"{config_path}: build.waitAtExit must be true or false, got {value!r}")
        build.wait_at_exit = value
    return build


def _load_conditions_section(data: dict, config_path: str) -> ConditionsConfig:
    """Parse and validate the [conditions] section (Task 30.9)."""
    conditions = ConditionsConfig()
    section = _require_table(data, "conditions", config_path)
    for key, value in section.items():
        if key == "notAroundGuard":                               # Task 52.7 (D.116)
            if not isinstance(value, bool):
                raise ProjectConfigError(
                    f"{config_path}: conditions.notAroundGuard must be a boolean, got {value!r}")
            conditions.not_around_guard = value
            continue
        if key != "numbers":
            raise ProjectConfigError(
                f"{config_path}: unknown setting conditions.{key} (known: ['notAroundGuard', 'numbers'])")
        if value not in CONDITION_NUMBERS:
            raise ProjectConfigError(
                f"{config_path}: conditions.numbers must be one of {list(CONDITION_NUMBERS)}, "
                f"got {value!r}")
        conditions.numbers = value
    return conditions


def _load_errors_section(data: dict, config_path: str) -> ErrorsConfig:
    """Parse and validate the [errors] section (Task 26.5)."""
    errors = ErrorsConfig()
    section = _require_table(data, "errors", config_path)
    names = {'returns': 'returns', 'exceptions': 'exceptions', 'stackTraces': 'stack_traces',
             'markFailing': 'mark_failing', 'fallback': 'fallback'}
    for key, value in section.items():
        if key == 'maxTraceLines':          # 70.0 (D.268): "max" or a whole number of 1 or more
            if value != "max" and (isinstance(value, bool) or not isinstance(value, int) or value < 1):
                raise ProjectConfigError(
                    f"{config_path}: errors.maxTraceLines must be \"max\" or a whole number of 1 or more, got {value!r}")
            errors.max_trace_lines = 0 if value == "max" else value
            continue
        if key not in names:
            raise ProjectConfigError(
                f"{config_path}: unknown setting errors.{key} (known: {list(names) + ['maxTraceLines']})")
        if not isinstance(value, bool):
            raise ProjectConfigError(
                f"{config_path}: errors.{key} must be true or false, got {value!r}")
        setattr(errors, names[key], value)
    return errors


def _canonical_names(data: dict, config_path: str) -> dict:
    """Setting names are camelCase, but read ignoring case and `_` (Task 32.0, user
    2026-10-28): `tab_width`, `tabWidth` and `TABWIDTH` are the same setting. Each known
    section and setting gets the master template's name; an unknown one keeps its own (and is
    reported by its section's checks). The same setting written twice is an error."""
    sections, settings = read_template()
    section_names = {_folded(name): name for name in sections}
    keys = {}
    for s in settings:
        keys.setdefault(s.section, {})[_folded(s.name)] = s.name
    result = {}
    for section, values in data.items():
        name = section_names.get(_folded(section), section) if isinstance(section, str) else section
        if not isinstance(values, dict):
            result[name] = values
            continue
        known = keys.get(name, {})
        out = result.setdefault(name, {})
        for key, value in values.items():
            if isinstance(key, str) and _folded(key) not in known:
                _refuse_not_built(f"{name}", key, value, config_path)     # decided, not built yet (HP.8)
            canonical = known.get(_folded(key), key) if isinstance(key, str) else key
            if canonical in out:
                raise ProjectConfigError(
                    f"{config_path}: {name}.{canonical} is set twice (names ignore case, _ and spaces)")
            out[canonical] = value
    return result


def _refuse_not_built(section: str, key: str, value, config_path: str) -> None:
    """A setting the master template has as designed / idea (HP.8) - an error naming its task; a table inside a
    section (`[concurrency.defaults]`) looked into the same way."""
    designed = not_built_error(section, key)
    if designed:
        raise ProjectConfigError(f"{config_path}: {designed}")
    if isinstance(value, dict):
        for inner, inner_value in value.items():
            if isinstance(inner, str):
                _refuse_not_built(f"{section}.{key}", inner, inner_value, config_path)


def _folded(name: str) -> str:
    """A setting's name as compared: case, `_` and spaces ignored - strictStep, strict_step and
    "strict Step" are one setting (D.023; spaces - user, 2026-11-22)."""
    return name.replace("_", "").replace(" ", "").lower()


_PROJECT_KEYS = ["fusionSettingFormat", "name", "version", "main", "versionLibraries"]


def _project_texts(data: dict, config_path: str) -> dict:
    """[project] name / version / main (Task 70.3, SET.019) - each text, "" when not set. `name` is the program's
    file name, so letters, digits, `_`, `-` and `.` only; `version` printable ASCII (the program prints it)."""
    section = data.get("project", {}) or {}
    texts = {}
    for key in ("name", "version", "main"):
        value = section.get(key, "")
        if not isinstance(value, str):
            raise ProjectConfigError(f"{config_path}: project.{key} must be text, got {value!r}")
        texts[key] = value.strip()
    if texts["name"] and not all(c.isascii() and (c.isalnum() or c in "_-.") for c in texts["name"]):
        raise ProjectConfigError(
            f"{config_path}: project.name {texts['name']!r} names the program's file - letters, digits, _ - . only")
    from src.modules.loader import VERSION_FORM     # the same form as a library's (72.13h, Q.222 A, D.363)
    version = texts["version"]
    if version and not VERSION_FORM.fullmatch(version):
        parts = version.split('.')
        fix = '.'.join(parts + ['0'] * (3 - len(parts))) if all(p.isdigit() for p in parts) and len(parts) < 3 else ""
        hint = f' - fix: version = "{fix}"' if fix else ""
        raise ProjectConfigError(
            f"{config_path}: project.version {version!r} - at least major.minor.patch, then anything: "
            f"\"1.4.2\", \"1.4.2.0-beta\"{hint}")
    return texts


def _load_project_section(data: dict, config_path: str) -> Optional[str]:
    """Parse and validate the [project] section (Task 31): fusionSettingFormat, the format the
    settings file should have - None when not set (the file keeps its format)."""
    section = _require_table(data, "project", config_path)
    for key in section:
        if key not in _PROJECT_KEYS:
            raise ProjectConfigError(
                f"{config_path}: unknown setting project.{key} (known: {_PROJECT_KEYS})")
    if "fusionSettingFormat" not in section:
        return None
    value = section["fusionSettingFormat"]
    fmt = value.upper() if isinstance(value, str) else value
    if fmt not in FORMAT_FILES:
        raise ProjectConfigError(
            f"{config_path}: project.fusionSettingFormat must be one of {list(FORMAT_FILES)}, "
            f"got {value!r}")
    return fmt


def load_project_config(source_path: str, source: Optional[str] = None) -> ProjectConfig:
    """Load project configuration for compiling `source_path`.

    Returns an all-defaults ProjectConfig if no settings.toml is found next to the source
    file or in the current working directory (see find_config_file). Raises
    ProjectConfigError if a settings.toml is found but is malformed TOML or has an invalid
    value.
    """
    # A `Fusion.Settings { ... }` block first in the file that starts the program - used instead of the settings
    # file (Task 58.2, D.224)
    if source is None:
        try:
            with open(source_path, encoding='utf-8') as f:
                source = f.read()
        except OSError:
            source = ''
    from .settings_block import read_settings_block
    try:
        block = read_settings_block(source, os.path.basename(source_path))
    except ValueError as e:
        raise ProjectConfigError(str(e)) from e
    from_block = block is not None
    config_path = None if from_block else find_config_file(source_path)
    messages = []
    try:
        if from_block:
            data = block
            config_path = f"{source_path} (Fusion.Settings)"
        elif config_path is None:
            return ProjectConfig()     # no settings file: every default - none is written (Task 58.2b, D.227)
        if not from_block:
            data = read_settings(config_path)
    except SettingsFileError as e:
        raise ProjectConfigError(str(e)) from e
    data = _canonical_names(data, config_path)          # tab_width = tabWidth (Task 32.0)
    warnings = []
    wanted_format = _load_project_section(data, config_path)

    indentation = IndentationConfig()
    indent_section = _require_table(data, "indentation", config_path)
    if "tabWidth" in indent_section:
        tab_width = indent_section["tabWidth"]
        if not isinstance(tab_width, int) or isinstance(tab_width, bool) or tab_width < 1:
            raise ProjectConfigError(
                f"{config_path}: indentation.tabWidth must be a positive integer, "
                f"got {tab_width!r}"
            )
        indentation.tab_width = tab_width
    if "allowMixed" in indent_section:
        allow_mixed = indent_section["allowMixed"]
        if not isinstance(allow_mixed, bool):
            raise ProjectConfigError(
                f"{config_path}: indentation.allowMixed must be a boolean, "
                f"got {allow_mixed!r}"
            )
        indentation.allow_mixed = allow_mixed

    source = SourceConfig()
    source_section = _require_table(data, "source", config_path)
    if "allowUnicodeIdentifiers" in source_section:
        allow_unicode = source_section["allowUnicodeIdentifiers"]
        if not isinstance(allow_unicode, bool):
            raise ProjectConfigError(
                f"{config_path}: source.allowUnicodeIdentifiers must be a boolean, "
                f"got {allow_unicode!r}"
            )
        source.allow_unicode_identifiers = allow_unicode
    if "caseSensitive" in source_section:
        case_sensitive = source_section["caseSensitive"]
        if not isinstance(case_sensitive, bool):
            raise ProjectConfigError(
                f"{config_path}: source.caseSensitive must be true or false, got {case_sensitive!r}")
        source.case_sensitive = case_sensitive
    if "shadowing" in source_section:                      # 47.12 (D.200)
        shadowing = source_section["shadowing"]
        if not isinstance(shadowing, bool):
            raise ProjectConfigError(f"{config_path}: source.shadowing must be true or false, got {shadowing!r}")
        source.shadowing = shadowing
    if "strictTypes" in source_section:                    # 70.7 (D.249)
        strict_types = source_section["strictTypes"]
        if not isinstance(strict_types, bool):
            raise ProjectConfigError(f"{config_path}: source.strictTypes must be true or false, got {strict_types!r}")
        source.strict_types = strict_types
    for key, field in (("maxChainOnLine", "max_chain_on_line"), ("minNameLength", "min_name_length")):  # 70.8, 70.6
        if key in source_section:
            value = source_section[key]
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                raise ProjectConfigError(
                    f"{config_path}: source.{key} must be a whole number - 0 for off, got {value!r}")
            setattr(source, field, value)
    if "nestingBytes" in source_section:                   # HP.10 (D.413)
        value = source_section["nestingBytes"]
        if isinstance(value, bool) or value not in (1, 2, 4, 8):
            raise ProjectConfigError(
                f"{config_path}: source.nestingBytes must be 1 (255 levels), 2 (65,535), 4 or 8, got {value!r}")
        source.nesting_bytes = value
    if "maxNesting" in source_section:                     # HP.10 (D.413): a number, or "max"
        value = source_section["maxNesting"]
        if value != "max":
            if isinstance(value, bool) or not isinstance(value, int) or value < 1:
                raise ProjectConfigError(
                    f"{config_path}: source.maxNesting must be a whole number of 1 or more, or \"max\", got {value!r}")
            most = (1 << (8 * source.nesting_bytes)) - 1
            if value > most:
                raise ProjectConfigError(
                    f"{config_path}: source.maxNesting = {value} is more than source.nestingBytes = "
                    f"{source.nesting_bytes} holds ({most:,}) - set nestingBytes larger")
            source.max_nesting = value

    structs = _load_structs_section(data, config_path)
    strings = _load_strings_section(data, config_path)
    if strings.max_length is not None and structs.string_warn_length > strings.max_length:
        raise ProjectConfigError(
            f"{config_path}: structs.stringWarnLength ({structs.string_warn_length}) can't be "
            f"larger than strings.maxLength ({strings.max_length})")

    safety_mode = DEFAULT_SAFETY_MODE
    safety_section = _require_table(data, "safety", config_path)
    if "mode" in safety_section:
        mode = safety_section["mode"]
        if isinstance(mode, str):
            mode = mode.lower()
        if mode == "normal":
            mode = "safe"                     # the old name (before Task 32.0)
        if mode == "unsafe":
            # Before Task 32.0 "unsafe" made whole-number arithmetic wrap - now overflowWrap
            warnings.append(f"{config_path}: safety.mode = \"unsafe\" no longer makes "
                            f"arithmetic wrap - set [numbers] overflowWrap = true for that")
        if mode not in VALID_SAFETY_MODES:
            raise ProjectConfigError(
                f"{config_path}: safety.mode must be one of {list(VALID_SAFETY_MODES)}, "
                f"got {mode!r}"
            )
        safety_mode = mode
    # max_call_depth (Task 27.2c, user decision 2026-10-17): "max" (the default) - endless
    # recursion is caught by stack use alone; a number also counts calls, for
    # memory-constrained devices (tuned by profiling)
    max_call_depth = None
    if "maxCallDepth" in safety_section:
        depth = safety_section["maxCallDepth"]
        if depth != "max" and (isinstance(depth, bool) or not isinstance(depth, int) or depth < 1):
            raise ProjectConfigError(
                f"{config_path}: safety.maxCallDepth must be \"max\" or a whole number of 1 or "
                f"more, got {depth!r}")
        max_call_depth = None if depth == "max" else depth
    # [safety] maxIterations (Task 56.5, D.218): a while loop past it stops with a LoopLimitError; 0 - no limit
    max_iterations = 0
    if "maxIterations" in safety_section:
        limit = safety_section["maxIterations"]
        if isinstance(limit, bool) or not isinstance(limit, int) or limit < 0:
            raise ProjectConfigError(
                f"{config_path}: safety.maxIterations must be a whole number - 0 for no limit, got {limit!r}")
        max_iterations = limit
    # [safety] loopLimit (Task 61.2, D.230): a `loop` without a sure end stops past it; 0 - no limit
    loop_limit = DEFAULT_LOOP_LIMIT
    if "loopLimit" in safety_section:
        limit = safety_section["loopLimit"]
        if isinstance(limit, bool) or not isinstance(limit, int) or limit < 0:
            raise ProjectConfigError(
                f"{config_path}: safety.loopLimit must be a whole number - 0 for no limit, got {limit!r}")
        loop_limit = limit
    known = ["mode", "maxCallDepth", "maxIterations", "loopLimit"]
    for key in safety_section:
        if key not in known:
            raise ProjectConfigError(f"{config_path}: unknown setting safety.{key} (known: {known})")

    backend = DEFAULT_BACKEND
    backend_section = _require_table(data, "backend", config_path)
    if "target" in backend_section:
        target = backend_section["target"]
        if target not in VALID_BACKENDS:
            raise ProjectConfigError(
                f"{config_path}: backend.target must be one of {list(VALID_BACKENDS)} "
                f"('llvm' is reserved for Task 11, not implemented yet), got {target!r}"
            )
        backend = target

    library_versions: Dict[str, str] = {}               # [libraries] X = { folder, version } (72.13)
    config = ProjectConfig(
        indentation=indentation,
        source=source,
        structs=structs,
        strings=strings,
        stdlib=_load_stdlib_section(data, config_path),
        errors=_load_errors_section(data, config_path),
        modules=_load_modules_section(data, config_path),
        libraries=_load_libraries_section(data, config_path, library_versions),
        library_versions=library_versions,
        visibility=_load_visibility_section(data, config_path),
        interfaces=_load_interfaces_section(data, config_path),
        docs=_load_docs_section(data, config_path),
        memory=_load_memory_section(data, config_path, warnings),
        collections=_load_collections_section(data, config_path),
        arrays=_load_arrays_section(data, config_path),
        generics=_load_generics_section(data, config_path),
        ranges=_load_ranges_section(data, config_path),
        enums=_load_enums_section(data, config_path),
        units=_load_units_section(data, config_path),
        conditions=_load_conditions_section(data, config_path),
        build=_load_build_section(data, config_path),
        numbers=_load_numbers_section(data, config_path),
        safety_mode=safety_mode,
        max_call_depth=max_call_depth,
        max_iterations=max_iterations,
        loop_limit=loop_limit,
        backend=backend,
        source_path=config_path,
        settings_format=wanted_format or ("TOML" if from_block else format_of(config_path)),
        messages=messages,
        warnings=warnings,
    )
    if config.strings.assignment == "move" and config.memory.assignment != "move":
        raise ProjectConfigError(                       # 70.2 - the move checks run only under strict ownership
            f"{config_path}: strings.assignment = \"move\" needs memory.ownership = \"strict\" - relaxed has no "
            f"move checks")
    texts = _project_texts(data, config_path)          # [project] name / version / main (70.3)
    config.project_name, config.project_version, config.project_main = texts["name"], texts["version"], texts["main"]
    listed = (data.get("project", {}) or {}).get("versionLibraries", False)   # --version lists libraries (72.13)
    if not isinstance(listed, bool):
        raise ProjectConfigError(f"{config_path}: project.versionLibraries must be true or false, got {listed!r}")
    config.version_libraries = listed
    config.settings_data = data                        # Fusion.Settings.name in the code (61.4, D.232)
    if wanted_format is not None and not from_block and wanted_format != format_of(config_path):
        # fusionSettingFormat names another format: write the settings in it, keep the old
        # file as a backup - only one settings file is active (Task 31)
        try:
            new_path = convert(config_path, data, wanted_format)
        except (SettingsFileError, OSError) as e:
            raise ProjectConfigError(f"Could not change {config_path} to {wanted_format}: {e}") from e
        messages.append(f"now in {os.path.basename(new_path)} (fusionSettingFormat = "
                        f"{wanted_format}); the old file is kept as "
                        f"{os.path.basename(config_path)}.bak")
        config.source_path = new_path
    return config
