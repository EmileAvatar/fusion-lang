"""Tests for HP.8 - every setting in the master template (files/fusionSettings.xml).

The template lists every setting there is: built ones, and ones decided but not built yet (status="designed" or
"idea"). The compiler leaves the second kind out - they are not defaults, not checked, not reported by --settings;
writing one in a settings file or a Fusion.Settings block is an error naming its task. The sample
files/showcase/fusion.toml is the template's example - it parses and holds every setting at its default, tagged as
the template says; tools/settings_doc.py (the settings check) reports any way it differs.
"""

import xml.etree.ElementTree as ET

import pytest

from src.config import ProjectConfigError
from src.config.settings_block import read_settings_block
from src.config.settings_files import TEMPLATE_PATH, default_settings, not_built, read_template
from tests.test_settings_formats import load
from tools import settings_doc


def test_a_designed_setting_is_not_a_default():
    sections, settings = read_template()
    names = {(s.section, s.name) for s in settings}
    assert ('memory', 'ownership') in names                  # built
    assert ('dsl', 'allowed') not in names                    # designed (72.6)
    assert ('hotpath', 'hugePages') not in names              # an idea
    assert 'hotpath' not in sections and 'dsl' not in sections   # no built setting there yet
    data, _ = default_settings()
    assert 'threads' not in data and 'output' not in data['build']


def test_the_template_holds_built_and_designed_both():
    root = ET.parse(TEMPLATE_PATH).getroot()
    every = [s for s in root.iter('setting')]
    built = [s for s in every if not s.get('status')]
    assert len(built) == len(read_template()[1])
    assert {s.get('status') for s in every if s.get('status')} == {'designed', 'idea'}
    assert ('dsl', 'allowed') in not_built()


@pytest.mark.parametrize('text, says', [
    ('[dsl]\nallowed = ["Shop.Rules"]\n', 'dsl.allowed is designed, not built yet (72.6)'),
    ('[build]\noutput = "lib"\n', 'build.output is designed, not built yet'),
    ('[hotpath]\nhuge_pages = true\n', 'hotpath.hugePages is idea, not built yet (42.24)'),
    ('[Concurrency.Defaults]\nmailbox = 4\n', 'concurrency.defaults.mailbox is designed'),
])
def test_writing_a_designed_setting_names_its_task(tmp_path, text, says):
    with pytest.raises(ProjectConfigError, match=says.replace('(', r'\(').replace(')', r'\)')):
        load(tmp_path, 'settings.toml', text)


def test_a_built_setting_beside_it_still_works(tmp_path):
    assert load(tmp_path, 'settings.toml', '[build]\nmode = "release"\n').build.mode == 'release'


@pytest.mark.parametrize('line, says', [
    ('    dsl.allowed = []', 'dsl.allowed is designed, not built yet (72.6)'),
    ('    runsContinuously = true', 'safety.runsContinuously is designed, not built yet'),
])
def test_a_designed_setting_in_a_settings_block(line, says):
    with pytest.raises(ValueError, match=says.replace('(', r'\(').replace(')', r'\)')):
        read_settings_block('Fusion.Settings {\n' + line + '\n}\nvoid function main()\n    print("x")\n', 'app.fusion')


def test_the_sample_and_the_template_agree():
    assert settings_doc.sample_problems() == []
    assert settings_doc.settings_problems() == []


def _sample(tmp_path, monkeypatch, change):
    text = settings_doc.SAMPLE.read_text(encoding='utf-8')
    path = tmp_path / 'fusion.toml'
    path.write_text(change(text), encoding='utf-8')
    monkeypatch.setattr(settings_doc, 'SAMPLE', path)
    monkeypatch.setattr(settings_doc, 'ROOT', tmp_path)
    return settings_doc.sample_problems()


def test_a_sample_that_does_not_parse(tmp_path, monkeypatch):
    problems = _sample(tmp_path, monkeypatch, lambda t: t.replace('[numbers]', '[numbers] oops', 1))
    assert len(problems) == 1 and 'does not parse' in problems[0]


def test_a_setting_only_in_the_sample(tmp_path, monkeypatch):
    problems = _sample(tmp_path, monkeypatch, lambda t: t.replace('[numbers]\n', '[numbers]\n# [designed] x\nnewThing = 1\n', 1))
    assert problems == ['fusion.toml: [numbers] newThing is not in fusionSettings.xml - add it there first (the master list)']


def test_a_setting_missing_from_the_sample_or_not_at_its_default(tmp_path, monkeypatch):
    problems = _sample(tmp_path, monkeypatch,
                       lambda t: t.replace('ownership = "strict"', 'ownership = "relaxed"').replace('\nloopLimit = ', '\nx_loopLimit = '))
    assert "fusion.toml: [memory] ownership = 'relaxed', the default is 'strict'" in problems
    assert any('[safety] loopLimit missing' in p for p in problems)


def test_a_wrong_tag(tmp_path, monkeypatch):
    problems = _sample(tmp_path, monkeypatch, lambda t: t.replace(
        '# [designed] DSL modules that run anything', '# [built] DSL modules that run anything'))
    assert problems == ['fusion.toml: [dsl] allowed tagged [built], fusionSettings.xml says designed']


def test_a_project_library_in_the_sample_is_its_own():
    assert not [p for p in settings_doc.sample_problems() if '[libraries] SQL' in p]
