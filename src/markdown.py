from blocks import BlockType, block_to_block_type, markdown_to_blocks
from html_node import HTMLNode, ParentNode
from text_node import TextNode, TextType, text_node_to_html_node, text_to_textnodes


def markdown_to_html_node(markdown: str) -> HTMLNode:
    blocks = markdown_to_blocks(markdown)
    children: list[HTMLNode] = []
    for block in blocks:
        html_node = block_to_html_node(block)
        children.append(html_node)
    return ParentNode("div", children)


def block_to_html_node(block: str) -> HTMLNode:
    block_type = block_to_block_type(block)
    match block_type:
        case BlockType.PARAGRAPH:
            return paragraph_to_html_node(block)
        case BlockType.HEADING:
            return heading_to_html_node(block)
        case BlockType.CODE:
            return code_to_html_node(block)
        case BlockType.QUOTE:
            return quote_to_html_node(block)
        case BlockType.ORDERED_LIST:
            return ol_to_html_node(block)
        case BlockType.UNORDERED_LIST:
            return ul_to_html_node(block)


def text_to_children(text: str) -> list[HTMLNode]:
    text_nodes = text_to_textnodes(text)
    children: list[HTMLNode] = []
    for node in text_nodes:
        html_node = text_node_to_html_node(node)
        children.append(html_node)
    return children


def paragraph_to_html_node(block: str) -> HTMLNode:
    lines = block.split("\n")
    paragraph = " ".join(lines)
    children = text_to_children(paragraph)
    return ParentNode("p", children)


def heading_to_html_node(block: str) -> HTMLNode:
    h = 0
    for c in block:
        if c == "#":
            h += 1
        else:
            break
    if h + 1 >= len(block):
        raise ValueError(f"Invalid heading level: {h}")
    text = block[h + 1 :]
    children = text_to_children(text)

    return ParentNode(f"h{h}", children)


def code_to_html_node(block: str) -> HTMLNode:
    if block.startswith("```") and block.endswith("```"):
        text = block[4:-3]  # cutting the first ```+" " and the last ```
        raw_text_node = TextNode(text, TextType.PLAIN)
        child = text_node_to_html_node(raw_text_node)
        code = ParentNode("code", [child])
        return ParentNode("pre", [code])
    raise ValueError("Invalid code block")


def ol_to_html_node(block: str) -> HTMLNode:
    lis: list[HTMLNode] = []
    items = block.split("\n")  # each item is a li
    for item in items:
        parts = item.split(". ", 1)
        text = parts[1]  # parts[0] e' il numero, parts[1] il testo attuale
        children = text_to_children(text)
        lis.append(ParentNode("li", children))
    return ParentNode("ol", lis)


def ul_to_html_node(block: str) -> HTMLNode:
    lis: list[HTMLNode] = []
    items = block.split("\n")
    for item in items:
        text = item[2:]  # removin the "- " prefix
        children = text_to_children(text)
        lis.append(ParentNode("li", children))
    return ParentNode("ul", lis)


def quote_to_html_node(block: str) -> HTMLNode:
    new_lines: list[str] = []
    lines = block.split("\n")
    for line in lines:
        if not line.startswith(">"):
            raise ValueError("invalid quote block")
        new_lines.append(line.lstrip(">").strip())
    content = " ".join(new_lines)
    children = text_to_children(content)
    return ParentNode("blockquote", children)


def extract_title(markdown: str) -> str:
    lines = markdown.split("\n")
    for line in lines:
        if line.startswith("# "):
            return line[2:]
    raise ValueError("Missing H1 header")
