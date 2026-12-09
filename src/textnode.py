from enum import Enum
from typing import override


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

    def __eg__(self, other: TextNode) -> bool:
        et = self.text == other.text
        ett = self.text_type == other.text_type
        eu = self.url == other.url
        return et and ett and eu

    @override
    def __repr__(self) -> str:
        return f"TextNode({self.text}, {self.text_type.value}, {self.url})"
