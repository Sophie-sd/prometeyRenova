"""Санітизація HTML-контенту статей блогу (TinyMCE)."""
import bleach
from bleach.css_sanitizer import CSSSanitizer

ALLOWED_TAGS = [
    'p', 'h1', 'h2', 'h3', 'strong', 'em', 'u', 'span', 'ul', 'ol', 'li',
    'a', 'br', 'blockquote',
    'table', 'thead', 'tbody', 'tr', 'th', 'td', 'caption',
]

TITLE_ALLOWED_TAGS = ['strong', 'em', 'u', 'span', 'br']

_LINK_ATTRIBUTES = frozenset({'href', 'title', 'rel', 'target'})


def _anchor_attribute(tag, name, value):
    """`class` on links is allowed only for the article CTA button."""
    if name == 'class':
        return value == 'article-cta'
    return name in _LINK_ATTRIBUTES


ALLOWED_ATTRIBUTES = {
    'a': _anchor_attribute,
    'th': ['scope'],
    'span': ['style'],
    'p': ['style'],
    'h1': ['style'],
    'h2': ['style'],
    'h3': ['style'],
}

_CSS_SANITIZER = CSSSanitizer(
    allowed_css_properties=[
        'color',
        'background-color',
        'font-family',
        'font-size',
        'text-decoration',
    ],
)


def sanitize_blog_html(content: str) -> str:
    """Очищає HTML від небезпечних тегів і стилів."""
    if not content:
        return ''
    return bleach.clean(
        content,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        css_sanitizer=_CSS_SANITIZER,
        strip=True,
    )


def sanitize_blog_title(content: str) -> str:
    """Інлайн-розмітка для заголовка (без блоків)."""
    if not content:
        return ''
    return bleach.clean(
        content,
        tags=TITLE_ALLOWED_TAGS,
        attributes={'span': ['style']},
        css_sanitizer=_CSS_SANITIZER,
        strip=True,
    )


def content_looks_like_html(content: str) -> bool:
    """Чи схожий контент на HTML з редактора."""
    stripped = (content or '').strip()
    return '<' in stripped and '>' in stripped
