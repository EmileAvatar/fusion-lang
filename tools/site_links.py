"""The site holds together (Task 65.5a): files/tutorial/.

- every local link and image in every page leads to a file that exists, and every `#anchor` to an element with that id
- a `#sheet=Name.html` link (site.js, Task 64) names a page in special/
- tutorial.json is valid; every page it names exists, and every example program it names exists in examples/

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
    return problems, waiting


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
    return problems


if __name__ == '__main__':
    found, later = site_problems()
    print('\n'.join(found) or 'the site holds together')
    if later:
        print(f'{len(later)} lesson link(s) waiting for Task 65.2')
