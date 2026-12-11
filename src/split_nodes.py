import re

from text_node import TextNode, TextType


def extract_markdown_links(text: str) -> list[tuple[str, str]]:
    # regular links
    return re.findall(r"(?<!!)\[([^\[\]]*)\]\(([^\(\)]*)\)", text)


def extract_markdown_images(text: str) -> list[tuple[str, str]]:
    # images
    return re.findall(r"!\[([^\[\]]*)\]\(([^\(\)]*)\)", text)


def split_nodes_delimiter(
    old_nodes: list[TextNode], delimiter: str, text_type: TextType
) -> list[TextNode]:
    new_nodes: list[TextNode] = []
    for old_node in old_nodes:
        if old_node.text_type is not TextType.PLAIN:
            new_nodes.append(old_node)
            continue
        if old_node.text.count(delimiter) % 2 != 0:
            raise ValueError("Cannot found matching closing deliter")
        splitted_nodes = old_node.text.split(delimiter)
        accumulator: list[TextNode] = []
        for idx, node in enumerate(splitted_nodes):
            if len(node) == 0:
                continue
            if idx % 2 == 0:
                accumulator.append(TextNode(node, old_node.text_type))
            else:
                accumulator.append(TextNode(node, text_type))

        new_nodes.extend(accumulator)
    return new_nodes


def split_nodes_image(old_nodes: list[TextNode]) -> list[TextNode]:
    new_nodes: list[TextNode] = []
    for old_node in old_nodes:
        if old_node.text_type is not TextType.PLAIN:
            new_nodes.append(old_node)
            continue
        old_text = old_node.text
        images = extract_markdown_images(old_text)
        if len(images) == 0:
            new_nodes.append(old_node)
            continue
        for image in images:
            sections = old_text.split(f"![{image[0]}]({image[1]})", 1)
            if len(sections) != 2:
                raise ValueError("invalid markdown, image section not closed")
            if sections[0] != "":
                new_nodes.append(TextNode(sections[0], TextType.PLAIN))
            new_nodes.append(
                TextNode(
                    image[0],
                    TextType.IMAGE,
                    image[1],
                )
            )
            old_text = sections[1]
        if old_text != "":
            new_nodes.append(TextNode(old_text, TextType.PLAIN))
    return new_nodes


def split_nodes_link(old_nodes: list[TextNode]) -> list[TextNode]:
    new_nodes: list[TextNode] = []
    for old_node in old_nodes:
        if old_node.text_type is not TextType.PLAIN:
            new_nodes.append(old_node)
            continue
        old_text = old_node.text
        links = extract_markdown_links(old_text)
        if len(links) == 0:
            new_nodes.append(old_node)
            continue
        for link in links:
            sections = old_text.split(f"[{link[0]}]({link[1]})", 1)
            if len(sections) != 2:
                raise ValueError("invalid markdown, link section not closed")
            if sections[0] != "":
                new_nodes.append(TextNode(sections[0], TextType.PLAIN))
            new_nodes.append(TextNode(link[0], TextType.LINK, link[1]))
            old_text = sections[1]
        if old_text != "":
            new_nodes.append(TextNode(old_text, TextType.PLAIN))
    return new_nodes
