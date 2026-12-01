"""Task 65.5a - the site (files/tutorial/) holds together: every link, anchor, sheet, tutorial.json page and example."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))

import site_links  # noqa: E402


def test_the_site_holds_together():
    problems, _ = site_links.site_problems()
    assert problems == []


def test_a_broken_link_is_found(tmp_path, monkeypatch):
    (tmp_path / 'learn').mkdir()
    (tmp_path / 'tutorial.json').write_text('{"bar": [{"title": "Learn", "page": "learn/missing.html"}]}',
                                            encoding='utf-8')
    (tmp_path / 'index.html').write_text('<a href="learn/nope.html">x</a> <a href="#top">top</a>'
                                         '<a href="special/reference.html#sheet=None.html">s</a>', encoding='utf-8')
    monkeypatch.setattr(site_links, 'SITE', tmp_path)
    monkeypatch.setattr(site_links, 'WAITING_PAGE', tmp_path / 'learn' / 'learn.html')
    problems, _ = site_links.site_problems()
    text = '\n'.join(problems)
    assert 'index.html: learn/nope.html - no such file' in text
    assert 'index.html: #top - no element with id "top"' in text
    assert "page learn/missing.html doesn't exist" in text
