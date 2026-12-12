"""Extending an enum (Task 71.3, D.296, D.309):

    enum MyEncoding extends Encoding { LATIN1, EBCDIC }     // Encoding's values, then its own
    sealed enum Light { RED, AMBER, GREEN }                 // can't be extended

`expand_enum_parents` runs before the enums are normalised: a child gets its parent's values first, then its own -
numbered after every value of the family (the root and all its children), so two children of one parent never share
a number and a parent's variable holding a child's value still knows its name. Each enum keeps `own_variants` (for
`ownValues()`), `parent_decl` / `children`, and `name_variants` - the whole family, for the C name table.
`enum_extends(child, parent)` - the type rule: a child's value goes where its parent's (or an ancestor's) is expected.
"""

from typing import List

from src.parser.ast_nodes import EnumDecl, EnumVariant
from .errors import SemanticError


def enum_extends(child, parent) -> bool:
    """True when enum `child` is `parent` or extends it (directly or through its parent's parent)."""
    while child is not None:
        if child is parent:
            return True
        child = getattr(child, 'parent_decl', None)
    return False


def enum_children(decl) -> list:
    return getattr(decl, 'children', None) or []


def _has_data(decl) -> bool:
    return bool(decl.fields or decl.methods or decl.constructor or decl.to_string
                or any(v.fields or v.arguments is not None for v in decl.variants))


def expand_enum_parents(program) -> List[SemanticError]:
    errors: List[SemanticError] = []
    enums = {d.name: d for d in program.declarations if isinstance(d, EnumDecl)}
    others = {getattr(d, 'name', None) for d in program.declarations if not isinstance(d, EnumDecl)}
    done = set()

    def fail(decl, message):
        errors.append(SemanticError(message, decl.location))
        decl.parent = None

    def root_of(decl):
        while getattr(decl, 'parent_decl', None) is not None:
            decl = decl.parent_decl
        return decl

    def expand(decl, chain):
        if decl.name in done:
            return
        name = getattr(decl, 'parent', None)
        if name is None:
            done.add(decl.name)
            return
        if decl.name in chain or name == decl.name:
            fail(decl, f"Enum '{decl.name}' extends itself (through {name}) - an enum family has no circle")
            done.add(decl.name)
            return
        parent = enums.get(name)
        if parent is None:
            fail(decl, f"'{name}' is not an enum - an enum extends an enum (D.296)" if name in others
                 else f"Enum '{decl.name}' extends '{name}', which doesn't exist")
            done.add(decl.name)
            return
        expand(parent, chain | {decl.name})
        done.add(decl.name)
        if getattr(parent, 'is_sealed', False):
            return fail(decl, f"Enum '{name}' is sealed - it can't be extended (D.296)")
        if _has_data(parent) or _has_data(decl):
            return fail(decl, f"Enum '{decl.name}' extends '{name}' - an enum whose values carry data, fields or "
                              f"functions can't be extended yet; plain values only (71.3)")
        own = list(decl.variants)
        inherited_names = {v.name for v in parent.variants}
        for variant in own:
            if variant.explicit_value:
                return fail(decl, f"'{decl.name}.{variant.name} = {variant.value}' - a child enum's values are "
                                  f"numbered after its parent's; write the name only")
            if variant.name in inherited_names:
                return fail(decl, f"'{variant.name}' is a value of '{name}' already - '{decl.name}' has it")
        if decl.is_default:
            return fail(decl, f"Enum '{decl.name}' extends '{name}' - its default comes from the parent; "
                              f"write 'enum {decl.name} extends {name}' (D.309)")
        root = root_of(parent)
        if getattr(root, 'name_variants', None) is None:
            root.name_variants = list(root.variants)
        number = max(v.value for v in root.name_variants) + 1
        for variant in own:
            variant.value, number = number, number + 1
        root.name_variants.extend(own)
        decl.name_variants = root.name_variants                  # one table for the family
        decl.own_variants = own
        decl.variants = [EnumVariant(location=v.location, name=v.name, value=v.value) for v in parent.variants] + own
        decl.parent_decl = parent
        parent.children = enum_children(parent) + [decl]
        if parent.is_default:                                     # a default enum's child is one too (D.309)
            decl.is_default, decl.default_variant = True, parent.default_variant

    for decl in list(enums.values()):
        expand(decl, set())
    return errors
