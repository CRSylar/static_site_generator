import unittest

from blocks import (
    BlockType,
    block_to_block_type,
    markdown_to_blocks,
)


class TestBlocks(unittest.TestCase):
    def test_markdown_to_blocks(self):
        md = """
This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items
"""
        blocks = markdown_to_blocks(md)
        self.assertEqual(
            blocks,
            [
                "This is **bolded** paragraph",
                "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                "- This is a list\n- with items",
            ],
        )

    def test_empty_string(self):
        self.assertEqual(markdown_to_blocks(""), [])

    def test_whitespace_only(self):
        self.assertEqual(markdown_to_blocks("   "), [])
        self.assertEqual(markdown_to_blocks("\n"), [])
        self.assertEqual(markdown_to_blocks("\n\n"), [])

    def test_single_block(self):
        self.assertEqual(markdown_to_blocks("just one block"), ["just one block"])

    def test_single_block_is_stripped(self):
        self.assertEqual(markdown_to_blocks("  padded block  "), ["padded block"])

    def test_leading_and_trailing_newlines_are_removed(self):
        md = "\n\nfirst block\n\nsecond block\n\n"
        self.assertEqual(markdown_to_blocks(md), ["first block", "second block"])

    def test_extra_blank_lines_are_removed(self):
        md = "first block\n\n\n\nsecond block"
        self.assertEqual(markdown_to_blocks(md), ["first block", "second block"])

    def test_each_block_is_stripped(self):
        md = "  first  \n\n  second  "
        self.assertEqual(markdown_to_blocks(md), ["first", "second"])

    def test_single_newline_is_kept_inside_block(self):
        md = "line one\nline two"
        self.assertEqual(markdown_to_blocks(md), ["line one\nline two"])

    def test_internal_indentation_is_kept(self):
        md = "  - item one\n  - item two"
        self.assertEqual(markdown_to_blocks(md), ["- item one\n  - item two"])

    def test_tabs_are_stripped(self):
        self.assertEqual(markdown_to_blocks("\tblock\t"), ["block"])

    def test_many_blocks(self):
        md = "a\n\nb\n\nc\n\nd"
        self.assertEqual(markdown_to_blocks(md), ["a", "b", "c", "d"])

    def test_crlf_block_separator(self):
        md = "first block\r\n\r\nsecond block"
        self.assertEqual(markdown_to_blocks(md), ["first block", "second block"])


class TestBlockToBlockType(unittest.TestCase):
    def test_heading_levels(self):
        for block in (
            "# h1",
            "## h2",
            "### h3",
            "#### h4",
            "##### h5",
            "###### h6",
        ):
            with self.subTest(block=block):
                self.assertEqual(block_to_block_type(block), BlockType.HEADING)

    def test_heading_without_space(self):
        self.assertEqual(block_to_block_type("#Heading"), BlockType.HEADING)

    def test_heading_with_seven_hashes(self):
        self.assertEqual(block_to_block_type("####### h7"), BlockType.HEADING)

    def test_heading_hash_only(self):
        self.assertEqual(block_to_block_type("#"), BlockType.HEADING)

    def test_code_block(self):
        self.assertEqual(
            block_to_block_type("```\ncode\n```"), BlockType.CODE
        )

    def test_code_block_with_language(self):
        self.assertEqual(
            block_to_block_type("```python\nx = 1\n```"), BlockType.CODE
        )

    def test_empty_code_block(self):
        self.assertEqual(block_to_block_type("```\n```"), BlockType.CODE)

    def test_single_line_code_fence_is_paragraph(self):
        self.assertEqual(
            block_to_block_type("```code```"), BlockType.PARAGRAPH
        )

    def test_unclosed_code_block_is_paragraph(self):
        self.assertEqual(block_to_block_type("```\ncode"), BlockType.PARAGRAPH)

    def test_quote(self):
        self.assertEqual(block_to_block_type("> quote"), BlockType.QUOTE)

    def test_multiline_quote(self):
        self.assertEqual(
            block_to_block_type("> first\n> second"), BlockType.QUOTE
        )

    def test_quote_without_space(self):
        self.assertEqual(block_to_block_type(">quote"), BlockType.QUOTE)

    def test_quote_marker_only(self):
        self.assertEqual(block_to_block_type(">"), BlockType.QUOTE)

    def test_quote_with_plain_line_is_paragraph(self):
        self.assertEqual(
            block_to_block_type("> quote\nplain"), BlockType.PARAGRAPH
        )

    def test_unordered_list_single_item(self):
        self.assertEqual(block_to_block_type("- item"), BlockType.UNORDERED_LIST)

    def test_unordered_list_multiple_items(self):
        self.assertEqual(
            block_to_block_type("- one\n- two\n- three"),
            BlockType.UNORDERED_LIST,
        )

    def test_unordered_list_marker_only_is_paragraph(self):
        self.assertEqual(block_to_block_type("-"), BlockType.PARAGRAPH)

    def test_unordered_list_empty_item(self):
        self.assertEqual(block_to_block_type("- "), BlockType.UNORDERED_LIST)

    def test_mixed_list_markers_is_paragraph(self):
        self.assertEqual(
            block_to_block_type("- one\n* two"), BlockType.PARAGRAPH
        )

    def test_nested_list_line_is_paragraph(self):
        self.assertEqual(
            block_to_block_type("- one\n  - nested"), BlockType.PARAGRAPH
        )

    def test_ordered_list_single_item(self):
        self.assertEqual(block_to_block_type("1. item"), BlockType.ORDERED_LIST)

    def test_ordered_list_sequence(self):
        self.assertEqual(
            block_to_block_type("1. one\n2. two\n3. three"),
            BlockType.ORDERED_LIST,
        )

    def test_ordered_list_ten_items(self):
        block = "\n".join(f"{i}. item" for i in range(1, 11))
        self.assertEqual(block_to_block_type(block), BlockType.ORDERED_LIST)

    def test_ordered_list_skipped_number_is_paragraph(self):
        self.assertEqual(
            block_to_block_type("1. one\n3. three"), BlockType.PARAGRAPH
        )

    def test_ordered_list_not_starting_at_one_is_paragraph(self):
        self.assertEqual(block_to_block_type("2. two"), BlockType.PARAGRAPH)

    def test_ordered_list_restarted_number_is_paragraph(self):
        self.assertEqual(
            block_to_block_type("1. one\n1. one again"), BlockType.PARAGRAPH
        )

    def test_ordered_list_plain_line_is_paragraph(self):
        self.assertEqual(
            block_to_block_type("1. one\nplain"), BlockType.PARAGRAPH
        )

    def test_paragraph(self):
        self.assertEqual(
            block_to_block_type("just a paragraph"), BlockType.PARAGRAPH
        )

    def test_multiline_paragraph(self):
        self.assertEqual(
            block_to_block_type("first line\nsecond line"), BlockType.PARAGRAPH
        )

    def test_empty_block_is_paragraph(self):
        self.assertEqual(block_to_block_type(""), BlockType.PARAGRAPH)

    def test_heading_takes_precedence_over_list(self):
        self.assertEqual(block_to_block_type("# heading\n- item"), BlockType.HEADING)

    def test_ordered_list_with_quote_line_is_paragraph(self):
        self.assertEqual(block_to_block_type("1. item\n> quote"), BlockType.PARAGRAPH)

    def test_returns_block_type(self):
        self.assertIsInstance(block_to_block_type("text"), BlockType)
