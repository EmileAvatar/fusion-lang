"""listFiles(folder) (35.15, D.404): the files of a folder - its folders left out - sorted by their bytes, the same
on every system; a missing folder or a file in its place a FileError, caught or not (Rule 4b: with and without the
check). The leak check runs on each (end-to-end tests compile with FUSION_LEAK_CHECK)."""
from tests.test_end_to_end import compile_and_run
from tests.test_structs import errors_of, main


def folder_with_files(tmp_path):
    data = tmp_path / 'data'
    (data / 'sub').mkdir(parents=True)
    for name in ('c.txt', 'a.txt', 'B.txt', 'b \u00e9.txt', 'sub/inner.txt'):
        (data / name).write_text('x', encoding='utf-8')
    return data.as_posix()


def test_the_files_sorted_folders_left_out(tmp_path):
    folder = folder_with_files(tmp_path)
    code, out, err = compile_and_run(main(f'List<string> names = listFiles("{folder}")\n'
                                          'print("{@1}", names.len())\nfor n in names\n    print(n)'))
    assert code == 0, err
    assert out.splitlines() == ['4', 'B.txt', 'a.txt', 'b \u00e9.txt', 'c.txt']    # by bytes: B before a


def test_an_empty_folder_and_a_trailing_slash(tmp_path):
    (tmp_path / 'empty').mkdir()
    code, out, err = compile_and_run(main(f'print("{{@1}}", listFiles("{(tmp_path / "empty").as_posix()}/").len())'))
    assert (code, out.strip()) == (0, '0'), err


def test_a_missing_folder_caught(tmp_path):
    missing = (tmp_path / 'nope').as_posix()
    code, out, err = compile_and_run(main(f'try\n    List<string> n = listFiles("{missing}")\n    print("{{@1}}", n.len())\n'
                                          'catch FileNotFoundError e\n    print("missing")'))
    assert (code, out.strip()) == (0, 'missing'), err


def test_a_file_in_the_folders_place_caught(tmp_path):
    folder = folder_with_files(tmp_path)
    code, out, err = compile_and_run(main(f'try\n    List<string> n = listFiles("{folder}/a.txt")\n    print("{{@1}}", n.len())\n'
                                          'catch FileError e\n    print(e.message)'))
    assert code == 0, err
    assert 'is a file, not a folder' in out


def test_a_missing_folder_uncaught_ends_the_program(tmp_path):
    code, out, err = compile_and_run(main(f'List<string> n = listFiles("{(tmp_path / "nope").as_posix()}")\nprint("after")'))
    assert code != 0 and 'after' not in out
    assert "listFiles: no folder" in err and 'at main' in err


def test_its_type_checked():
    assert 'Cannot assign List<string> to variable of type int' in errors_of(main('int n = listFiles("x")'))
    assert 'listFiles' in errors_of(main('List<string> n = listFiles(3)'))
