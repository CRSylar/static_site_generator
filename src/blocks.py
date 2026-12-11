from enum import Enum


class BlockType(Enum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"


def markdown_to_blocks(markdown: str) -> list[str]:
    accumulator: list[str] = []
    markdown = markdown.replace("\r\n", "\n")
    blocks = markdown.split("\n\n")
    for block in blocks:
        stripped = block.strip()
        if stripped:
            accumulator.append(stripped)
    return accumulator


def block_to_block_type(block: str) -> BlockType:
    lines = block.split("\n")
    if block.startswith(("#", "##", "###", "####", "#####", "######")):
        return BlockType.HEADING
    if len(lines) > 1 and block.startswith("```") and block.endswith("```"):
        return BlockType.CODE
    if all(bool(line.startswith(">")) for line in lines):
        return BlockType.QUOTE
    if all(bool(line.startswith("- ")) for line in lines):
        return BlockType.UNORDERED_LIST
    if block.startswith("1. "):
        i = 1
        for line in lines:
            if not line.startswith(f"{i}. "):
                return BlockType.PARAGRAPH
            i += 1
        return BlockType.ORDERED_LIST
    return BlockType.PARAGRAPH
