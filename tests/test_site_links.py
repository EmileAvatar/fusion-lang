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


def test_tags_must_say_a_known_status_and_match_tutorial_json(tmp_path, monkeypatch):
    (tmp_path / 'special').mkdir()
    (tmp_path / 'special' / 'services.html').write_text('<h1 id="x">Services <span class="tag">built</span></h1>',
                                                        encoding='utf-8')
    (tmp_path / 'index.html').write_text('<h3>4. FSMA <span class="tag">soon</span></h3>', encoding='utf-8')
    (tmp_path / 'tutorial.json').write_text(
        '{"bar": [{"title": "Home", "page": "index.html", "index": [{"title": "FSMA", "status": "research"}]},'
        ' {"title": "Ref", "page": "index.html", "index": [{"title": "Services", "page": "special/services.html",'
        ' "status": "designed"}]}]}', encoding='utf-8')
    monkeypatch.setattr(site_links, 'SITE', tmp_path)
    text = '\n'.join(site_links.tag_problems())
    assert 'index.html: tag "soon" - not one of built, planned, designed, research, idea' in text
    assert 'special/services.html: tutorial.json says "designed" - its heading has no such tag' in text
    assert 'index.html: the FSMA card - tutorial.json says "research"' in text


def test_the_tools_pages_are_up_to_date():
    import site_lessons
    import site_reference
    for pages in (site_lessons.written(), site_reference.written()):
        stale = [p.name for p, text in pages.items() if not p.exists() or p.read_text(encoding='utf-8') != text]
        assert stale == []
