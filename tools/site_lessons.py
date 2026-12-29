"""The tutorial's Learn pages (Task 65.2 - Section A): one page per item of the Learn index in tutorial.json.

    python tools/site_lessons.py            # write files/tutorial/learn/<name>.html and learn.html's index
    python tools/site_lessons.py --check    # are the pages up to date (the "site" check uses it)

Each page is made from what the project already has, so it keeps up as Fusion grows:
- its text: the item's "text" in tutorial.json, else the explanation under its example in files/SYNTAX_REFERENCE.md,
  else the example program's own opening comments
- its example: the real program from examples/ (built and run by the test suite - the site's rule 4), coloured with
  fusion-code.css's classes when the page is written
- its output: from running the program's built exe (python check.py --build-examples makes them)
- the Learn index on the left (the page's own item marked), the top bar, previous / next
An item with items of its own (Fusion Variables) gets a page too, leading to its items.
"""
import html
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / 'files' / 'tutorial'
LEARN = SITE / 'learn'
EXAMPLES = ROOT / 'examples'
REFERENCE = ROOT / 'files' / 'SYNTAX_REFERENCE.md'
GITHUB = 'https://github.com/EmileAvatar/fusion-lang'

sys.path.insert(0, str(ROOT))
from src.lexer.keywords import KEYWORDS  # noqa: E402
from tools.system_names import built_program  # noqa: E402

TYPE_WORDS = {'int', 'float', 'double', 'string', 'bool', 'char', 'byte', 'short', 'long', 'void', 'decimal',
              'money', 'int128', 'int256', 'bytes', 'List', 'Map', 'Dictionary'}


# ---------------------------------------------------------------- the code's colours (fusion-code.css)

_TOKEN = re.compile(r'(?P<com>//[^\n]*|/\*.*?\*/)|(?P<str>"(?:\\.|[^"\\\n])*")|(?P<chr>\'(?:\\.|[^\'\\\n])+\')'
                    r'|(?P<num>\b\d[\d_]*(?:\.\d+)?(?:[eE][-+]?\d+)?[a-zA-Z]*\b)|(?P<word>[A-Za-z_][A-Za-z0-9_]*)'
                    r'|(?P<other>.)', re.S)


def colour(code: str) -> str:
    """Fusion code as HTML, coloured with fusion-code.css's spans (kw type fn str num com)."""
    out = []
    tokens = list(_TOKEN.finditer(code))
    for k, m in enumerate(tokens):
        kind, text = m.lastgroup, html.escape(m.group())
        if kind == 'com':
            out.append(f'<span class="com">{text}</span>')
        elif kind in ('str', 'chr'):
            out.append(f'<span class="str">{text}</span>')
        elif kind == 'num':
            out.append(f'<span class="num">{text}</span>')
        elif kind == 'word':
            word = m.group()
            following = code[m.end():m.end() + 1]
            if word in TYPE_WORDS or (word[0].isupper() and word not in KEYWORDS):
                out.append(f'<span class="type">{text}</span>')
            elif word in KEYWORDS:
                out.append(f'<span class="kw">{text}</span>')
            elif following == '(':
                out.append(f'<span class="fn">{text}</span>')
            else:
                out.append(text)
        else:
            out.append(text)
    return ''.join(out)


# ---------------------------------------------------------------- the text of a lesson

def _inline(markdown: str) -> str:
    text = html.escape(markdown)
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    text = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', text)
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    return text


def reference_text(name: str) -> str:
    """The explanation under an example's code in SYNTAX_REFERENCE.md, as paragraphs - or ''."""
    lines = REFERENCE.read_text(encoding='utf-8').split('\n')
    start = next((k for k, l in enumerate(lines) if l.startswith(f'<!-- example: {name} |')), None)
    if start is None:
        return ''
    k = start + 1
    while k < len(lines) and not lines[k].startswith('```'):
        k += 1
    k += 1
    while k < len(lines) and not lines[k].startswith('```'):
        k += 1                                   # the code itself
    k += 1
    paragraphs, current = [], []
    while k < len(lines) and not lines[k].startswith(('####', '```', '<!--', '---', '## ')):
        if lines[k].strip():
            current.append(lines[k].strip())
        elif current:
            paragraphs.append(' '.join(current))
            current = []
        k += 1
    if current:
        paragraphs.append(' '.join(current))
    return ''.join(f'<p>{_inline(p)}</p>' for p in paragraphs)


def reference_heading(name: str) -> str:
    """The SYNTAX_REFERENCE.md heading over an example - its one-line summary - or ''."""
    lines = REFERENCE.read_text(encoding='utf-8').split('\n')
    start = next((k for k, l in enumerate(lines) if l.startswith(f'<!-- example: {name} |')), None)
    if start is None:
        return ''
    for k in range(start - 1, max(start - 4, -1), -1):
        if lines[k].startswith('####'):
            heading = re.sub(r'\s*\(Task [^)]*\)\s*$', '', lines[k].lstrip('#').strip())
            return f'<p class="lead">{_inline(heading)}</p>'
    return ''


def program_comments(code: str) -> str:
    said = []
    for line in code.split('\n'):
        if line.startswith('//'):
            said.append(line[2:].strip())
        elif line.strip():
            break
    return f'<p>{_inline(" ".join(said))}</p>' if said else ''


_OUTPUTS: dict = {}


def run_all(examples) -> None:
    """Run every example once, side by side, so building the pages (and the site check) takes seconds."""
    from concurrent.futures import ThreadPoolExecutor
    todo = [e for e in set(examples) if e not in _OUTPUTS]
    with ThreadPoolExecutor(max_workers=16) as pool:
        for example, output in zip(todo, pool.map(_run_once, todo)):
            _OUTPUTS[example] = output


def run_output(example: str) -> str:
    if example not in _OUTPUTS:
        _OUTPUTS[example] = _run_once(example)
    return _OUTPUTS[example]


def by_name(path) -> str:
    """[OS] the order files are listed in - Python sorts paths ignoring case on windows but not on linux / macos, so
    the pages would differ by system (35.17b2): one order everywhere, case ignored (what windows always gave)."""
    return path.as_posix().lower()


def _run_once(example: str) -> str:
    exe = built_program(EXAMPLES / example)
    import tempfile
    import time
    source = EXAMPLES / (example + '.fusion')
    if not exe.exists() and source.exists():
        # a fresh copy (a new PC, the Linux runs - 35.17b2) has no programs built yet: built here, as check.py's
        # examples step would, so the page shows the output instead of none
        subprocess.run([sys.executable, str(ROOT / 'main.py'), str(source)], capture_output=True, timeout=120,
                       stdin=subprocess.DEVNULL)
    ran = None
    for attempt in range(3):
        # check.py's examples and leak steps rebuild these programs at the same time - one being written is missing
        # or locked for a moment, and on a loaded machine slow: looked at again before giving up (42.52e)
        if attempt:
            time.sleep(2)
        if not exe.exists():
            continue
        try:
            # In a folder of its own: another check running the same program at the same time (syntax_files and its
            # fusion_example.bin) can't change what it prints (found by 67.4's failure logs)
            with tempfile.TemporaryDirectory() as tmp:
                ran = subprocess.run([str(exe), '--headless'], capture_output=True, timeout=20,
                                     stdin=subprocess.DEVNULL, cwd=tmp)
            break
        except (OSError, subprocess.TimeoutExpired):
            continue
    if ran is None:
        return ''
    text = ran.stdout.decode('utf-8', 'replace').replace('\r\n', '\n').strip('\n')
    lines = [line for line in text.split('\n') if not line.startswith('[freed')]
    if len(lines) > 40:
        lines = lines[:40] + ['...']
    return '\n'.join(lines)


# ---------------------------------------------------------------- the pages

def slug(title: str, parent: str = '') -> str:
    word = re.sub(r'^Fusion ', '', title)
    word = re.sub(r'[^a-z0-9]+', '-', word.lower()).strip('-') or 'page'
    return f'{parent}-{word}' if parent else word


def pages_in_order(index: list) -> list:
    """Every page of the index, in reading order: (item, file name, parent item or None)."""
    pages = []
    for item in index:
        if 'group' in item or item.get('page') == 'learn/learn.html':
            continue
        name = slug(item['title'])
        pages.append((item, f'{name}.html', None))
        for child in item.get('items', []):
            pages.append((child, f'{slug(child["title"], name)}.html', item))
    return pages


def sidebar(index: list, current: str, base: str = '') -> str:
    """The Learn index; `current` - the page marked (a path from learn/); `base` - from the page's folder to learn/."""
    lines = ['<aside class="sidebar">', '      <div class="sidebar-title">Fusion Tutorial</div>',
             f'      <a{" class=\"active\"" if current == "learn.html" else ""} href="{base}learn.html">Fusion HOME</a>']
    for item in index:
        if 'group' in item:
            lines.append(f'      <div class="sidebar-group">{html.escape(item["group"])}</div>')
            if item.get('from') == 'examples/':                    # the Examples section (65.2b): a topic each
                # each topic folds open on its programs (user, 2026-12-14) - open, and the program marked, on its page
                for topic, title, programs in example_topics():
                    page = f'examples-{topic}.html'
                    mark = ' class="active"' if current == page else ''
                    is_open = current == page or current.startswith(f'examples/{topic}/')
                    lines.append(f'      <details{" open" if is_open else ""}>')
                    lines.append(f'        <summary><a{mark} href="{base}{page}">{html.escape(title)}</a></summary>')
                    for example in programs:
                        name = example.split('/')[-2] if example.endswith('/main') else example.split('/')[-1]
                        child_page = f'examples/{topic}/{name}.html'
                        child_mark = ' class="active"' if child_page == current else ''
                        lines.append(f'        <a{child_mark} href="{base}{child_page}">'
                                     f'{html.escape(example_title(example))}</a>')
                    lines.append('      </details>')
            continue
        if item.get('page') == 'learn/learn.html':
            continue
        name = slug(item['title'])
        page = f'{name}.html'
        mark = ' class="active"' if page == current else ''
        if not item.get('items'):
            lines.append(f'      <a{mark} href="{base}{page}">{html.escape(item["title"])}</a>')
            continue
        children = [(c, f'{slug(c["title"], name)}.html') for c in item['items']]
        is_open = page == current or any(p == current for _, p in children)
        lines.append(f'      <details{" open" if is_open else ""}>')
        lines.append(f'        <summary><a{mark} href="{base}{page}">{html.escape(item["title"])}</a></summary>')
        for child, child_page in children:
            child_mark = ' class="active"' if child_page == current else ''
            lines.append(f'        <a{child_mark} href="{base}{child_page}">{html.escape(child["title"])}</a>')
        lines.append('      </details>')
    lines.append('    </aside>')
    return '\n'.join(lines)


def top_bar(up: str = '../') -> str:
    return ('<header class="topbar">\n'
            f'    <a class="brand" href="{up}index.html">&#127959;&#65039; Fusion</a>\n'
            '    <nav class="tabs">\n'
            f'      <a class="tab" href="{up}index.html">Home</a>\n'
            f'      <a class="tab active" href="{up}learn/learn.html">Learn</a>\n'
            f'      <a class="tab" href="{up}special/reference.html">Reference Sheets</a>\n'
            f'      <a class="tab" href="{GITHUB}" target="_blank" rel="noopener">GitHub</a>\n'
            '    </nav>\n'
            '  </header>')


def pager(before, after) -> str:
    left = f'<a class="button" href="{before[1]}">&#8249; {html.escape(before[0]["title"])}</a>' if before else '<span></span>'
    right = (f'<a class="button next" href="{after[1]}">{html.escape(after[0]["title"])} &#8250;</a>'
             if after else '<span></span>')
    return f'<div class="pager">{left}{right}</div>'


def lesson_body(item: dict, parent_children: list) -> str:
    example = item.get('example')
    code = (EXAMPLES / (example + '.fusion')).read_text(encoding='utf-8') if example else ''
    name = example.split('/')[-1] if example else ''
    text = f'<p>{_inline(item["text"])}</p>' if item.get('text') else ''
    if not text and example:
        text = (reference_heading(name) + reference_text(name)) or program_comments(code)
    parts = [text]
    if parent_children:
        parts.append('<ul class="lesson-list">' + ''.join(
            f'<li><a href="{page}">{html.escape(child["title"])}</a></li>' for child, page in parent_children) + '</ul>')
    if example:
        output = run_output(example)
        parts.append('<div class="example">\n        <div class="example-title">Example</div>\n'
                     f'<pre class="fusion"><code>{colour(code.rstrip())}</code></pre>')
        if output:
            parts.append(f'        <div class="example-output">{html.escape(output)}</div>')
        parts.append('      </div>')
        parts.append(f'<p class="source">The program <code>examples/{html.escape(example)}.fusion</code> - built and run '
                     f'by the test suite.</p>')
    return '\n      '.join(p for p in parts if p)


def page_html(index, item, page, before, after, children) -> str:
    title = html.escape(item['title'])
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title} - Fusion</title>
  <link rel="stylesheet" href="../site.css">
  <link rel="stylesheet" href="../fusion-code.css">
  <script src="../site.js" defer></script>
</head>
<body>

  <!-- Written by tools/site_lessons.py from tutorial.json and examples/ - not by hand (Task 65.2) -->
  {top_bar()}

  <div class="layout">

    {sidebar(index, page)}

    <main class="content">
      <h1>{title}</h1>
      {pager(before, after)}
      {lesson_body(item, children)}
      {pager(before, after)}
    </main>

  </div>

  <footer class="footer">Fusion - the tutorial (written from tutorial.json and examples/ by tools/site_lessons.py)</footer>

</body>
</html>
'''


# ---------------------------------------------------------------- Section B: the examples (65.2b)

def example_topics() -> list:
    """(topic, title, [example paths without .fusion]) for each numbered folder of examples/, in order."""
    topics = []
    for folder in sorted((p for p in EXAMPLES.iterdir() if p.is_dir() and re.match(r'\d\d_', p.name)), key=by_name):
        title = folder.name[3:].replace('_', ' ')
        title = title[0].upper() + title[1:]
        if folder.name.endswith('projects'):
            programs = [f'{folder.name}/{p.parent.name}/main' for p in sorted(folder.glob('*/main.fusion'), key=by_name)]
        else:
            programs = [f'{folder.name}/{p.stem}' for p in sorted(folder.glob('*.fusion'), key=by_name)]
        topics.append((folder.name[3:].replace('_', '-'), title, programs))
    return topics


def example_title(example: str) -> str:
    parts = example.split('/')
    if parts[-1] == 'main':
        return f'{parts[-2]} (a project)'
    heading = reference_heading(parts[-1])
    if heading:
        text = re.sub(r'<[^>]+>', '', heading)
        return html.unescape(text)
    return parts[-1].replace('_', ' ')


# what a program uses -> the Learn lesson that explains it (its title in tutorial.json)
USES = [
    (r'^\s*(?:[A-Za-z_][\w<>, \[\]]*\s)?\w+\s*=\s*[^=]', 'Declaring'), (r'\blet\b|\bvar\b', 'let and var'),
    (r'^\s*const\b', 'const'), (r'\bassert\b', 'Constants and assert'),
    (r'\bstring\b', 'Strings'), (r'"[^"\n]*\{[A-Za-z@]', 'Interpolation'),
    (r'\w\s*[%/]\s*\w', 'Arithmetic'), (r'==|!=', 'Comparison'), (r'\band\b|\bor\b|\bnot\b', 'and, or, not'),
    (r'\bif\b', 'Fusion If...Else'), (r'\bmatch\b', 'match'), (r'\bwhile\b', 'Fusion While Loop'),
    (r'\bfor\b', 'for'), (r'\bforeach\b', 'foreach'), (r'\bdo\b', 'Fusion do-while'), (r'^\s*loop\b', 'Fusion loop'),
    (r'\bcheck\b', 'Checks and labels'), (r'loopCounter', 'loopCounter'),
    (r'\b(?:int|string|double|bool|float|long|char|byte)\[', 'Arrays'),
    (r'\bfunction\b', 'Fusion Functions'), (r'\bfunc\s*\(', 'Fusion Lambdas'),
    (r'\bstruct\b', 'Fusion Structs'), (r'\bclass\b', 'Fusion Classes'), (r'\binterface\b|\bimplements\b', 'Fusion Interfaces'),
    (r'\binherits\b|\bsuper\b', 'Fusion Inheritance'), (r'\benum\b', 'Fusion Enums'),
    (r'\bList<', 'Fusion Lists'), (r'\bMap<', 'Fusion Maps'), (r'<T\b|<K\b', 'Fusion Generics'),
    (r'\bcatch\b', 'Fusion try / catch'), (r'\bError\b', 'Fusion Errors'), (r'\?\.|\?\?', 'Fusion Null Guard'),
    (r'\bimport\b', 'Fusion Modules and Imports'), (r'\bnamespace\b', 'Fusion Namespaces'),
]


def lesson_pages(index: list) -> dict:
    """Each lesson's title -> its page (from learn/)."""
    return {item['title']: page for item, page, _ in pages_in_order(index)}


def lessons_used(example: str, code: str, index: list) -> list:
    """(title, page) of every lesson the example uses - those naming it first, then what its code uses - in index order."""
    pages = lesson_pages(index)
    found = {item['title'] for item, _, _ in pages_in_order(index) if item.get('example') == example}
    for pattern, title in USES:
        if title in pages and re.search(pattern, code, re.M):
            found.add(title)
    return [(item['title'], page) for item, page, _ in pages_in_order(index) if item['title'] in found]


def page_shell(title: str, up: str, aside: str, body: str) -> str:
    """A tutorial page: `up` from its folder to the site's top folder."""
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)} - Fusion</title>
  <link rel="stylesheet" href="{up}site.css">
  <link rel="stylesheet" href="{up}fusion-code.css">
  <script src="{up}site.js" defer></script>
</head>
<body>

  <!-- Written by tools/site_lessons.py from tutorial.json and examples/ - not by hand (Task 65.2) -->
  {top_bar(up)}

  <div class="layout">

    {aside}

    <main class="content">
      <h1>{html.escape(title)}</h1>
      {body}
    </main>

  </div>

  <footer class="footer">Fusion - the tutorial (written from tutorial.json and examples/ by tools/site_lessons.py)</footer>

</body>
</html>
'''


def example_pages(index: list) -> dict:
    """Section B: a page per topic (learn/examples-<topic>.html) and per program (learn/examples/<topic>/<name>.html)."""
    out = {}
    topics = example_topics()
    for t, (topic, title, programs) in enumerate(topics):
        rows = []
        for example in programs:
            name = example.split('/')[-2] if example.endswith('/main') else example.split('/')[-1]
            rows.append(f'<li><a href="examples/{topic}/{name}.html">{html.escape(example_title(example))}</a></li>')
        before = (({'title': topics[t - 1][1]}, f'examples-{topics[t - 1][0]}.html') if t > 0 else None)
        after = (({'title': topics[t + 1][1]}, f'examples-{topics[t + 1][0]}.html') if t + 1 < len(topics) else None)
        body = (f'{pager(before, after)}\n      <p class="lead">{len(programs)} example programs - each a real program from '
                f'<code>examples/</code>, built and run by the test suite.</p>\n      <ul class="lesson-list">'
                + ''.join(rows) + '</ul>')
        out[LEARN / f'examples-{topic}.html'] = page_shell(f'Examples: {title}', '../',
                                                           sidebar(index, f'examples-{topic}.html'), body)
        for k, example in enumerate(programs):
            name = example.split('/')[-2] if example.endswith('/main') else example.split('/')[-1]
            page = f'examples/{topic}/{name}.html'

            def link(other):
                other_name = other.split('/')[-2] if other.endswith('/main') else other.split('/')[-1]
                return ({'title': example_title(other)}, f'{other_name}.html')
            ex_before = link(programs[k - 1]) if k > 0 else ({'title': title}, f'../../examples-{topic}.html')
            ex_after = link(programs[k + 1]) if k + 1 < len(programs) else None
            out[LEARN / 'examples' / topic / f'{name}.html'] = page_shell(
                example_title(example), '../../../', sidebar(index, page, '../../'),
                example_body(example, index, ex_before, ex_after))
    return out


def example_body(example: str, index: list, before, after) -> str:
    source = EXAMPLES / (example + '.fusion')
    code = source.read_text(encoding='utf-8')
    name = example.split('/')[-1]
    text = (reference_text(name) if name != 'main' else '') or program_comments(code)
    parts = [pager(before, after), text]
    files = [(source, code)]
    if name == 'main':                                       # a project: its other files too
        files += [(p, p.read_text(encoding='utf-8')) for p in sorted(source.parent.rglob('*.fusion'), key=by_name)
                  if p != source]
    for path, text_of in files:
        shown = path.relative_to(EXAMPLES.parent).as_posix()
        parts.append(f'<div class="example">\n        <div class="example-title">{html.escape(shown)}</div>\n'
                     f'<pre class="fusion"><code>{colour(text_of.rstrip())}</code></pre>\n      </div>')
    output = run_output(example)
    if output:
        parts.append(f'<div class="example-output">{html.escape(output)}</div>')
    used = lessons_used(example, '\n'.join(t for _, t in files), index)
    if used:
        parts.append('<h2>Lessons it uses</h2>\n      <p>' + ' &middot; '.join(
            f'<a href="../../{page}">{html.escape(title)}</a>' for title, page in used) + '</p>')
    parts.append(pager(before, after))
    return '\n      '.join(p for p in parts if p)


def written() -> dict:
    """Every page the tool writes: path -> its text."""
    data = json.loads((SITE / 'tutorial.json').read_text(encoding='utf-8'))
    index = next(p for p in data['bar'] if p['id'] == 'learn')['index']
    order = pages_in_order(index)
    run_all([item['example'] for item, _, _ in order if item.get('example')]
            + [e for _, _, programs in example_topics() for e in programs])
    out = {}
    for k, (item, page, parent) in enumerate(order):
        before = order[k - 1][:2] if k > 0 else ({'title': 'Fusion HOME'}, 'learn.html')
        after = order[k + 1][:2] if k + 1 < len(order) else None
        children = [(c, p) for c, p, par in order if par is item]
        out[LEARN / page] = page_html(index, item, page, before, after, children)
    home = (LEARN / 'learn.html').read_text(encoding='utf-8')
    home = re.sub(r'<aside class="sidebar">.*?</aside>', lambda _: sidebar(index, 'learn.html'), home, count=1, flags=re.S)
    out[LEARN / 'learn.html'] = home
    out.update(example_pages(index))                     # Section B - the examples (65.2b)
    return out


def main(argv) -> int:
    pages = written()
    if '--check' in argv:
        stale = [p.name for p, text in pages.items()
                 if not p.exists() or p.read_text(encoding='utf-8') != text]
        if stale:
            print(f'{len(stale)} Learn page(s) out of date - fix: python tools/site_lessons.py ({", ".join(stale[:5])})')
            return 1
        print('the Learn pages are up to date')
        return 0
    for path, text in pages.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8', newline='\n')
    print(f'wrote {len(pages) - 1} Learn pages and learn.html\'s index')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
