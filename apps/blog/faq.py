"""FAQ pairs from the visible HTML of a blog article.

The questions are the ``<h3>`` blocks that follow the FAQ ``<h2>``.
The answer is the text of the following ``<p>``, ``<ul>`` and ``<ol>``
until the next heading. Tags are stripped and whitespace is collapsed,
so the JSON-LD matches the text a reader sees.
"""
from __future__ import annotations

import re
from html.parser import HTMLParser

_FAQ_H2 = frozenset({
    'часті питання',
    'частые вопросы',
    'frequently asked questions',
})
_CAPTURE = frozenset({'h2', 'h3', 'p', 'ul', 'ol'})
_ANSWER = frozenset({'p', 'ul', 'ol'})
# Space before a nested block so adjacent items are not glued («Бета» + «Гама»).
_BLOCK_BREAK = frozenset({'li', 'p', 'div', 'blockquote', 'tr', 'h2', 'h3'})
_WS = re.compile(r'\s+')


def _norm(text: str) -> str:
    return _WS.sub(' ', text or '').strip()


class _BlockParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks: list[tuple[str, str]] = []
        self._stack: list[str] = []
        self._capturing: str | None = None
        self._buf: list[str] = []

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        if self._capturing is not None and tag in _BLOCK_BREAK:
            self._buf.append(' ')
        if self._capturing is None and tag in _CAPTURE:
            self._capturing = tag
            self._buf = []
        self._stack.append(tag)

    def handle_endtag(self, tag):
        tag = tag.lower()
        if self._stack:
            for index in range(len(self._stack) - 1, -1, -1):
                if self._stack[index] == tag:
                    del self._stack[index:]
                    break
        if self._capturing == tag and tag not in self._stack:
            self.blocks.append((tag, _norm(''.join(self._buf))))
            self._capturing = None
            self._buf = []

    def handle_data(self, data):
        if self._capturing is not None:
            self._buf.append(data)


def extract_faq_pairs(html: str) -> list[dict[str, str]]:
    """Return ``{'q', 'a'}`` pairs from sanitized (visible) article HTML."""
    if not html or '<' not in html:
        return []
    parser = _BlockParser()
    parser.feed(html)
    parser.close()

    pairs: list[dict[str, str]] = []
    in_faq = False
    question = ''
    parts: list[str] = []

    def flush():
        nonlocal question, parts
        answer = _norm(' '.join(parts))
        if question and answer:
            pairs.append({'q': question, 'a': answer})
        question = ''
        parts = []

    for tag, text in parser.blocks:
        if tag == 'h2':
            flush()
            in_faq = _norm(text).casefold() in _FAQ_H2
            continue
        if not in_faq:
            continue
        if tag == 'h3':
            flush()
            question = text
            continue
        if tag in _ANSWER and question and text:
            parts.append(text)
    flush()
    return pairs
