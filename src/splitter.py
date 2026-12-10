import re

from textnode import TextNode, TextType


def split_nodes_delimiter(
    old_nodes: list[TextNode], delimiter: str, text_type: TextType
) -> list[TextNode]:

    new_nodes: list[TextNode] = []
    for node in old_nodes:
        if node.text_type is not TextType.PLAIN_TEXT:
            new_nodes.append(node)
            continue
        if node.text.count(delimiter) % 2 != 0:
            raise Exception("delimiters are odd, this mean that a delimiter is missing")
        splitted_text = node.text.split(delimiter)
        acc: list[TextNode] = []
        for idx, t in enumerate(splitted_text):
            if len(t) == 0:
                continue
            if idx % 2 == 0:
                nn = TextNode(t, TextType.PLAIN_TEXT)
                acc.append(nn)
            else:
                nn = TextNode(t, text_type)
                acc.append(nn)
        new_nodes.extend(acc)

    return new_nodes


def extract_markdown_images(text: str) -> list[tuple[str, str]]:
    return re.findall(r"!\[([^\[\]]*)\]\(([^\(\)]*)\)", text)


def extract_markdown_links(text: str) -> list[tuple[str, str]]:
    return re.findall(r"(?<!!)\[([^\[\]]*)\]\(([^\(\)]*)\)", text)


def tuple_to_image_link_textNode(t: tuple[str, str]) -> TextNode:
    return TextNode(t[0], TextType.IMAGE_LINK_TEXT, t[1])


def tuple_to_link_textNode(t: tuple[str, str]) -> TextNode:
    return TextNode(t[0], TextType.LINK_TEXT, t[1])


def split_nodes_image(old_nodes: list[TextNode]) -> list[TextNode]:
    acc: list[TextNode] = []
    for node in old_nodes:
        extracted = extract_markdown_images(node.text)
        if len(extracted) == 0:
            acc.append(TextNode(node.text, node.text_type, node.url))
        else:
            for el in extracted:
                if len(node.text.strip()) > 0:
                    sections = node.text.split(f"![{el[0]}]({el[1]})", 1)
                    acc.append(TextNode(sections[0], node.text_type, node.url))
                    acc.append(tuple_to_image_link_textNode(el))
                    node.text = sections[1]
            if len(node.text.strip()) > 0:
                acc.append(TextNode(node.text, node.text_type, node.url))
    return acc


def split_nodes_link(old_nodes: list[TextNode]) -> list[TextNode]:
    acc: list[TextNode] = []
    for node in old_nodes:
        extracted = extract_markdown_links(node.text)
        if len(extracted) == 0:
            acc.append(TextNode(node.text, node.text_type, node.url))
        else:
            for el in extracted:
                if len(node.text.strip()) > 0:
                    sections = node.text.split(f"[{el[0]}]({el[1]})", 1)
                    acc.append(TextNode(sections[0], node.text_type, node.url))
                    acc.append(tuple_to_link_textNode(el))
                    node.text = sections[1]
            if len(node.text.strip()) > 0:
                acc.append(TextNode(node.text, node.text_type, node.url))
    return acc


def text_to_textnodes(text: str) -> list[TextNode]:
    acc = split_nodes_link([TextNode(text, TextType.PLAIN_TEXT)])
    acc = split_nodes_image(acc)
    acc = split_nodes_delimiter(acc, "**", TextType.BOLD_TEXT)
    acc = split_nodes_delimiter(acc, "`", TextType.CODE_TEXT)
    acc = split_nodes_delimiter(acc, "_", TextType.ITALIC_TEXT)
    return acc


def markdown_to_blocks(markdown: str) -> list[str]:
    out: list[str] = []
    blocks = markdown.split("\n\n")
    for block in blocks:
        stripped = block.strip()
        if len(stripped) > 0:
            out.append(stripped)
    return out
