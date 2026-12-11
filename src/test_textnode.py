import unittest

from html_node import LeafNode
from text_node import (
    TextNode,
    TextType,
    text_node_to_html_node,
    text_to_textnodes,
)


class TestTextNode(unittest.TestCase):
    def test_eq(self):
        node = TextNode("This is a text node", TextType.BOLD)
        node2 = TextNode("This is a text node", TextType.BOLD)
        self.assertEqual(node, node2)

    def test_eq_with_url(self):
        node = TextNode("link", TextType.PLAIN, "https://example.com")
        node2 = TextNode("link", TextType.PLAIN, "https://example.com")
        self.assertEqual(node, node2)

    def test_not_eq_different_text(self):
        node = TextNode("one", TextType.BOLD)
        node2 = TextNode("two", TextType.BOLD)
        self.assertNotEqual(node, node2)

    def test_not_eq_different_type(self):
        node = TextNode("same", TextType.BOLD)
        node2 = TextNode("same", TextType.ITALIC)
        self.assertNotEqual(node, node2)

    def test_not_eq_different_url(self):
        node = TextNode("same", TextType.PLAIN, "https://a.example")
        node2 = TextNode("same", TextType.PLAIN, "https://b.example")
        self.assertNotEqual(node, node2)

    def test_url_defaults_to_none(self):
        node = TextNode("text", TextType.PLAIN)
        self.assertIsNone(node.url)

    def test_init_sets_attributes(self):
        node = TextNode("code", TextType.CODE, "https://example.com")
        self.assertEqual(node.text, "code")
        self.assertEqual(node.text_type, TextType.CODE)
        self.assertEqual(node.url, "https://example.com")

    def test_repr(self):
        node = TextNode("hi", TextType.BOLD, None)
        self.assertEqual(repr(node), "TextNode(hi, TextType.BOLD, None)")

    def test_repr_with_url(self):
        node = TextNode("hi", TextType.PLAIN, "https://example.com")
        self.assertEqual(
            repr(node), "TextNode(hi, TextType.PLAIN, https://example.com)"
        )

    def test_text_type_values(self):
        self.assertEqual(TextType.PLAIN.value, "plain")
        self.assertEqual(TextType.BOLD.value, "bold")
        self.assertEqual(TextType.ITALIC.value, "italic")
        self.assertEqual(TextType.CODE.value, "code")

    def test_text(self):
        node = TextNode("This is a text node", TextType.PLAIN)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "")
        self.assertEqual(html_node.value, "This is a text node")


class TestTextNodeToHtmlNode(unittest.TestCase):
    def test_returns_leaf_node(self):
        self.assertIsInstance(
            text_node_to_html_node(TextNode("x", TextType.PLAIN)), LeafNode
        )

    def test_plain(self):
        html_node = text_node_to_html_node(TextNode("plain text", TextType.PLAIN))
        self.assertEqual(html_node.tag, "")
        self.assertEqual(html_node.value, "plain text")
        self.assertIsNone(html_node.props)

    def test_plain_renders_raw_text(self):
        html_node = text_node_to_html_node(TextNode("plain text", TextType.PLAIN))
        self.assertEqual(html_node.to_html(), "plain text")

    def test_bold(self):
        html_node = text_node_to_html_node(TextNode("bold", TextType.BOLD))
        self.assertEqual(html_node.tag, "b")
        self.assertEqual(html_node.value, "bold")
        self.assertIsNone(html_node.props)

    def test_italic(self):
        html_node = text_node_to_html_node(TextNode("italic", TextType.ITALIC))
        self.assertEqual(html_node.tag, "i")
        self.assertEqual(html_node.value, "italic")
        self.assertIsNone(html_node.props)

    def test_code(self):
        html_node = text_node_to_html_node(TextNode("x = 1", TextType.CODE))
        self.assertEqual(html_node.tag, "code")
        self.assertEqual(html_node.value, "x = 1")
        self.assertIsNone(html_node.props)

    def test_link(self):
        html_node = text_node_to_html_node(
            TextNode("click", TextType.LINK, "https://example.com")
        )
        self.assertEqual(html_node.tag, "a")
        self.assertEqual(html_node.value, "click")
        self.assertEqual(html_node.props, {"href": "https://example.com"})

    def test_link_with_empty_url_is_allowed(self):
        html_node = text_node_to_html_node(TextNode("click", TextType.LINK, ""))
        self.assertEqual(html_node.props, {"href": ""})

    def test_link_without_url_raises(self):
        with self.assertRaises(ValueError):
            _ = text_node_to_html_node(TextNode("click", TextType.LINK))

    def test_image(self):
        html_node = text_node_to_html_node(
            TextNode("alt text", TextType.IMAGE, "https://example.com/img.png")
        )
        self.assertEqual(html_node.tag, "img")
        self.assertEqual(html_node.value, "")
        self.assertEqual(
            html_node.props,
            {"src": "https://example.com/img.png", "alt": "alt text"},
        )

    def test_image_with_empty_text_is_allowed(self):
        html_node = text_node_to_html_node(
            TextNode("", TextType.IMAGE, "https://example.com/img.png")
        )
        self.assertEqual(html_node.props["alt"], "")

    def test_image_without_url_raises(self):
        with self.assertRaises(ValueError):
            _ = text_node_to_html_node(TextNode("alt text", TextType.IMAGE))

    def test_image_renders_with_empty_value(self):
        html_node = text_node_to_html_node(
            TextNode("alt text", TextType.IMAGE, "https://example.com/img.png")
        )
        self.assertEqual(
            html_node.to_html(),
            '<img src="https://example.com/img.png" alt="alt text"></img>',
        )

    def test_url_is_ignored_for_non_link_types(self):
        for text_type in (
            TextType.PLAIN,
            TextType.BOLD,
            TextType.ITALIC,
            TextType.CODE,
        ):
            html_node = text_node_to_html_node(
                TextNode("x", text_type, "https://example.com")
            )
            self.assertIsNone(html_node.props)

    def test_empty_text_is_kept(self):
        for text_type in (
            TextType.PLAIN,
            TextType.BOLD,
            TextType.ITALIC,
            TextType.CODE,
        ):
            html_node = text_node_to_html_node(TextNode("", text_type))
            self.assertEqual(html_node.value, "")

    def test_text_is_not_escaped(self):
        html_node = text_node_to_html_node(TextNode("<b>&</b>", TextType.BOLD))
        self.assertEqual(html_node.to_html(), "<b><b>&</b></b>")

    def test_unknown_text_type_returns_none(self):
        self.assertIsNone(text_node_to_html_node(TextNode("x", None)))  # pyright: ignore[reportArgumentType]


class TestTextToTextnodes(unittest.TestCase):
    def test_plain_text(self):
        self.assertEqual(
            text_to_textnodes("plain text"),
            [TextNode("plain text", TextType.PLAIN)],
        )

    def test_empty_text_returns_no_nodes(self):
        self.assertEqual(text_to_textnodes(""), [])

    def test_whitespace_only_is_preserved(self):
        self.assertEqual(text_to_textnodes("   "), [TextNode("   ", TextType.PLAIN)])

    def test_special_characters_are_preserved(self):
        self.assertEqual(
            text_to_textnodes("hi, world! 100% <ok>"),
            [TextNode("hi, world! 100% <ok>", TextType.PLAIN)],
        )

    def test_newline_is_preserved(self):
        self.assertEqual(
            text_to_textnodes("line1\nline2"),
            [TextNode("line1\nline2", TextType.PLAIN)],
        )

    def test_single_bold(self):
        self.assertEqual(
            text_to_textnodes("**bold**"),
            [TextNode("bold", TextType.BOLD)],
        )

    def test_bold_with_surrounding_text(self):
        self.assertEqual(
            text_to_textnodes("a **bold** b"),
            [
                TextNode("a ", TextType.PLAIN),
                TextNode("bold", TextType.BOLD),
                TextNode(" b", TextType.PLAIN),
            ],
        )

    def test_single_italic(self):
        self.assertEqual(
            text_to_textnodes("_italic_"),
            [TextNode("italic", TextType.ITALIC)],
        )

    def test_italic_with_surrounding_text(self):
        self.assertEqual(
            text_to_textnodes("a _italic_ b"),
            [
                TextNode("a ", TextType.PLAIN),
                TextNode("italic", TextType.ITALIC),
                TextNode(" b", TextType.PLAIN),
            ],
        )

    def test_single_code(self):
        self.assertEqual(
            text_to_textnodes("`code`"),
            [TextNode("code", TextType.CODE)],
        )

    def test_code_with_surrounding_text(self):
        self.assertEqual(
            text_to_textnodes("a `code` b"),
            [
                TextNode("a ", TextType.PLAIN),
                TextNode("code", TextType.CODE),
                TextNode(" b", TextType.PLAIN),
            ],
        )

    def test_multiple_bold_segments(self):
        self.assertEqual(
            text_to_textnodes("a **b** c **d** e"),
            [
                TextNode("a ", TextType.PLAIN),
                TextNode("b", TextType.BOLD),
                TextNode(" c ", TextType.PLAIN),
                TextNode("d", TextType.BOLD),
                TextNode(" e", TextType.PLAIN),
            ],
        )

    def test_multiple_italic_segments(self):
        self.assertEqual(
            text_to_textnodes("a _b_ c _d_"),
            [
                TextNode("a ", TextType.PLAIN),
                TextNode("b", TextType.ITALIC),
                TextNode(" c ", TextType.PLAIN),
                TextNode("d", TextType.ITALIC),
            ],
        )

    def test_multiple_code_segments(self):
        self.assertEqual(
            text_to_textnodes("a `b` c `d`"),
            [
                TextNode("a ", TextType.PLAIN),
                TextNode("b", TextType.CODE),
                TextNode(" c ", TextType.PLAIN),
                TextNode("d", TextType.CODE),
            ],
        )

    def test_adjacent_bold_segments(self):
        self.assertEqual(
            text_to_textnodes("**a****b**"),
            [
                TextNode("a", TextType.BOLD),
                TextNode("b", TextType.BOLD),
            ],
        )

    def test_adjacent_italic_segments(self):
        self.assertEqual(
            text_to_textnodes("_a__b_"),
            [
                TextNode("a", TextType.ITALIC),
                TextNode("b", TextType.ITALIC),
            ],
        )

    def test_adjacent_code_segments(self):
        self.assertEqual(
            text_to_textnodes("`a``b`"),
            [
                TextNode("a", TextType.CODE),
                TextNode("b", TextType.CODE),
            ],
        )

    def test_all_inline_types_together(self):
        self.assertEqual(
            text_to_textnodes(
                "start **bold** _italic_ `code` [link](u) ![alt](img) end"
            ),
            [
                TextNode("start ", TextType.PLAIN),
                TextNode("bold", TextType.BOLD),
                TextNode(" ", TextType.PLAIN),
                TextNode("italic", TextType.ITALIC),
                TextNode(" ", TextType.PLAIN),
                TextNode("code", TextType.CODE),
                TextNode(" ", TextType.PLAIN),
                TextNode("link", TextType.LINK, "u"),
                TextNode(" ", TextType.PLAIN),
                TextNode("alt", TextType.IMAGE, "img"),
                TextNode(" end", TextType.PLAIN),
            ],
        )

    def test_single_link(self):
        self.assertEqual(
            text_to_textnodes("[text](https://example.com)"),
            [TextNode("text", TextType.LINK, "https://example.com")],
        )

    def test_link_with_surrounding_text(self):
        self.assertEqual(
            text_to_textnodes("a [text](u) b"),
            [
                TextNode("a ", TextType.PLAIN),
                TextNode("text", TextType.LINK, "u"),
                TextNode(" b", TextType.PLAIN),
            ],
        )

    def test_multiple_links(self):
        self.assertEqual(
            text_to_textnodes("[a](1) and [b](2)"),
            [
                TextNode("a", TextType.LINK, "1"),
                TextNode(" and ", TextType.PLAIN),
                TextNode("b", TextType.LINK, "2"),
            ],
        )

    def test_link_url_with_query_string(self):
        self.assertEqual(
            text_to_textnodes("[q](https://example.com/?a=1&b=2)"),
            [TextNode("q", TextType.LINK, "https://example.com/?a=1&b=2")],
        )

    def test_single_image(self):
        self.assertEqual(
            text_to_textnodes("![alt](img.png)"),
            [TextNode("alt", TextType.IMAGE, "img.png")],
        )

    def test_image_with_surrounding_text(self):
        self.assertEqual(
            text_to_textnodes("a ![alt](img.png) b"),
            [
                TextNode("a ", TextType.PLAIN),
                TextNode("alt", TextType.IMAGE, "img.png"),
                TextNode(" b", TextType.PLAIN),
            ],
        )

    def test_multiple_images(self):
        self.assertEqual(
            text_to_textnodes("![a](1.png) ![b](2.png)"),
            [
                TextNode("a", TextType.IMAGE, "1.png"),
                TextNode(" ", TextType.PLAIN),
                TextNode("b", TextType.IMAGE, "2.png"),
            ],
        )

    def test_link_and_image_adjacent(self):
        self.assertEqual(
            text_to_textnodes("[a](u)![b](v)"),
            [
                TextNode("a", TextType.LINK, "u"),
                TextNode("b", TextType.IMAGE, "v"),
            ],
        )

    def test_no_empty_text_nodes_in_output(self):
        result = text_to_textnodes("**[a](u)** _b_ ![c](v)")
        self.assertTrue(all(node.text != "" for node in result))

    def test_bold_containing_italic_is_left_literal(self):
        self.assertEqual(
            text_to_textnodes("**a _b_**"),
            [TextNode("a _b_", TextType.BOLD)],
        )

    def test_bold_containing_link_is_left_literal(self):
        self.assertEqual(
            text_to_textnodes("**[x](u)**"),
            [TextNode("[x](u)", TextType.BOLD)],
        )

    def test_unclosed_bold_raises(self):
        with self.assertRaises(ValueError):
            _ = text_to_textnodes("a **bold")

    def test_unclosed_italic_raises(self):
        with self.assertRaises(ValueError):
            _ = text_to_textnodes("a _italic")

    def test_unclosed_code_raises(self):
        with self.assertRaises(ValueError):
            _ = text_to_textnodes("a `code")

if __name__ == "__main__":
    _ = unittest.main()
