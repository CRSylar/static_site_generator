import unittest
from typing import override


class HtmlNode:
    tag: str | None
    value: str | None
    children: list[HtmlNode] | None
    props: dict[str, str] | None

    def __init__(
        self,
        tag: str | None = None,
        value: str | None = None,
        children: list[HtmlNode] | None = None,
        props: dict[str, str] | None = None,
    ):
        self.tag = tag
        self.value = value
        self.children = children
        self.props = props

    def to_html(self) -> str:
        raise NotImplementedError

    def props_to_html(self) -> str:
        if self.props is None or len(self.props) == 0:
            return ""
        acc = ""
        for k, v in self.props.items():
            acc += f'{k}="{v}" '
        acc = acc.removesuffix(" ")
        return acc

    @override
    def __repr__(self) -> str:
        return f"(\ntag={self.tag}\nvalue={self.value}\nchildren={self.children}\nprops={self.props}\n)"


class LeafNode(HtmlNode):
    def __init__(
        self, tag: str | None, value: str, props: dict[str, str] | None = None
    ):
        super().__init__(tag, value, None, props)

    @override
    def to_html(self) -> str:
        if self.value is None:
            raise ValueError
        if self.tag is None:
            return self.value

        tag_with_prop = self.tag
        if self.props is not None and len(self.props) > 0:
            tag_with_prop += f" {self.props_to_html()}"
        return f"<{tag_with_prop}>{self.value}</{self.tag}>"

    @override
    def __repr__(self) -> str:
        return f"(\ntag={self.tag}\nvalue={self.value}\nprops={self.props}\n)"


class ParentNode(HtmlNode):
    def __init__(
        self,
        tag: str,
        children: list[HtmlNode],
        props: dict[str, str] | None = None,
    ):
        super().__init__(tag, None, children, props)

    @override
    def to_html(self) -> str:
        if self.tag is None:
            raise ValueError("tag is mandatory for a parent node")
        if self.children is None or len(self.children) == 0:
            raise ValueError("children(s) are mandatory for a parent node")
        tag_with_prop = self.tag
        if self.props is not None and len(self.props) > 0:
            tag_with_prop += f" {self.props_to_html()}"
        acc = ""
        for ch in self.children:
            acc += ch.to_html()
        return f"<{tag_with_prop}>{acc}</{self.tag}>"


if __name__ == "__main__":
    _ = unittest.main()
