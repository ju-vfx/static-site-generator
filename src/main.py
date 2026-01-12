from textnode import TextNode, TextType
from leafnode import LeafNode


def split_nodes_delimiter(old_nodes, delimiter, text_type) -> list:
    new_nodes = []
    for old_node in old_nodes:
        if not old_node.text_type == TextType.TEXT:
            new_nodes.append(old_node)
            continue
        
        split = old_node.text.split(delimiter)
        if len(split) == 3:         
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

def main():
    pass
    
if __name__ == "__main__":
    main()