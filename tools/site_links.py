"""The site holds together (Task 65.5a): files/tutorial/.

- every local link and image in every page leads to a file that exists, and every `#anchor` to an element with that id
- a `#sheet=Name.html` link (site.js, Task 64) names a page in special/
- tutorial.json is valid; every page it names exists, and every example program it names exists in examples/
- every SYNTAX_REFERENCE example is a lesson in the Learn index (Task 73.3)

The lessons learn/learn.html's index names but are not written yet are a known gap until Task 65.2 - counted
apart (`waiting`), not failures.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / 'files' / 'tutorial'
EXAMPLES = ROOT / 'examples'
WAITING_PAGE = SITE / 'learn' / 'learn.html'          # its lessons come with Task 65.2


def _ids(path: Path, cache: dict) -> set:
    if path not in cache:
        text = path.read_text(encoding='utf-8')
        cache[path] = set(re.findall(r'\bid="([^"]+)"', text))
    return cache[path]


def site_problems() -> tuple:
    """(problems, waiting) - each a list of lines."""
    problems, waiting, cache = [], [], {}
    for page in sorted(SITE.rglob('*.html')):
        where = page.relative_to(SITE).as_posix()
        text = page.read_text(encoding='utf-8')
        for target in re.findall(r'\b(?:href|src)="([^"]+)"', text):
            if re.match(r'^[a-z]+:', target) or target.startswith('//'):
                continue                                  # https:, mailto:, data: ...
            file_part, _, anchor = target.partition('#')
            linked = (page.parent / file_part).resolve() if file_part else page
            if file_part and not linked.exists():
                problems.append(f'{where}: {target} - no such file')
                continue
            if not anchor:
                continue
            if anchor.startswith('sheet='):
                if not (SITE / 'special' / anchor[len('sheet='):]).exists():
                    problems.append(f'{where}: {target} - no such sheet in special/')
                continue
            if linked.suffix == '.html' and anchor not in _ids(linked, cache):
                line = f'{where}: {target} - no element with id "{anchor}"'
                (waiting if linked == WAITING_PAGE and page == WAITING_PAGE else problems).append(line)
    problems += _structure_problems()
    problems += tag_problems()
    return problems, waiting


TAG_WORDS = ('built', 'planned', 'designed', 'research', 'idea')     # as FeatureTree.md's tags (Task 65.5b)


def _tag_word(text: str) -> str:
    word = re.sub(r'^(an?|the)\s+', '', text.strip().lower())
    return word.split()[0].strip('-,.') if word else ''


def tag_problems() -> list:
    """Every `<span class="tag">` says a known status, and a page tutorial.json gives a status shows that tag."""
    problems = []
    for page in sorted(SITE.rglob('*.html')):
        where = page.relative_to(SITE).as_posix()
        for tag in re.findall(r'<span class="tag">([^<]*)</span>', page.read_text(encoding='utf-8')):
            if _tag_word(tag) not in TAG_WORDS:
                problems.append(f'{where}: tag "{tag}" - not one of {", ".join(TAG_WORDS)}')
    try:
        data = json.loads((SITE / 'tutorial.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return problems
    home = (SITE / 'index.html').read_text(encoding='utf-8') if (SITE / 'index.html').exists() else ''

    def walk(items):
        for item in items:
            status = item.get('status')
            if status:
                if item.get('page'):
                    path = SITE / item['page']
                    text = path.read_text(encoding='utf-8') if path.exists() else ''
                    heading = re.search(r'<h1[^>]*>(.*?)</h1>', text, re.S)
                    tags = re.findall(r'<span class="tag">([^<]*)</span>', heading.group(1)) if heading else []
                    if status not in [_tag_word(t) for t in tags]:
                        problems.append(f'{item["page"]}: tutorial.json says "{status}" - its heading has no such tag')
                else:                                   # a home-page feature: its card says the same
                    card = re.search(r'<h3>[^<]*' + re.escape(item['title']) + r'[^<]*(<span class="tag">([^<]*)</span>)?',
                                     home)
                    if card and _tag_word(card.group(2) or '') != status:
                        problems.append(f'index.html: the {item["title"]} card - tutorial.json says "{status}"')
            walk(item.get('items', []))
    for part in data.get('bar', []):
        walk(part.get('index', []))
    return problems


def _structure_problems() -> list:
    problems = []
    try:
        data = json.loads((SITE / 'tutorial.json').read_text(encoding='utf-8'))
    except (OSError, ValueError) as e:
        return [f'tutorial.json: {e}']

    def walk(items, part):
        for item in items:
            page = item.get('page')
            if page and not (SITE / page).exists():
                problems.append(f'tutorial.json ({part}): page {page} - no such file')
            example = item.get('example')
            if example and not (EXAMPLES / (example + '.fusion')).exists():
                problems.append(f'tutorial.json ({part}): example {example} - not in examples/')
            walk(item.get('items', []), part)
    for part in data.get('bar', []):
        page = part.get('page')
        if page and not (SITE / page).exists():
            problems.append(f'tutorial.json: the bar part {part.get("title")} - page {page} doesn\'t exist')
        walk(part.get('index', []), part.get('title', '?'))
    problems += _lesson_coverage(data)
    return problems


def _lesson_coverage(data: dict) -> list:
    """Every SYNTAX_REFERENCE example is a lesson (Task 73.3, CLAUDE.md Rule 1.7) - so the tutorial keeps up."""
    reference = ROOT / 'files' / 'SYNTAX_REFERENCE.md'
    if not reference.exists():
        return []
    named = re.findall(r'^<!-- example: (\w+)', reference.read_text(encoding='utf-8'), re.M)   # a marker line
    used = set()

    def walk(items):
        for item in items:
            if item.get('example'):
                used.add(item['example'].split('/')[-1])
            walk(item.get('items', []))
    for part in data.get('bar', []):
        walk(part.get('index', []))
    return [f'SYNTAX_REFERENCE example {name} - no lesson in tutorial.json\'s Learn index; add it under the item it '
            f'belongs to, then run python tools/site_lessons.py' for name in sorted(set(named) - used)]


if __name__ == '__main__':
    found, later = site_problems()
    print('\n'.join(found) or 'the site holds together')
    if later:
        print(f'{len(later)} lesson link(s) waiting for Task 65.2')
