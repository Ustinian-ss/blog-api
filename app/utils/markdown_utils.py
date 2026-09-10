"""Markdown rendering utility."""

import markdown as md
from pygments.formatters import HtmlFormatter


def render_markdown(text: str) -> str:
    """Render Markdown text to HTML with syntax highlighting."""
    if not text:
        return ""

    extensions = [
        "markdown.extensions.fenced_code",
        "markdown.extensions.codehilite",
        "markdown.extensions.tables",
        "markdown.extensions.toc",
        "markdown.extensions.nl2br",
        "markdown.extensions.extra",
    ]
    extension_configs = {
        "markdown.extensions.codehilite": {
            "css_class": "highlight",
            "guess_lang": True,
            "use_pygments": True,
        },
    }
    html = md.markdown(text, extensions=extensions, extension_configs=extension_configs)
    return html


def get_code_highlight_css() -> str:
    """Get the CSS for code highlighting."""
    return HtmlFormatter().get_style_defs(".highlight")