"""The site's hand-written pages kept in step (Tasks 64, 65): the top bar on every page, the Reference Sheets index on
the pages it covers, the Reference Sheets page itself, and a slim bar back to the site on each reference sheet.

    python tools/site_reference.py            # write them
    python tools/site_reference.py --check    # are they up to date (part of the "site" check)

The Learn pages are tools/site_lessons.py's; the grammar sheet's bar is written by tools/ebnf_html.py.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / 'files' / 'tutorial'
GITHUB = '<a class="tab" href="https://github.com/EmileAvatar/fusion-lang" target="_blank" rel="noopener">GitHub</a>'


def bar(up: str, active: str) -> str:
    tabs = [('home', 'Home', 'index.html'), ('learn', 'Learn', 'learn/learn.html'),
            ('reference', 'Reference Sheets', 'special/reference.html')]
    lines = ['<nav class="tabs">']
    for key, title, page in tabs:
        cls = 'tab active' if key == active else 'tab'
        lines.append(f'      <a class="{cls}" href="{up}{page}">{title}</a>')
    lines.append('      ' + GITHUB)
    lines.append('    </nav>')
    return '\n'.join(lines)


# The Reference Sheets index: a section heading per page (never folding - the site's rule 8), its parts under it
GROUPS = [
    ('ownership', 'Ownership', '../special/ownership.html', [
        ('one-owner', 'One owner'), ('moving', 'Moving'), ('borrowing', 'Borrowing'), ('readonly', 'readonly'),
        ('one-writer', 'One writer'), ('settings', 'Settings: strict / relaxed')]),
    ('services', 'Services', '../special/services.html', [
        ('the-problem', 'The problem'), ('what-a-service-is', 'What a service is'),
        ('using-a-service', 'Using a service'), ('why-it-solves-them', 'Why it solves them'),
        ('how-a-service-runs', 'How a service runs'), ('a-plain-variable', '- a plain variable'),
        ('atomics', '- atomics'), ('a-mailbox', '- a mailbox')]),
    ('events', 'Events', '../special/events.html', [
        ('what-an-event-is', 'What an event is'), ('a-complete-example', 'A complete example'),
        ('step-by-step', 'Step by step'), ('without-events', 'Without events')]),
    ('hidl', 'HIDL', '../special/hidl.html', [('what-hidl-will-be', 'What HIDL will be'), ('ideas', 'Ideas')]),
    ('cross-compiler', 'Cross Compiler', '../special/cross-compiler.html', [
        ('other-languages-through-fusion', 'Other languages through Fusion'), ('how-it-is-named', 'How it is named')]),
]
SHEETS = [('ArrayCube.html', 'Array Cube'), ('DataStructures.html', 'Data Structures'),
          ('fusion.ebnf.html', 'Fusion grammar (EBNF)'), ('FusionTypes.html', 'Fusion Types'),
          ('Library.html', 'Fusion Library')]                      # Library.html: tools/library_doc.py (71.7c)
HAND_SHEETS = ('ArrayCube.html', 'DataStructures.html', 'FusionTypes.html')     # the grammar's: tools/ebnf_html.py

SHEET_BAR = ('<!-- fusion-sheet-bar: tools/site_reference.py -->\n'
             '<div style="font: 14px system-ui, \'Segoe UI\', sans-serif; padding: 7px 14px; background: #282a35;">'
             '<a href="../index.html" target="_top" style="color: #f5f7fa; text-decoration: none; font-weight: 700;">'
             '&#127959;&#65039; Fusion</a> <span style="color: #9aa5b1;">&rsaquo;</span> '
             '<a href="reference.html" target="_top" style="color: #f5f7fa; text-decoration: none;">Reference Sheets</a>'
             '</div>\n<!-- /fusion-sheet-bar -->')


def index(current: str) -> str:
    lines = ['<aside class="sidebar">', '      <div class="sidebar-title">Reference Sheets</div>',
             f'      <a{" class=\"active\"" if current == "reference" else ""} href="../special/reference.html">'
             'About the sheets</a>']
    for key, title, page, sections in GROUPS:
        lines.append(f'      <a class="sidebar-group" href="{page}">{title}</a>')   # opens its page at the top
        for anchor, text in sections:
            lines.append(f'      <a href="{page}#{anchor}">{text}</a>')
    lines.append('      <div class="sidebar-group">Reference sheets</div>')
    for page, title in SHEETS:
        lines.append(f'      <a href="../special/reference.html#sheet={page}">{title}</a>')   # on the right (site.js)
    lines.append('    </aside>')
    return '\n'.join(lines)


def with_bar_and_index(text: str, up: str, active: str, current: str = None) -> str:
    text = re.sub(r'<nav class="tabs">.*?</nav>', lambda _: bar(up, active), text, count=1, flags=re.S)
    if current is not None:
        text = re.sub(r'<aside class="sidebar">.*?</aside>', lambda _: index(current), text, count=1, flags=re.S)
    return text


def with_sheet_bar(text: str) -> str:
    text = re.sub(r'<!-- fusion-sheet-bar.*?<!-- /fusion-sheet-bar -->\n?', '', text, flags=re.S)
    return re.sub(r'(<body[^>]*>\n?)', lambda m: m.group(1) + SHEET_BAR + '\n', text, count=1)


REFERENCE_BODY = '''
      <h1 id="about">Reference Sheets</h1>
      <p class="lead">Pages to look things up in: how Fusion's big ideas work, and reference cards made for one
        topic each. A heading on the left opens its page; a sheet opens here, on the right.</p>

      <h2 id="ownership">Ownership</h2>
      <p>One owner, one writer: how a value moves, how it is lent to a function, what <code>readonly</code> means,
        and the <code>strict</code> / <code>relaxed</code> settings. Built - every rule checked by the compiler.
        <a href="ownership.html">Read it</a></p>

      <h2 id="services">Services <span class="tag">designed</span></h2>
      <p>Shared state without locks: the problem with many threads changing one value, what a service is, how it is
        used, and the three ways one runs. Designed - built with Task 42.
        <a href="services.html">Read it</a></p>

      <h2 id="events">Events <span class="tag">built</span></h2>
      <p>A class says "something happened": other code signs up a function with <code>+=</code>, and the class calls
        each one when it fires the event. A complete example, step by step. Built - Task 68.4.
        <a href="events.html">Read it</a></p>

      <h2 id="hidl">HIDL <span class="tag">idea</span></h2>
      <p>Hardware described in Fusion - registers as typed properties, testbenches in the style of Maia. An idea for
        Task 41. <a href="hidl.html">Read it</a></p>

      <h2 id="cross-compiler">Cross Compiler <span class="tag">idea</span></h2>
      <p>Other languages run through Fusion, each a language module (<code>Lang.Python.Fusion</code>). An idea for
        Task 49. <a href="cross-compiler.html">Read it</a></p>

      <h2 id="sheets">Reference sheets</h2>
      <div class="features">
        <div class="feature"><h3><a href="#sheet=ArrayCube.html">Array Cube</a></h3>
          <p>An array of 3 dimensions drawn as a cube - type a part (<code>cube[1]</code>,
            <code>cube[][2][1]</code>) and see which slots it reaches, and the flat block behind it.</p></div>
        <div class="feature"><h3><a href="#sheet=DataStructures.html">Data Structures</a></h3>
          <p>Every way of keeping many values - which Fusion has, which are coming, and how other languages offer
            them.</p></div>
        <div class="feature"><h3><a href="#sheet=fusion.ebnf.html">Fusion grammar (EBNF)</a></h3>
          <p>The whole grammar, one card per rule - its task, its status in colour, its comment. Written from
            <code>files/fusion.ebnf</code> by <code>tools/ebnf_html.py</code>.</p></div>
        <div class="feature"><h3><a href="#sheet=FusionTypes.html">Fusion Types</a></h3>
          <p>Every type: its default value, range, size and status, as the compiler stores it - and the core types:
            how each is built under the hood.</p></div>
        <div class="feature"><h3><a href="#sheet=Library.html">Fusion Library</a></h3>
          <p>Fusion's own library modules and their classes - <code>Fusion.Currency</code> and the ones to come.
            Written from <code>src/stdlib/</code> by <code>tools/library_doc.py</code>.</p></div>
      </div>

      <div class="note">More reference cards are coming (FEATURES L15.4) - each one a page in this folder, listed
        here and in the index on the left.</div>
'''


def reference_page() -> str:
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Reference Sheets - Fusion</title>
  <link rel="stylesheet" href="../site.css">
  <link rel="stylesheet" href="../fusion-code.css">
  <script src="../site.js" defer></script>
</head>
<body>

  <!-- Written by tools/site_reference.py - not by hand -->
  <header class="topbar">
    <a class="brand" href="../index.html">&#127959;&#65039; Fusion</a>
    {bar('../', 'reference')}
  </header>

  <div class="layout">

    {index('reference')}

    <main class="content">{REFERENCE_BODY}    </main>

  </div>

  <footer class="footer">Fusion - the site (the plan: main.md)</footer>

</body>
</html>
'''


def written() -> dict:
    """Every page this tool writes: path -> its text."""
    out = {}

    def read(name):
        return (SITE / name).read_text(encoding='utf-8')
    out[SITE / 'index.html'] = with_bar_and_index(read('index.html'), '', 'home')
    for name, key in (('ownership', 'ownership'), ('services', 'services'), ('events', 'events'), ('hidl', 'hidl'),
                      ('cross-compiler', 'cross-compiler')):
        path = f'special/{name}.html'
        out[SITE / path] = with_bar_and_index(read(path), '../', 'reference', key)
    out[SITE / 'special' / 'reference.html'] = reference_page()
    for sheet in HAND_SHEETS:
        out[SITE / 'special' / sheet] = with_sheet_bar(read(f'special/{sheet}'))
    return out


def main(argv) -> int:
    pages = written()
    stale = [p.name for p, text in pages.items() if p.read_text(encoding='utf-8') != text]
    if '--check' in argv:
        if stale:
            print(f'{len(stale)} page(s) out of date - fix: python tools/site_reference.py ({", ".join(stale)})')
            return 1
        print('the hand-written pages are in step')
        return 0
    for path, text in pages.items():
        path.write_text(text, encoding='utf-8', newline='\n')
    print(f'wrote {len(stale)} page(s)')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
