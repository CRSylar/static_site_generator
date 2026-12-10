from block import block_to_block_type, block_to_htlm
from htlmnode import HtmlNode, ParentNode
from splitter import markdown_to_blocks


def markdown_to_html_node(markdown: str) -> ParentNode:
    acc: list[HtmlNode] = []
    blocks = markdown_to_blocks(markdown)
    for block in blocks:
        block_type = block_to_block_type(block)
        node = block_to_htlm(block, block_type)
        acc.append(node)

    return ParentNode("div", acc, None)
