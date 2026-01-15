from htmlnode import HTMLNode

class ParentNode(HTMLNode):
    def __init__(self, tag: str, children: list, props: dict = None):
        super().__init__(tag=tag, value=None, children=children, props=props)

    def to_html(self) -> str:
        if self.tag == None:
            raise ValueError("ParentNode must have a tag.")
        if self.children == None or len(self.children) == 0:
            raise ValueError(f"ParentNode {self.tag} must have children. Current children: {self.children}")
        
        return f"<{self.tag}>{"".join([child.to_html() for child in self.children])}</{self.tag}>"
        
        
    def __repr__(self):
        return f"ParentNode({self.tag}, {self.children}, {self.props})"