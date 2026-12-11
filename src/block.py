import re
from enum import Enum

from htlmnode import ParentNode
from splitter import text_to_textnodes
from textnode import TextNode, TextType, text_node_to_html_node, wrap_in_li


class BlockType(Enum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"


def block_to_block_type(markdown: str) -> BlockType:
    if markdown.startswith(("#", "##", "###", "####", "#####", "######")):
        return BlockType.HEADING
    if markdown.startswith("```\n") and markdown.endswith("```"):
        return BlockType.CODE
    if markdown.startswith(">"):
        return BlockType.QUOTE
    rows = markdown.split("\n")
    if all(r.startswith("-") for r in rows if len(r) > 0):
        return BlockType.UNORDERED_LIST
    if all(re.match(r"^\d+\.\s+", r.strip()) for r in rows if len(r) > 0):
        return BlockType.ORDERED_LIST
    return BlockType.PARAGRAPH


def block_to_htlm(block: str, block_type: BlockType) -> ParentNode:
    match block_type:
        case BlockType.PARAGRAPH:
            nodes = text_to_textnodes(block)
            htlm_nodes = [text_node_to_html_node(node) for node in nodes]
            return ParentNode("p", htlm_nodes, None)
        case BlockType.HEADING:
            nodes = text_to_textnodes(block.replace("#", "").strip())
            htlm_nodes = [text_node_to_html_node(node) for node in nodes]
            h = block.count("#", 0, 6)
            return ParentNode(f"h{h}", htlm_nodes, None)
        case BlockType.CODE:
            textNode = TextNode(
                block.removeprefix("```\n").removesuffix("```"),
                TextType.CODE_TEXT,
                None,
            )
            html_node = text_node_to_html_node(textNode)
            return ParentNode("pre", [html_node], None)
        case BlockType.QUOTE:
            nodes = text_to_textnodes(block)
            htlm_nodes = [text_node_to_html_node(node) for node in nodes]
            return ParentNode("blockquote", htlm_nodes, None)
        case BlockType.UNORDERED_LIST:
            nodes = text_to_textnodes(block.removeprefix("-").strip())
            htlm_nodes = [
                text_node_to_html_node(node) for node in nodes if len(node.text) > 0
            ]
            return ParentNode("ul", wrap_in_li(htlm_nodes), None)
        case BlockType.ORDERED_LIST:
            nodes = text_to_textnodes(block)
            htlm_nodes = [text_node_to_html_node(node) for node in nodes]
            return ParentNode("ol", wrap_in_li(htlm_nodes), None)
