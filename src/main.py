from helpers import *
from parentnode import ParentNode
import re


def text_to_children(text: str) -> list[LeafNode]:
    text_nodes = text_to_textnodes(text)
    children = []
    for text_node in text_nodes:
        children.append(text_node_to_html_node(text_node))
    return children

def handle_paragraph(md_block: str) -> ParentNode:
    md_block = md_block.replace("\n", " ") # Remove newlines
    children = text_to_children(md_block)
    return ParentNode("p", children)

def handle_heading(md_block: str) -> ParentNode:
    md_block = md_block.replace("\n", " ") # Remove newlines
    matches = re.findall(r'(#{1,6})', md_block)
    count = len(matches[0])
    md_block = md_block.replace(f"{'#' * count} ", "")
    children = text_to_children(md_block)
    return ParentNode(f"h{count}", children)

def handle_code(md_block: str) -> ParentNode:
    md_block = md_block.replace("```", "") # Remove quotes
    return ParentNode("pre", children=[LeafNode("code", md_block)])

def handle_quote(md_block: str) -> ParentNode:
    md_block = md_block.replace("\n", " ") # Remove newlines
    md_block = md_block.replace("> ", "") # Remove quote tag
    children = text_to_children(md_block)
    return ParentNode("blockquote", children)

def handle_unordered_list(md_block: str) -> ParentNode:
    parent = ParentNode("ul", children=[])
    for line in md_block.split("- "):
        if line == "":
            continue
        line_children = text_to_children(line)
        line_parent = ParentNode("li", children=line_children)
        parent.children.append(line_parent)
    return parent

def handle_ordered_list(md_block: str) -> ParentNode:
    parent = ParentNode("ol", children=[])
    for line in md_block.split("\n"):
        if line == "":
            continue
        line_children = text_to_children(line)
        line_parent = ParentNode("li", children=line_children)
        parent.children.append(line_parent)
    return parent

def block_node_to_html_node(md_block: str, block_type: BlockType) -> ParentNode:
    match block_type:
        case BlockType.PARAGRAPH:
            return handle_paragraph(md_block)
        case BlockType.HEADING:
            return handle_heading(md_block)
        case BlockType.CODE:
            return handle_code(md_block)
        case BlockType.QUOTE:
            return handle_quote(md_block)
        case BlockType.UNORDERED_LIST:
            return handle_unordered_list(md_block)
        case BlockType.ORDERED_LIST:
            return handle_ordered_list(md_block)


def markdown_to_html_node(markdown: str) -> ParentNode:    
    md_blocks = markdown_to_blocks(markdown)

    children = []

    for md_block in md_blocks:
        children.append(block_node_to_html_node(md_block, block_to_blocktype(md_block)))

    return ParentNode("div", children)


def main():
    md = """
1. This
2. is a list
"""

    #md = "### This is just a heading"
    node = markdown_to_html_node(md)
    html = node.to_html()

    print(html)

    #print((html == "<div><p>This is <b>bolded</b> paragraph text in a p tag here</p><p>This is another paragraph with <i>italic</i> text and <code>code</code> here</p></div>"))

if __name__ == "__main__":
    main()