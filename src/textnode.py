from enum import Enum
from typing import override

from htlmnode import HtmlNode, LeafNode, ParentNode


class TextType(Enum):
    PLAIN_TEXT = "plain"
    BOLD_TEXT = "bold"
    ITALIC_TEXT = "italic"
    CODE_TEXT = "code"
    LINK_TEXT = "link"
    IMAGE_LINK_TEXT = "image"


class TextNode:
    text: str
    text_type: TextType
    url: str | None = None

    def __init__(self, text: str, text_type: TextType, url: str | None = None):
        self.text = text
        self.text_type = text_type
        self.url = url

    @override
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, TextNode):
            return NotImplemented
        et = self.text == other.text
        ett = self.text_type == other.text_type
        eu = self.url == other.url
        return et and ett and eu

    @override
    def __repr__(self) -> str:
        return f"TextNode({self.text}, {self.text_type.value}, {self.url})"


def text_node_to_html_node(text_node: TextNode) -> HtmlNode:
    match text_node.text_type:
        case TextType.PLAIN_TEXT:
            return LeafNode(None, text_node.text.replace("\n", " "))
        case TextType.BOLD_TEXT:
            return LeafNode("b", text_node.text)
        case TextType.ITALIC_TEXT:
            return LeafNode("i", text_node.text)
        case TextType.CODE_TEXT:
            return LeafNode("code", text_node.text)
        case TextType.LINK_TEXT:
            if text_node.url is None:
                raise ValueError("href in <a> cannot be None")
            return LeafNode("a", text_node.text, {"href": text_node.url})
        case TextType.IMAGE_LINK_TEXT:
            if text_node.url is None:
                raise ValueError("url in <img> cannot be None")
            return LeafNode("img", "", {"src": text_node.url, "alt": text_node.text})
        case _:
            raise TypeError("unrecognized type")


def wrap_in_li(nodes: list[HtmlNode]) -> list[HtmlNode]:
    acc: list[HtmlNode] = []
    for node in nodes:
        acc.append(ParentNode("li", [node], None))
    return acc
