"""Task 67.4: the debug logs (tools/debug_log.py) - the last run kept, each failure kept until resolved, listed by
kind; check.py and main.py write them unless FUSION_NO_LOG is set (the test suite sets it)."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tools import debug_log  # noqa: E402


@pytest.fixture
def logs(tmp_path, monkeypatch):
    monkeypatch.setattr(debug_log, 'LOGS', tmp_path)
    monkeypatch.setattr(debug_log, 'LAST', tmp_path / 'last')
    monkeypatch.setattr(debug_log, 'FAILURES', tmp_path / 'failures')
    monkeypatch.setattr(debug_log, 'IGNORED', tmp_path / 'ignored')
    monkeypatch.setattr(debug_log, 'CONFIG', tmp_path / 'debug_log.toml')
    return tmp_path


def test_the_settings_file_written_when_missing(logs):
    assert debug_log.ignored_patterns() == []
    text = (logs / 'debug_log.toml').read_text(encoding='utf-8')
    assert '[ignore]' in text and 'programs = []' in text


def test_an_ignored_program_keeps_its_newest_log_only(logs):
    (logs / 'debug_log.toml').write_text('[ignore]\nprograms = ["bad2.fusion", "*/scratchpad/*"]\n', encoding='utf-8')
    first = debug_log.save_failure('compile', 'one', 'first try', program='C:/work/bad2.fusion')
    second = debug_log.save_failure('compile', 'two', 'second try', program='C:/work/bad2.fusion')
    assert first == second == logs / 'ignored' / 'bad2.fusion.log'
    text = second.read_text(encoding='utf-8')
    assert 'second try' in text and 'first try' not in text and 'status:  ignored' in text
    debug_log.save_failure('compile', 'three', 'x', program='C:\\temp\\scratchpad\\trace1.fusion')   # a path pattern
    assert (logs / 'ignored' / 'trace1.fusion.log').exists()
    assert debug_log.failure_files() == []                    # none kept as failures
    assert 'bad2.fusion, trace1.fusion' in debug_log.failures_report()


def test_a_program_not_listed_is_a_failure(logs):
    (logs / 'debug_log.toml').write_text('[ignore]\nprograms = ["bad2.fusion"]\n', encoding='utf-8')
    path = debug_log.save_failure('compile', 'real', 'x', program='C:/work/shop.fusion')
    assert path.parent == logs / 'failures'


def test_a_broken_settings_file_never_stops_logging(logs):
    (logs / 'debug_log.toml').write_text('[ignore\nprograms = ', encoding='utf-8')
    assert debug_log.ignored_patterns() == []
    assert debug_log.save_failure('compile', 'x', 'y', program='a.fusion').parent == logs / 'failures'


def test_last_log_overwritten(logs):
    debug_log.write_last('check', 'first run')
    debug_log.write_last('check', 'second run')
    assert (logs / 'last' / 'check.log').read_text(encoding='utf-8') == 'second run'
    assert len(list((logs / 'last').iterdir())) == 1


def test_failure_kept_with_note(logs):
    path = debug_log.save_failure('examples', 'examples failed: 22/23', 'gcc: error: something', 12.5)
    text = path.read_text(encoding='utf-8')
    header = debug_log.read_header(path)
    assert header['stage'] == 'examples'
    assert header['kind'] == 'gcc'
    assert header['status'] == 'open'
    assert header['seconds'] == '12.5'
    assert header['note'] == 'examples failed: 22/23'
    assert 'gcc: error: something' in text


def test_each_failure_kept(logs):
    debug_log.save_failure('tests', 'one', 'FAILED a')
    debug_log.save_failure('tests', 'two', 'FAILED b')        # the same stage, the same second - both kept
    debug_log.save_failure('compile', 'three', 'Error: x')
    assert len(debug_log.failure_files()) == 3
    report = debug_log.failures_report()
    assert 'By kind (open / resolved)' in report
    assert 'test       2 / 0' in report


def test_kinds():
    assert debug_log.kind_of('tests', 'FAILED tests/test_x.py') == 'test'
    assert debug_log.kind_of('examples', 'Output Mismatch') == 'output'
    assert debug_log.kind_of('leaks', 'exit 3') == 'leak'
    assert debug_log.kind_of('compile', 'Error: a.fusion:2:9: Cannot assign') == 'compile'
    assert debug_log.kind_of('site', 'failed, but no log written') == 'no-log'


def test_resolve(logs):
    path = debug_log.save_failure('compile', 'a type error', 'Error: ...')
    message = debug_log.resolve(path.name, 'fixed in the type checker')
    assert message.startswith('[OK]')
    status = debug_log.read_header(path)['status']
    assert status.startswith('resolved') and 'fixed in the type checker' in status
    assert '0 / 1' in debug_log.failures_report()


def test_resolve_unknown(logs):
    assert debug_log.resolve('nothing-like-this', 'x').startswith('[FAIL]')


def test_no_failures(logs):
    assert 'No failures logged' in debug_log.failures_report()


def test_disabled_by_environment(monkeypatch):
    monkeypatch.setenv('FUSION_NO_LOG', '1')
    assert not debug_log.enabled()
    monkeypatch.delenv('FUSION_NO_LOG')
    assert debug_log.enabled()


def test_main_writes_no_log_under_tests(tmp_path):
    """The suite sets FUSION_NO_LOG (conftest) - a compile that fails on purpose leaves no failure log."""
    source = tmp_path / 'bad.fusion'
    source.write_text('void function main() {\n    int x = "a"\n}\n', encoding='utf-8')
    result = subprocess.run([sys.executable, str(ROOT / 'main.py'), str(source)], capture_output=True, text=True,
                            env=dict(os.environ, FUSION_NO_LOG='1'))
    assert result.returncode == 1
    # Only this compile's own log counts - another test may write one at the same time (test_main_writes_logs)
    def text(path):
        try:
            return path.read_text(encoding='utf-8', errors='replace')
        except OSError:
            return ''                       # moved away meanwhile by test_main_writes_logs in another worker
    assert not any(str(tmp_path) in text(p) for p in debug_log.failure_files())


def test_main_writes_logs(tmp_path):
    """Without FUSION_NO_LOG: logs/last/compile.log with timings, and the failure kept (LOGS moved by an env var
    would need a setting - here the real folder is used and the new failure log removed again)."""
    source = tmp_path / 'bad.fusion'
    source.write_text('void function main() {\n    int x = "a"\n}\n', encoding='utf-8')
    before = set(debug_log.failure_files())
    env = {k: v for k, v in os.environ.items() if k != 'FUSION_NO_LOG'}
    result = subprocess.run([sys.executable, str(ROOT / 'main.py'), str(source)], capture_output=True, text=True,
                            env=env)
    assert result.returncode == 1
    new = set(debug_log.failure_files()) - before
    try:
        assert len(new) == 1
        path = new.pop()
        header = debug_log.read_header(path)
        assert header['stage'] == 'compile'
        assert 'bad.fusion:2:9' in header['note'] and 'Cannot assign' in header['note']
        assert str(tmp_path) not in header['note']             # the folder left out - the file name is enough
        text = path.read_text(encoding='utf-8')
        assert 's [stderr] [1/3] Lexical analysis' in text     # each line with its time
    finally:
        for path in set(debug_log.failure_files()) - before:
            path.rename(tmp_path / path.name)                  # moved out of logs/, not deleted
