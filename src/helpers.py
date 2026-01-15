from textnode import TextNode, TextType
from leafnode import LeafNode
from parentnode import ParentNode

import re
from enum import Enum

class BlockType(Enum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"

def extract_title(markdown: str) -> str:
    lines = markdown.splitlines()
    for line in lines:
        if line.startswith("# "):
            return line.replace("# ", "").strip()
    else:
        raise Exception("No h1 header found")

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
    #md_block = md_block.replace("\n", " ") # Remove newlines
    md_block = md_block.replace(">", "").strip() # Remove quote tag
    children = text_to_children(md_block)
    return ParentNode("blockquote", children)

def handle_unordered_list(md_block: str) -> ParentNode:
    parent = ParentNode("ul", children=[])
    for line in md_block.split("- "):
        if line == "":
            continue
        line_children = text_to_children(line.strip())
        line_parent = ParentNode("li", children=line_children)
        parent.children.append(line_parent)
    return parent

def handle_ordered_list(md_block: str) -> ParentNode:
    parent = ParentNode("ol", children=[])
    for line in md_block.split("\n"):
        if line == "":
            continue
        line_children = text_to_children(line[3:])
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

def block_to_blocktype(markdown_block: str) -> BlockType:
    # Check for Heading matching
    if re.match(r'^#{1,6}\s', markdown_block):
        return BlockType.HEADING
    # Check for Code matching
    if re.match(r'^`{3}\n(.|\n)*`{3}$', markdown_block):
        return BlockType.CODE
    
    lines = markdown_block.split("\n")
    # Check for Quote matching
    if all([x.startswith(">") for x in lines]):
        return BlockType.QUOTE
    # Check for unordered list matching
    if all([x.startswith("- ") for x in lines]):
        return BlockType.UNORDERED_LIST
    
    current_num = 1
    # Check for ordered list matching
    for line in lines:
        if line.startswith(f"{current_num}. "):
            current_num += 1
        else:
            break
    else:
        return BlockType.ORDERED_LIST
    
    # If nothing above matches just return paragraph
    return BlockType.PARAGRAPH


def markdown_to_blocks(markdown: str) -> list[str]:
    block_list = []
    splits = markdown.split("\n\n")

    for split in splits:
        split = split.strip()
        lines = split.split("\n")
        lines = [x.strip() for x in lines]
        split = "\n".join(lines)
        if split != "":
            block_list.append(split)
    return block_list


def text_to_textnodes(text) -> list[TextNode]:
    nodes = [TextNode(text=text, text_type=TextType.TEXT)]
    nodes = split_nodes_delimiter(nodes, '**', TextType.BOLD)
    nodes = split_nodes_delimiter(nodes, '_', TextType.ITALIC)
    nodes = split_nodes_delimiter(nodes, '`', TextType.CODE)
    nodes = split_nodes_image(nodes)
    nodes = split_nodes_link(nodes)
    return nodes


def split_nodes_image(old_nodes) -> list[TextNode]:
    new_nodes = []
    for old_node in old_nodes:
        if not old_node.text_type == TextType.TEXT:
            new_nodes.append(old_node)
            continue
        images = extract_markdown_images(old_node.text)
        if len(images) == 0:
            new_nodes.append(old_node)
            continue
        curr_text = old_node.text
        for image in images:
            image_alt = image[0]
            image_url = image[1]

            split = curr_text.split(f"![{image_alt}]({image_url})", maxsplit=1)
            if split[0] != "":
                new_nodes.append(TextNode(text=split[0], text_type=TextType.TEXT))
            new_nodes.append(TextNode(text=image_alt, text_type=TextType.IMAGE, url=image_url))
            if len(split) > 1:
                curr_text = split[1]
        if len(curr_text) > 0:
            new_nodes.append(TextNode(text=curr_text, text_type=TextType.TEXT)) 
    return new_nodes


def split_nodes_link(old_nodes) -> list[TextNode]:
    new_nodes = []
    for old_node in old_nodes:
        if not old_node.text_type == TextType.TEXT:
            new_nodes.append(old_node)
            continue
        links = extract_markdown_links(old_node.text)
        if len(links) == 0:
            new_nodes.append(old_node)
            continue
        curr_text = old_node.text
        for link in links:
            link_alt = link[0]
            link_url = link[1]

            split = curr_text.split(f"[{link_alt}]({link_url})", maxsplit=1)
            if split[0] != "":
                new_nodes.append(TextNode(text=split[0], text_type=TextType.TEXT))
            new_nodes.append(TextNode(text=link_alt, text_type=TextType.LINK, url=link_url))
            if len(split) > 1:
                curr_text = split[1]        
    return new_nodes

def extract_markdown_images(text: str) -> list[tuple]:
    image_pattern = r"(!\[.*?\))"
    alt_text_pattern = r"\[(.*?)\]"
    url_pattern = r"\((.*?)\)"

    images = re.findall(image_pattern, text)
    tuples = []
    for image in images:
        alt_text = re.findall(alt_text_pattern, image)[0]
        url = re.findall(url_pattern, image)[0]

        tuples.append((alt_text, url))
    return tuples

def extract_markdown_links(text: str) -> list[tuple]:
    link_pattern = r"(\[.*?\))"
    alt_text_pattern = r"\[(.*?)\]"
    url_pattern = r"\((.*?)\)"

    links = re.findall(link_pattern, text)
    tuples = []
    for link in links:
        alt_text = re.findall(alt_text_pattern, link)[0]
        url = re.findall(url_pattern, link)[0]

        tuples.append((alt_text, url))
    return tuples


def split_nodes_delimiter(old_nodes, delimiter, text_type) -> list[TextNode]:
    new_nodes = []
    for old_node in old_nodes:
        if old_node.text_type != TextType.TEXT:
            new_nodes.append(old_node)
            continue
        split_nodes = []
        sections = old_node.text.split(delimiter)
        if len(sections) % 2 == 0:
            raise ValueError("invalid markdown, formatted section not closed")
        for i in range(len(sections)):
            if sections[i] == "":
                continue
            if i % 2 == 0:
                split_nodes.append(TextNode(sections[i], TextType.TEXT))
            else:
                split_nodes.append(TextNode(sections[i], text_type))
        new_nodes.extend(split_nodes)
    return new_nodes
        

def text_node_to_html_node(text_node: TextNode) -> LeafNode:
    match (text_node.text_type):
        case TextType.TEXT:
            return LeafNode(tag=None, value=text_node.text)
        case TextType.BOLD:
            return LeafNode(tag="b", value=text_node.text)
        case TextType.ITALIC:
            return LeafNode(tag="i", value=text_node.text)
        case TextType.CODE:
            return LeafNode(tag="code", value=text_node.text)
        case TextType.LINK:
            return LeafNode(tag="a", value=text_node.text, props={"href": text_node.url})
        case TextType.IMAGE:
            return LeafNode(tag="img", value="", props={"src": text_node.url, "alt": text_node.text})
        case _:
            raise Exception("Unknown TextType.")