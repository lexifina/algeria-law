"""Writes the Charter of the United Nations, as the United Nations publishes it, into a law repository as a
reference text, and optionally commits it.

    python -X utf8 tools/constitution/un_charter.py --lang fr [--src DIR] [--named-by "Arts 33, 100"] [--commit SLUG]

What it does
1. Reads https://www.un.org/<lang>/about-us/un-charter/full-text (lang: en, fr, es, ar, ru, zh), or the saved copy
   DIR/uncharter_<lang>.html.
2. Writes international/charter-of-the-united-nations/: the introductory note (introduction.md), the preamble
   (preamble.md), one file per chapter heading (chapter-NN.md, with any section headings of the chapter as
   chapter-NN-section-NN.md) and one file per article (art-NNN.md). List items are numbered as the page displays
   them (1. 2. ... or a. b. ...). README.md names the instrument, the source and the reading order.
3. Checks that the files, read in the reading order, equal the page's text blocks after whitespace normalisation,
   and prints "N/N match" (one per file) and the article count (111 expected).
4. --commit SLUG: one commit. Author: the United Nations Conference on International Organization, dated
   1970-01-01 noon (the Charter entered into force on 1945-10-24; dates before 1970 are clamped, the true date is in
   the trailer); committer Lexifina <SLUG-law@lexifina.com>, dated now. Kind: reference.
"""
from __future__ import annotations

import argparse
import html
import os
import re
import subprocess
import sys
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FOLDER = ROOT / 'international' / 'charter-of-the-united-nations'
NAMES = {'en': 'Charter of the United Nations', 'fr': 'Charte des Nations Unies', 'es': 'Carta de las Naciones Unidas',
         'ar': 'ميثاق الأمم المتحدة', 'ru': 'Устав Организации Объединенных Наций', 'zh': '联合国宪章'}


def url(lang: str) -> str:
    return f'https://www.un.org/{lang}/about-us/un-charter/full-text'


class Blocks(HTMLParser):
    """Collects (tag, text) blocks for h2, h3, p and li, numbering list items as displayed."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks: list[tuple[str, str]] = []
        self.cur: list[str] | None = None
        self.tag = ''
        self.lists: list[list] = []  # [kind, counter]
        self.depth = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'ol':
            kind = 'a' if 'lower-latin' in (a.get('class') or '') or a.get('type') == 'a' or \
                'lower-alpha' in (a.get('style') or '') else '1'
            self.lists.append([kind, int(a.get('start', '1')) - 1])
        elif tag == 'ul':
            self.lists.append(['-', 0])
        elif tag in ('h2', 'h3', 'h4', 'p', 'li'):
            if self.cur is not None and tag == 'li':  # nested list inside an item: flush the item's own text
                self.flush()
            self.tag, self.cur = tag, []
            if tag == 'li' and self.lists:
                l = self.lists[-1]
                l[1] += 1
                mark = '-' if l[0] == '-' else (f'{l[1]}.' if l[0] == '1' else f'{chr(96 + l[1])}.')
                self.cur.append(mark + ' ')
        elif tag == 'br' and self.cur is not None:
            self.cur.append(' ')

    def flush(self):
        text = re.sub(r'\s+', ' ', ''.join(self.cur or [])).strip()
        if text and not re.fullmatch(r'(-|\d+\.|[a-z]\.)', text):
            self.blocks.append((self.tag, text))
        self.cur = None

    def handle_endtag(self, tag):
        if tag in ('ol', 'ul') and self.lists:
            self.lists.pop()
        elif tag in ('h2', 'h3', 'h4', 'p', 'li') and self.cur is not None:
            self.flush()

    def handle_data(self, data):
        if self.cur is not None:
            self.cur.append(data)


def blocks(page: str) -> list[tuple[str, str]]:
    a = page.index('<div class="col-md-10 col-sm-12">')
    b = page.index('<div id="sharing_widget"', a) if '<div id="sharing_widget"' in page else len(page)
    p = Blocks()
    p.feed(page[a:b])
    return p.blocks


ART = re.compile(r'^(Article|Artículo|Статья|المادة|第)\s*(\d+)')


def split(bl: list[tuple[str, str]]) -> list[tuple[str, list[str]]]:
    """First h2: introductory note; second: preamble; later h2: chapters. h3 'Article N' starts an article; other
    h3 are preamble headings or chapter section headings."""
    units: list[tuple[str, list[str]]] = []
    h2, chapter, section = 0, 0, 0
    for tag, text in bl:
        m = ART.match(text) if tag in ('h3', 'h4') else None
        if tag == 'h2':
            h2 += 1
            if h2 == 1:
                units.append(('introduction', ['# ' + text]))
            elif h2 == 2:
                units.append(('preamble', ['# ' + text]))
            else:
                chapter, section = chapter + 1, 0
                units.append((f'chapter-{chapter:02d}', ['# ' + text]))
        elif m:
            units.append((f'art-{int(m.group(2)):03d}', ['# ' + text]))
        elif tag in ('h3', 'h4') and chapter:
            section += 1
            units.append((f'chapter-{chapter:02d}-section-{section:02d}', ['## ' + text]))
        elif tag in ('h3', 'h4'):
            units[-1][1].append('## ' + text)
        else:
            units[-1][1].append(text)
    return units


def write(lang: str, src: Path | None, named_by: str) -> int:
    if src is not None and (src / f'uncharter_{lang}.html').exists():
        page = (src / f'uncharter_{lang}.html').read_text(encoding='utf-8')
    else:
        req = urllib.request.Request(url(lang), headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=60) as r:
            page = r.read().decode('utf-8')
    bl = blocks(page)
    units = split(bl)
    FOLDER.mkdir(parents=True, exist_ok=True)
    for name, lines in units:
        (FOLDER / f'{name}.md').write_text('\n\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
    order = '\n'.join(f'{k + 1}. `{n}.md`' for k, (n, _) in enumerate(units))
    named = f' The constitution names it in {named_by}.' if named_by else ''
    (FOLDER / 'README.md').write_text(
        f'# {NAMES[lang]}\n\n'
        f'Reference text named by the constitution.{named} Signed at San Francisco on 26 June 1945 at the United '
        f'Nations Conference on International Organization; in force 24 October 1945; amended (Articles 23, 27, 61 '
        f'and 109) in force 1965, 1968 and 1973, as the introductory note records.\n\n'
        f'Text as published by the United Nations: {url(lang)}\n\n'
        f'Files, in reading order:\n\n{order}\n', encoding='utf-8', newline='\n')
    got = []
    ok = 0
    for name, lines in units:
        text = (FOLDER / f'{name}.md').read_text(encoding='utf-8').strip('\n').split('\n\n')
        file_blocks = [re.sub(r'^#+ ', '', t) for t in text]
        if file_blocks == [re.sub(r'^#+ ', '', l) for l in lines]:
            ok += 1
        got.extend(file_blocks)
    want = [t for _, t in bl]
    arts = sorted(int(n[4:]) for n, _ in units if n.startswith('art-'))
    print(f'files: {ok}/{len(units)} match; blocks {len(got)}/{len(want)} equal: {got == want}; '
          f'articles {len(arts)} (1..{arts[-1] if arts else 0}, contiguous: {arts == list(range(1, len(arts) + 1))})')
    return 0 if ok == len(units) and got == want and arts == list(range(1, 112)) else 1


def commit(slug: str, lang: str) -> None:
    env = dict(os.environ, GIT_AUTHOR_NAME='United Nations Conference on International Organization',
               GIT_AUTHOR_EMAIL='un-charter-1945@un.org.invalid', GIT_AUTHOR_DATE='1970-01-01T12:00:00+0000',
               GIT_COMMITTER_NAME='Lexifina', GIT_COMMITTER_EMAIL=f'{slug}-law@lexifina.com')
    env.pop('GIT_COMMITTER_DATE', None)
    msg = (f'{NAMES[lang]}: reference text\n\n'
           f'{NAMES[lang]}, as published by the United Nations, under international/ as a reference text named\n'
           f'by the constitution.\n\n'
           f'In-force: 1945-10-24\n'
           f'In-force-basis: entered into force on 24 October 1945; author date clamped to 1970-01-01\n'
           f'Source: {url(lang)}\n'
           f'Kind: reference\n')
    subprocess.run(['git', '-C', str(ROOT), 'add', '--sparse', '--', 'international/charter-of-the-united-nations',
                    'tools/constitution/un_charter.py'], check=True, env=env)
    subprocess.run(['git', '-C', str(ROOT), '-c', 'user.name=Lexifina', '-c', f'user.email={slug}-law@lexifina.com',
                    'commit', '-q', '-F', '-'], input=msg.encode('utf-8'), check=True, env=env)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--lang', required=True, choices=sorted(NAMES))
    ap.add_argument('--src', type=Path)
    ap.add_argument('--named-by', default='')
    ap.add_argument('--commit', metavar='SLUG')
    a = ap.parse_args()
    rc = write(a.lang, a.src, a.named_by)
    if rc == 0 and a.commit:
        commit(a.commit, a.lang)
    return rc


if __name__ == '__main__':
    sys.exit(main())
