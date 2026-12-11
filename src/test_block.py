import unittest

from block import BlockType, block_to_block_type


class TestBlocks(unittest.TestCase):
    def test_block_simple_paragraph(self):
        md = "This is a paragraph of text. It has some **bold** and _italic_ words inside of it."
        self.assertEqual(block_to_block_type(md), BlockType.PARAGRAPH)

    def test_block_simple_heading(self):
        md = "# This is a paragraph of text. It has some **bold** and _italic_ words inside of it."
        self.assertEqual(block_to_block_type(md), BlockType.HEADING)
        md = "## This is a paragraph of text. It has some **bold** and _italic_ words inside of it."
        self.assertEqual(block_to_block_type(md), BlockType.HEADING)
        md = "### This is a paragraph of text. It has some **bold** and _italic_ words inside of it."
        self.assertEqual(block_to_block_type(md), BlockType.HEADING)
        md = "#### This is a paragraph of text. It has some **bold** and _italic_ words inside of it."
        self.assertEqual(block_to_block_type(md), BlockType.HEADING)
        md = "##### This is a paragraph of text. It has some **bold** and _italic_ words inside of it."
        self.assertEqual(block_to_block_type(md), BlockType.HEADING)
        md = "###### This is a paragraph of text. It has some **bold** and _italic_ words inside of it."
        self.assertEqual(block_to_block_type(md), BlockType.HEADING)



    def test_block_un_list(self):
        md = """
- this is a list
- with items
- another
"""
        self.assertEqual(block_to_block_type(md), BlockType.UNORDERED_LIST)

    def test_block_un_list_malformed(self):
        md = """
- this is a list
- with items
another
"""
        self.assertEqual(block_to_block_type(md), BlockType.PARAGRAPH)

    def test_block_ord_list(self):
        md = """
1. this is a list
2. with items
3. another
"""
        self.assertEqual(block_to_block_type(md), BlockType.ORDERED_LIST)

    def test_block_ord_list_malformed(self):
        md = """
1. this is a list
- with items
1. another
"""
        self.assertEqual(block_to_block_type(md), BlockType.PARAGRAPH)
