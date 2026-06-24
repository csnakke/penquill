from markdown_it import MarkdownIt

# html=True so that raw HTML from TipTap (img tags, etc.) passes through unchanged
_md = MarkdownIt(options_update={"html": True})


def markdown_to_html(text: str) -> str:
    if not text:
        return ""
    return _md.render(text)
