"""Tests for Task 72.2 - builder blocks (D.329, SYN.053; files/taskSummary2.md truth table).

Inside a set-up block (form B) or a `with obj { }` block, the object's own fields and methods are used without its
name: `title("Report")` is `p.title("Report")`, `width = 80` is `p.width = 80`. A name that is the object's and also a
variable, parameter or function outside the block is a compile error naming both - never a silent pick. A function
with no parameters given to a variable with a builder block is called (`rules { }`); `section("A") { ... }` builds the
object that call makes. With and without null checks (Rule 4b). Every program runs with the leak check.
"""

import pytest

from tests.test_object_lifetime import traced as traced_all
from tests.test_structs import errors_of, main

def traced(source, tmp_path):
    """The program's output, without the leak check's `[freed ...]` lines (each object is still checked freed)."""
    return [line for line in traced_all(source, tmp_path) if not line.startswith('[freed')]


PAGE = ('class Section\n'
        '    public string text = ""\n'
        '    public void function para(string t)\n'
        '        text = text + "  " + t + "\\n"\n\n'
        'class Page\n'
        '    public string text = ""\n'
        '    public int width = 40\n'
        '    public List<Section> parts = []\n'
        '    public void function title(string t)\n'
        '        text = text + "# " + t + "\\n"\n'
        '    public void function para(string t)\n'
        '        text = text + t + "\\n"\n'
        '    public Section function section(string name)\n'
        '        Section s = Section()\n'
        '        s.text = name + ":\\n"\n'
        '        parts.add(s)\n'
        '        return parts[parts.length() - 1]\n'
        '    public string function render()\n'
        '        string all = text\n'
        '        for s in parts\n'
        '            all = all + s.text\n'
        '        return all\n\n'
        'class Report inherits Page\n'
        '    public string author = ""\n\n'
        'Page function page()\n'
        '    return Page()\n\n')


def test_rows_1_2_3_7_8_methods_fields_outside_names_and_own_variables(tmp_path):
    assert traced(PAGE + main('Page p = Page() {\n'
                              '    title("Report")\n'                  # 1 a method
                              '    width = 80\n'                       # 2 a field
                              '    int year = 2026\n'                  # 7 the block's own variable
                              '    para("Totals for {year}")\n'
                              '    print("building")\n'                # 3 a function outside
                              '    p.para("written in full")\n'        # 8 as written
                              '}\n'
                              'print(p.render())\n'
                              'print("{p.width}")'), tmp_path) == \
        ['building', '# Report', 'Totals for 2026', 'written in full', '', '80']


def test_row_9_with_on_a_local_a_parameter_and_this(tmp_path):
    assert traced(PAGE.replace('class Report inherits Page\n',
                               'class Report inherits Page\n'
                               '    public void function sign()\n'
                               '        with this\n'
                               '            para("-- signed")\n') +
                  'void function addFooter(Page target)\n'
                  '    with target { para("footer") }\n\n' +
                  main('Page p = Page()\n'
                       'with p {\n'
                       '    title("Later")\n'
                       '    width = 60\n'
                       '}\n'
                       'addFooter(p)\n'
                       'Report r = Report() { author = "Ann" }\n'   # an inherited class: its own and its parent's
                       'with r { title("R") }\n'
                       'r.sign()\n'
                       'print(p.render())\n'
                       'print("{p.width} {r.author}")\n'
                       'print(r.render())'), tmp_path) == \
        ['# Later', 'footer', '', '60 Ann', '# R', '-- signed', '']


def test_row_12_let_takes_its_class_from_the_constructor(tmp_path):
    assert traced(PAGE + main('let q = Page() { title("Q") }\n'
                              'print(q.render())'), tmp_path) == ['# Q', '']


def test_a_function_without_brackets_is_called_and_blocks_nest(tmp_path):
    assert traced(PAGE + main('Page p = page {\n'
                              '    title("Report")\n'
                              '    section("Sales") {\n'
                              '        para("Up 10%")\n'                # Section's para, not Page's
                              '    }\n'
                              '    section("Costs") { para("Down 2%") }\n'
                              '}\n'
                              'print(p.render())'), tmp_path) == \
        ['# Report', 'Sales:', '  Up 10%', 'Costs:', '  Down 2%', '']


def test_rows_10_11_null_without_and_with_a_check(tmp_path):
    assert traced(PAGE + main('Page none = null\n'
                              'try\n'
                              '    with none { title("x") }\n'           # 10 a NullError, caught
                              '    print("set")\n'
                              'catch err\n'
                              '    print("caught: {err.message}")\n'
                              'Page later = null\n'
                              'if later is not null\n'                   # 11 checked first - skipped
                              '    with later { title("x") }\n'
                              'print("ran on")'), tmp_path) == \
        ["caught: used '.' on a null Page", 'ran on']


@pytest.mark.parametrize('source, message', [
    (PAGE + 'void function title(string t)\n    print(t)\n\n' +
     main('Page p = Page() { title("x") }'),                                 # 4 a method and a function
     "'title' is Page's and also a name here - write p.title for Page's, or rename the other (D.329)"),
    (PAGE + main('int width = 3\n'
                 'Page p = Page() { width = 80 }'),                          # 5 a field and a local
     "'width' is Page's and also a name here - write p.width for Page's, or rename the other (D.329)"),
    (PAGE + main('int total = 0\n'
                 'Page p = Page() { total = 1 }'),                           # 6 another variable
     "The set-up block of 'p' can only change 'p' - change 'total' after the block"),
    (PAGE + main('Page p = Page()\n'
                 'int total = 0\n'
                 'with p { total = 1 }'),
     "The set-up block of 'p' can only change 'p' - change 'total' after the block"),
    (PAGE + main('with nothing { title("x") }'),
     "'with nothing' needs to know its class"),
    ('struct Point\n    int x\n    int y\n\n'
     'class Shape\n    public Point function corner()\n        return Point(0, 0)\n\n' +
     main('Shape s = Shape() {\n    corner() { x = 1 }\n}'),
     "A builder block can't build 'Point' - a struct is a value"),
    (PAGE + main('Page p = Page() {\n    render() { title("x") }\n}'),
     "A builder block goes after a call that makes an object of a class"),
])
def test_errors(source, message):
    assert message in errors_of(source)


def test_a_struct_is_built_in_its_own_set_up_block(tmp_path):
    assert traced('struct Point\n    int x\n    int y\n\n' +
                  main('Point a = Point(1, 2) { x = 5 }\n'
                       'print("{a.x} {a.y}")'), tmp_path) == ['5 2']
