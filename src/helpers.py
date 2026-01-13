from textnode import TextNode, TextType
from leafnode import LeafNode

import re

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
        if not old_node.text_type == TextType.TEXT:
            new_nodes.append(old_node)
            continue
        
        split = old_node.text.split(delimiter)
        if len(split) == 1:
            new_nodes.append(old_node)
        elif len(split) == 3:         
            new_nodes.append(TextNode(text=split[0], text_type=TextType.TEXT))
            new_nodes.append(TextNode(text=split[1], text_type=text_type))
            new_nodes.append(TextNode(text=split[2], text_type=TextType.TEXT))
        elif len(split) % 2 == 0:
            raise Exception("Invalid markdown syntax")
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