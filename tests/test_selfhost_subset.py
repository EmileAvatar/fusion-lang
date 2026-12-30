"""Task 35.12a - the self-hosted compiler keeps to list A (tools/selfhost_subset.py, D.401)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))
import selfhost_subset  # noqa: E402


def test_the_self_hosted_compiler_uses_nothing_off_list_a():
    assert selfhost_subset.off_the_list() == []


def test_a_feature_off_the_list_is_caught(monkeypatch):
    monkeypatch.setattr(selfhost_subset, 'LIST_A', selfhost_subset.LIST_A - {'node MatchStmt', 'builtin run'})
    assert selfhost_subset.off_the_list() == ['builtin run', 'node MatchStmt']
    assert selfhost_subset.main(['--check']) == 1


def test_no_name_in_the_self_hosted_compiler_is_a_c_keyword():
    assert selfhost_subset.c_keyword_names() == []


def test_a_c_keyword_as_a_name_is_caught(tmp_path):
    # 35.1c2: `bool register` broke the bootstrap - the name goes into the C as it is
    path = tmp_path / 'kw.fusion'
    path.write_text('void function main()\n    bool register = true\n    int NULL_count = 0\n    print("{@1}", register)\n',
                    encoding='utf-8')
    assert [(w, line) for _, line, w in selfhost_subset.c_keyword_names([path])] == [('register', '2'), ('register', '4')]


def test_a_call_to_a_module_struct_is_one_feature():
    used = selfhost_subset.used_features()
    assert selfhost_subset.MODULE_STRUCT in used
    assert not [f for f in used if f.startswith('builtin ') and '.' in f]
