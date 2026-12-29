"""The Dev Admin's own settings on this PC (35.18 - files/spec/171-DevAdmin.md).

They live in tools/local/debugger.toml (git-ignored), written with the defaults on the first start - so the tool
works on any PC and any user: nothing PC-, user- or drive-specific is written into the code (user, 2026-12-29).
"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / 'tools' / 'local' / 'debugger.toml'
DEFAULTS = {'data_folder': '~/.fusion-admin', 'refresh': 2, 'keep_runs': 200}
TEMPLATE = '''# The Dev Admin's settings on this PC (git-ignored) - tools/debugger/README.md
# data_folder: the memory trail, the runs' records and their logs - outside the repo, never in it
#   (a synced folder such as Dropbox may have little space); ~ is your own home folder
data_folder = "~/.fusion-admin"
# refresh: seconds between the page's updates
refresh = 2
# keep_runs: how many runs' records are kept; older ones are moved to old/ (never deleted)
keep_runs = 200
'''


def load(path: Path = LOCAL) -> dict:
    """The settings - the defaults, then what the local file sets; the file written first if it is missing (and
    its folder exists - a fresh clone has tools/local/ only once a tool made it)."""
    settings = dict(DEFAULTS)
    if not path.exists():
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(TEMPLATE, encoding='utf-8')
        except OSError:
            return settings
    try:
        import tomllib
        with open(path, 'rb') as f:
            settings.update(tomllib.load(f))
    except (OSError, ValueError):
        pass
    return settings


def data_folder(settings: dict) -> Path:
    """Where the trail, the records and the logs go - made if missing; never inside the repo (it may be in a synced
    folder with little space, and nothing it holds belongs in git).
    [OS] ~ is the running user's home - windows: %USERPROFILE%; linux / macos / other Unix: $HOME"""
    folder = Path(os.path.expanduser(str(settings.get('data_folder') or DEFAULTS['data_folder']))).resolve()
    if folder == ROOT or ROOT in folder.parents:
        raise ValueError(f'the data folder {folder} is inside the repo - set data_folder in {LOCAL} to a folder '
                         f'outside it')
    folder.mkdir(parents=True, exist_ok=True)
    return folder
