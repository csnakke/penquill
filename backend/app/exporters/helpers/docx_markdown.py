"""
Convert Markdown text to python-docx RichText runs using markdown-it-py AST.
Used by docxtpl via RichText objects.
"""
from __future__ import annotations

from docxtpl import RichText
from markdown_it import MarkdownIt
from markdown_it.tree import SyntaxTreeNode

_md = MarkdownIt()


def _walk_node(node: SyntaxTreeNode, rt: RichText, bold: bool = False, italic: bool = False) -> None:
    """Recursively walk the AST and add runs to the RichText object."""
    if node.type == "text":
        rt.add(node.content, bold=bold, italic=italic)
    elif node.type == "softbreak" or node.type == "hardbreak":
        rt.add("\n")
    elif node.type == "code_inline":
        rt.add(node.content, bold=True)
    elif node.type == "strong":
        for child in node.children or []:
            _walk_node(child, rt, bold=True, italic=italic)
    elif node.type == "em":
        for child in node.children or []:
            _walk_node(child, rt, bold=bold, italic=True)
    elif node.type in ("inline", "paragraph", "bullet_list_item", "ordered_list_item"):
        for child in node.children or []:
            _walk_node(child, rt, bold=bold, italic=italic)
        if node.type == "paragraph":
            rt.add("\n")
    elif node.type in ("bullet_list", "ordered_list"):
        for child in node.children or []:
            rt.add("• ")
            _walk_node(child, rt, bold=bold, italic=italic)
    elif node.type == "link":
        # Render as underlined text with the URL
        for child in node.children or []:
            _walk_node(child, rt, bold=bold, italic=italic)
    elif node.type in ("fence", "code_block"):
        rt.add(node.content or "", bold=True)
    else:
        # Generic fallback: recurse into children
        for child in node.children or []:
            _walk_node(child, rt, bold=bold, italic=italic)


def markdown_to_docx_runs(text: str) -> RichText:
    """
    Parse Markdown text and return a docxtpl RichText object
    with appropriate formatting applied per AST node type.

    Args:
        text: Markdown string

    Returns:
        RichText instance ready for use in a docxtpl context
    """
    rt = RichText()
    if not text:
        return rt

    tokens = _md.parse(text)
    tree = SyntaxTreeNode(tokens)

    for child in tree.children:
        _walk_node(child, rt)

    return rt
