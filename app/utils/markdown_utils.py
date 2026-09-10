"""Markdown rendering utility."""

import markdown as md
import nh3
from pygments.formatters import HtmlFormatter


def render_markdown(text: str) -> str:
    """Render Markdown text to HTML with syntax highlighting, then sanitize.

    nh3（bleach 的 Rust 维护后继）做白名单清理，防止存储型 XSS：
    Markdown 允许内嵌原始 HTML，未经清理的 content_html 直接下发给前端渲染
    会让 <script>/<img onerror> 等注入生效。
    """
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
    return nh3.clean(
        html,
        # 允许 Pygments 高亮产出的结构，其余按 nh3 默认白名单
        attributes={
            "span": {"class"},
            "div": {"class"},
            "pre": {"class"},
            "code": {"class"},
            "a": {"href", "title", "class"},
            "img": {"src", "alt", "title", "width", "height"},
        },
    )


def get_code_highlight_css() -> str:
    """Get the CSS for code highlighting."""
    return HtmlFormatter().get_style_defs(".highlight")
