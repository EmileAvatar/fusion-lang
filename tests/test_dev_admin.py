"""The Dev Admin (35.18 - files/spec/171-DevAdmin.md): its sources, the fixed command table, runs started and stopped
and kept, the memory trail, a child's peak memory, and the backend's checks (token, Host, JSON)."""
import http.client
import json
import os
import sys
import time
from pathlib import Path

import pytest

from tools.debugger import config, footprint, runs, server, sources

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable


# ---------------------------------------------------------------- sources

def test_failed_tests_from_pytest_summary_lines():
    lines = ['x', 'FAILED tests/test_a.py::test_one - AssertionError: 1 != 2',
             'ERROR tests/sub/test_b.py::test_two[x-1]', 'FAILED tests/test_a.py::test_one - again']
    assert sources.failed_tests(lines) == [
        {'test': 'tests/test_a.py::test_one', 'why': 'AssertionError: 1 != 2'},
        {'test': 'tests/sub/test_b.py::test_two[x-1]', 'why': ''}]


def test_wsl_list_parsed_with_docker_desktop_marked():
    text = '  NAME              STATE           VERSION\n* docker-desktop    Running         2\n  Ubuntu            Stopped         2\n'
    assert sources.parse_wsl(text) == [
        {'name': 'docker-desktop', 'state': 'Running', 'version': '2', 'docker': True},
        {'name': 'Ubuntu', 'state': 'Stopped', 'version': '2', 'docker': False}]


def test_docker_json_lines_parsed_and_bad_lines_skipped():
    text = '{"Names":"fusion-linux-12","Status":"Up 2 minutes"}\nnot json\n\n{"Names":"other"}\n'
    assert [c['Names'] for c in sources.parse_json_lines(text)] == ['fusion-linux-12', 'other']


def test_a_log_is_asked_for_by_its_name_only():
    with pytest.raises(ValueError):
        sources.log_lines('../../secrets')
    with pytest.raises(ValueError):
        sources.docker_busiest('someone-elses-container')


def test_tail_reads_the_last_lines(tmp_path):
    path = tmp_path / 'a.log'
    path.write_text('\n'.join(str(i) for i in range(1000)), encoding='utf-8')
    assert sources.tail(path, 3) == ['997', '998', '999']
    assert sources.tail(tmp_path / 'missing.log') == []


def test_a_missing_tool_is_not_a_crash(monkeypatch):
    monkeypatch.setattr(sources.shutil, 'which', lambda name: None)
    assert sources.docker()['installed'] is False
    assert sources.wsl()['installed'] is False


# ---------------------------------------------------------------- the fixed command table

def test_only_named_commands_run():
    with pytest.raises(ValueError):
        runs.arguments('rm -rf /')
    with pytest.raises(ValueError):
        runs.arguments('check', {'extra': '--anything'})
    assert runs.arguments('check-quick')[1:] == ['check.py', '--quick']


def test_test_names_checked_against_tests_folder():
    name = 'tests/test_dev_admin.py::test_only_named_commands_run'
    assert runs.arguments('retest', {'tests': [name]})[-1] == name
    for bad in ['tests/../check.py::x', 'tests/nope.py::x', 'check.py', 'tests/test_dev_admin.py::x; rm -rf ~',
                '-p evil', 42]:
        with pytest.raises(ValueError):
            runs.arguments('retest', {'tests': [bad]})
    with pytest.raises(ValueError):
        runs.arguments('retest', {'tests': []})


def test_example_names_checked():
    assert runs.arguments('example', {'example': 'wordcount'})[-1] == 'wordcount'
    for bad in ['../x', 'no_such_example_here', 'a b']:
        with pytest.raises(ValueError):
            runs.arguments('example', {'example': bad})


def test_wsl_commands_only_on_windows(monkeypatch):
    monkeypatch.setattr(runs, '_on_windows', lambda: False)
    assert not [c for c in runs.commands() if c['group'] == 'wsl']
    monkeypatch.setattr(runs, '_on_windows', lambda: True)
    assert [c for c in runs.commands() if c['group'] == 'wsl']


# ---------------------------------------------------------------- runs: started, stopped, kept

SLEEPER = [PY, '-c', 'import time\nprint("started", flush=True)\nwhile True: time.sleep(0.1)']
TABLE = {
    'hello': ('Hello', 'pc', 'This PC', [PY, '-c', 'import os; print("hi"); print(os.environ.get("FUSION_TEST_ENV"))'], 'self'),
    'many': ('Many', 'pc', 'This PC', [PY, '-c', 'for i in range(12000): print(i)'], 'self'),
    'fail': ('Fail', 'pc', 'This PC', [PY, '-c', 'print("FAILED tests/test_dev_admin.py::test_x - boom"); raise SystemExit(1)'], 'self'),
    'sleep': ('Sleep', 'pc', 'This PC', SLEEPER, 'self'),
}


def wait_for(run, seconds=30):
    end = time.time() + seconds
    while run.state == 'running' and time.time() < end:
        time.sleep(0.05)
    assert run.state != 'running', 'the run did not end'


def test_a_run_its_output_and_its_record(tmp_path):
    r = runs.Runs(tmp_path, table=TABLE, env={'FUSION_TEST_ENV': 'given'})
    run = r.start('hello')
    wait_for(run)
    assert run.state == 'passed' and run.lines_from(0)[0] == ['hi', 'given']
    record = r.record(run.id)
    assert record['state'] == 'passed' and record['tail'] == ['hi', 'given']
    assert sys.executable not in json.dumps(r.records())          # no path of this PC's in the record's arguments


def test_a_failed_run_keeps_its_failed_tests(tmp_path):
    r = runs.Runs(tmp_path, table=TABLE)
    run = r.start('fail')
    wait_for(run)
    assert run.state == 'failed' and run.returncode == 1
    assert r.records()[0]['failed'] == [{'test': 'tests/test_dev_admin.py::test_x', 'why': 'boom'}]


def test_the_output_in_memory_is_bounded(tmp_path):
    r = runs.Runs(tmp_path, table=TABLE)
    run = r.start('many')
    wait_for(run)
    lines, following, first = run.lines_from(0)
    assert len(lines) == runs.MAX_LINES and following == 12000 and first == 12000 - runs.MAX_LINES
    assert lines[-1] == '11999'
    assert len(run.log_path.read_text(encoding='utf-8').splitlines()) == 12000     # the log file keeps them all
    assert run.summary()['dropped'] == 12000 - runs.MAX_LINES


def test_the_same_command_twice_at_once_refused(tmp_path):
    r = runs.Runs(tmp_path, table=TABLE)
    run = r.start('sleep')
    try:
        with pytest.raises(RuntimeError):
            r.start('sleep')
    finally:
        r.stop(run.id)
        wait_for(run)


def test_a_run_stopped(tmp_path):
    r = runs.Runs(tmp_path, table=TABLE)
    run = r.start('sleep')
    end = time.time() + 20
    while not run.lines_from(0)[0] and time.time() < end:
        time.sleep(0.05)
    assert 'stopping' in r.stop(run.id)
    wait_for(run, runs.STOP_GRACE + 15)
    assert run.state == 'stopped'
    assert r.records()[0]['state'] == 'stopped'


def test_old_records_moved_not_deleted(tmp_path):
    r = runs.Runs(tmp_path, keep_runs=2, table=TABLE)
    for _ in range(3):
        run = r.start('hello')
        wait_for(run)
    assert len(r.records()) == 2
    old = list((tmp_path / 'runs' / 'old').glob('*.json'))
    assert len(old) == 1 and old[0].with_suffix('.log').exists()


def test_two_records_compared(tmp_path):
    r = runs.Runs(tmp_path, table=TABLE)
    a = r.start('hello')
    wait_for(a)
    b = r.start('fail')
    wait_for(b)
    c = r.compare(a.id, b.id)
    assert c['now_failing'] == ['tests/test_dev_admin.py::test_x'] and c['now_passing'] == []
    with pytest.raises(KeyError):
        r.record('../../x')


# ---------------------------------------------------------------- the footprint and the trail

def test_a_childs_peak_memory_measured():
    done, peak = footprint.run_measured([PY, '-c', 'x = bytearray(60 * 1024 * 1024); print(len(x))'])
    assert done.returncode == 0 and done.stdout.strip() == str(60 * 1024 * 1024)
    assert peak > 60 * 1024 * 1024


def test_run_measured_timeout_and_input():
    done, _ = footprint.run_measured([PY, '-c', 'import sys; print(sys.stdin.read().upper())'], input='abc')
    assert done.stdout.strip() == 'ABC'
    with pytest.raises(footprint.subprocess.TimeoutExpired):
        footprint.run_measured(SLEEPER, timeout=1)


def test_the_trail_written_only_when_asked(tmp_path, monkeypatch):
    monkeypatch.delenv(footprint.TRAIL_ENV, raising=False)
    assert footprint.measured([PY, '-c', 'print(1)'], 'p').stdout.strip() == '1'
    assert not list(tmp_path.glob('*.jsonl'))
    monkeypatch.setenv(footprint.TRAIL_ENV, str(tmp_path / 'memory'))
    for _ in range(2):
        footprint.measured([PY, '-c', 'print(2)'], 'program: two', 'a test')
    items = footprint.read_trail(tmp_path / 'memory', 'program: two')
    assert len(items) == 2 and items[0]['peak'] > 0 and items[0]['where'] == footprint.where()
    summary = footprint.trail_summary(items)
    assert summary[0]['runs'] == 2 and summary[0]['before'] == items[0]['peak']


def test_the_watcher_without_psutil_is_quiet(monkeypatch):
    monkeypatch.setattr(footprint, 'psutil', None)
    w = footprint.Watcher()
    w.sample()
    assert w.snapshot() == {'history': [], 'processes': {}, 'own': {}}
    assert footprint.machine()['psutil'] is False


# ---------------------------------------------------------------- settings and the data folder

def test_the_data_folder_never_inside_the_repo(tmp_path):
    with pytest.raises(ValueError):
        config.data_folder({'data_folder': str(ROOT / 'logs' / 'admin')})
    assert config.data_folder({'data_folder': str(tmp_path / 'admin')}).is_dir()


def test_the_local_file_written_with_defaults(tmp_path):
    path = tmp_path / 'local' / 'debugger.toml'
    assert config.load(path) == config.DEFAULTS
    assert path.exists() and 'data_folder' in path.read_text(encoding='utf-8')


# ---------------------------------------------------------------- the backend

@pytest.fixture
def backend(tmp_path):
    admin = server.Admin(tmp_path, {'keep_runs': 5, 'trail': False}, table=TABLE)
    srv = server.serve(admin)
    admin.server = srv
    yield admin
    admin.runs.stop_all()
    srv.shutdown()


def ask(admin, path, method='GET', body=None, token=True, host=None, kind='application/json'):
    conn = http.client.HTTPConnection('127.0.0.1', admin.port, timeout=20)
    headers = {'Host': host or f'127.0.0.1:{admin.port}'}
    if token:
        headers['X-Admin-Token'] = admin.token if token is True else token
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers['Content-Type'] = kind
    conn.request(method, path, body=data, headers=headers)
    response = conn.getresponse()
    text = response.read()
    conn.close()
    return response.status, (json.loads(text) if response.getheader('Content-Type', '').startswith('application/json') else text)


def test_backend_only_on_this_machine(backend):
    assert backend.server.server_address[0] == '127.0.0.1'
    assert ask(backend, '/api/status')[0] == 200


def test_backend_refuses_without_the_token(backend):
    assert ask(backend, '/api/runs', token=False)[0] == 401
    assert ask(backend, '/api/runs', token='wrong')[0] == 401


def test_backend_refuses_another_host(backend):
    assert ask(backend, '/api/runs', host='evil.example:80')[0] == 403
    assert ask(backend, '/', host='evil.example')[0] == 403


def test_the_token_file_and_no_token_on_the_page(backend):
    assert (backend.data / 'admin.token').read_text(encoding='ascii') == backend.token
    if os.name != 'nt':
        assert (backend.data / 'admin.token').stat().st_mode & 0o077 == 0
    status, page = ask(backend, '/', token=False)
    assert status == 200 and b'Fusion Dev Admin' in page and backend.token.encode() not in page
    assert ask(backend, '/../server.py', token=False)[0] == 404
    assert ask(backend, '/admin.js', token=False)[0] == 200


def test_backend_post_must_be_json(backend):
    assert ask(backend, '/api/commands/hello', 'POST', {}, kind='text/plain')[0] == 415
    assert ask(backend, '/api/commands/nope', 'POST', {})[0] == 400


def test_backend_runs_a_command_and_reads_its_log(backend):
    status, run = ask(backend, '/api/commands/hello', 'POST', {})
    assert status == 200
    end = time.time() + 30
    while ask(backend, '/api/runs')[1][0]['state'] == 'running' and time.time() < end:
        time.sleep(0.05)
    status, log = ask(backend, f'/api/runs/{run["id"]}/log?from=0')
    assert log['lines'][0] == 'hi'
    assert ask(backend, f'/api/records/{run["id"]}')[1]['state'] == 'passed'
    assert ask(backend, '/api/runs/no-such/log')[0] == 404


def test_the_window_stays_on_the_screen(tmp_path):
    """Never past the right or bottom edge (user, 2026-12-30): centred, or in the corner when almost full screen"""
    import json
    from types import SimpleNamespace
    from tools.debugger.admin import SCREEN_EDGE, window_place
    fake = SimpleNamespace(screens=[SimpleNamespace(width=1920, height=1080, x=0, y=0)])
    width, height, x, y = window_place(fake, tmp_path)                       # first start: 90%, centred
    assert x + width <= 1920 and y + height <= 1080 - SCREEN_EDGE
    assert x == (1920 - width) // 2 and y == (1080 - SCREEN_EDGE - height) // 2
    (tmp_path / 'window.json').write_text(json.dumps({'width': 2400, 'height': 1400}), encoding='utf-8')
    assert window_place(fake, tmp_path) == (1920, 1080 - SCREEN_EDGE, 0, 0)  # left larger than the screen - cut, corner
    (tmp_path / 'window.json').write_text(json.dumps({'width': 1000, 'height': 700}), encoding='utf-8')
    width, height, x, y = window_place(fake, tmp_path)
    assert (width, height) == (1000, 700) and x == 460 and y == (1020 - 700) // 2
    second = SimpleNamespace(screens=[SimpleNamespace(width=1280, height=800, x=1920, y=0)])
    width, height, x, y = window_place(second, tmp_path)                     # a screen not at 0, 0
    assert x >= 1920 and x + width <= 1920 + 1280


def test_one_dev_admin_only(tmp_path):
    """A second start finds the first and stops (exit code 3) - the VS Code button reads it (user, 2026-12-30);
    a pid left behind by a closed one, or given to another program since, is not a copy running"""
    import subprocess
    import textwrap
    from tools.debugger.admin import running_copy
    assert running_copy(tmp_path) is None                                    # no admin.json
    (tmp_path / 'admin.json').write_text(json.dumps({'port': None, 'stopped': True}), encoding='utf-8')
    assert running_copy(tmp_path) is None
    (tmp_path / 'admin.json').write_text(json.dumps({'pid': os.getpid()}), encoding='utf-8')
    assert running_copy(tmp_path) is None                                    # itself
    pretend = tmp_path / 'tools' / 'debugger' / 'admin.py'                   # a process whose command names admin.py
    pretend.parent.mkdir(parents=True)
    pretend.write_text(textwrap.dedent('import time\ntime.sleep(30)\n'), encoding='utf-8')
    other = subprocess.Popen([sys.executable, str(pretend)])
    try:
        (tmp_path / 'admin.json').write_text(json.dumps({'pid': other.pid}), encoding='utf-8')
        assert running_copy(tmp_path) == other.pid
        sleeper = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'])
        try:                                                                 # a pid now another program's
            (tmp_path / 'admin.json').write_text(json.dumps({'pid': sleeper.pid}), encoding='utf-8')
            assert running_copy(tmp_path) is None
        finally:
            sleeper.kill()
    finally:
        other.kill()
