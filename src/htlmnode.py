from typing import Self, override


class HtmlNode(object):
    tag: str | None
    value: str | None
    children: list[Self] | None
    props: dict[str, str] | None

    def __init__(
        self,
        tag: str | None = None,
        value: str | None = None,
        children: list[Self] | None = None,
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
        return acc

    @override
    def __repr__(self) -> str:
        return f"(\ntag={self.tag}\nvalue={self.value}\nchildren={self.children}\nprops={self.props}\n)"
