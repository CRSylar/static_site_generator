import unittest

from splitter import split_nodes_delimiter
from textnode import TextNode, TextType


class TestSplitter(unittest.TestCase):
    def test_split_node_delim_code(self):
        node = TextNode("This is a text with a `code block` word", TextType.PLAIN_TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE_TEXT)

        test = [
            TextNode("This is a text with a ", TextType.PLAIN_TEXT),
            TextNode("code block", TextType.CODE_TEXT),
            TextNode(" word", TextType.PLAIN_TEXT),
        ]
        self.assertEqual(new_nodes, test)

    def test_split_node_delim_italic(self):
        node = TextNode(
            "This is a text with a _italic block_ word", TextType.PLAIN_TEXT
        )
        new_nodes = split_nodes_delimiter([node], "_", TextType.ITALIC_TEXT)

        test = [
            TextNode("This is a text with a ", TextType.PLAIN_TEXT),
            TextNode("italic block", TextType.ITALIC_TEXT),
            TextNode(" word", TextType.PLAIN_TEXT),
        ]
        self.assertEqual(new_nodes, test)

    def test_split_node_delim_bold(self):
        node = TextNode("This is a text with a *bold block* word", TextType.PLAIN_TEXT)
        new_nodes = split_nodes_delimiter([node], "*", TextType.BOLD_TEXT)

        test = [
            TextNode("This is a text with a ", TextType.PLAIN_TEXT),
            TextNode("bold block", TextType.BOLD_TEXT),
            TextNode(" word", TextType.PLAIN_TEXT),
        ]
        self.assertEqual(new_nodes, test)

    def test_split_node_delim_odd(self):
        node = TextNode("This is a text with a *bold block* *word", TextType.PLAIN_TEXT)
        with self.assertRaises(Exception):
            _ = split_nodes_delimiter([node], "*", TextType.BOLD_TEXT)


if __name__ == "__main__":
    _ = unittest.main()
