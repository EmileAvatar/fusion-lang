"""Task 71.7a - the "Core types" section of files/Builtins.md (tools/core_types.py).

The structs are read from the C the compiler writes; their sizes are worked out from the fields. This checks the
sizes against GCC's own sizeof, so the section can't show a wrong size.
"""
import re
import subprocess
import tempfile
from pathlib import Path

from tools import core_types


def test_every_core_struct_is_found_and_described():
    lines, problems = core_types.render()
    assert problems == []
    text = '\n'.join(lines)
    for fusion, c_name, *_ in core_types.STRUCTS + core_types.COLLECTIONS:
        assert f'`{c_name}`' in text, fusion


def test_the_sizes_are_what_gcc_says():
    c = core_types.sample_c()
    structs = core_types.typedefs(c)
    names = [n for _, n, *_ in core_types.STRUCTS + core_types.COLLECTIONS]
    c = re.sub(r'\bint main\(int argc', 'int fusion_sample_main(int argc', c)     # the program's own main
    c += '\nint main(void) {\n' + ''.join(f'    printf("%d\\n", (int)sizeof({n}));\n' for n in names) + '    return 0;\n}\n'
    with tempfile.TemporaryDirectory() as folder:
        source, exe = Path(folder) / 'sizes.c', Path(folder) / 'sizes.exe'
        source.write_text(c, encoding='utf-8')
        subprocess.run(['gcc', str(source), '-o', str(exe), '-lm'], check=True, capture_output=True)
        out = subprocess.run([str(exe)], capture_output=True, text=True).stdout.split()
    assert [int(x) for x in out] == [core_types.struct_size(structs[n], structs)[0] for n in names]


def test_the_library_lists_each_module_and_its_statics():
    from tools import library_doc
    text = '\n'.join(library_doc.render())
    assert '## Module Fusion.Currency' in text
    assert '#### static money function split' in text or '#### static List<money> function split' in text
    assert 'Its places (minor units)' in text            # the // comment above a function is its description
