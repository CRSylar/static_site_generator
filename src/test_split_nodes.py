import unittest

from split_nodes import split_nodes_delimiter, split_nodes_image, split_nodes_link
from text_node import TextNode, TextType


class TestSplitNodesDelimiter(unittest.TestCase):
    def test_bold_in_middle(self):
        nodes = [TextNode("This is **bold** text", TextType.PLAIN)]
        expected = [
            TextNode("This is ", TextType.PLAIN),
            TextNode("bold", TextType.BOLD),
            TextNode(" text", TextType.PLAIN),
        ]
        self.assertEqual(split_nodes_delimiter(nodes, "**", TextType.BOLD), expected)

    def test_bold_at_start(self):
        nodes = [TextNode("**bold** and plain", TextType.PLAIN)]
        expected = [
            TextNode("bold", TextType.BOLD),
            TextNode(" and plain", TextType.PLAIN),
        ]
        self.assertEqual(split_nodes_delimiter(nodes, "**", TextType.BOLD), expected)

    def test_bold_at_end(self):
        nodes = [TextNode("plain and **bold**", TextType.PLAIN)]
        expected = [
            TextNode("plain and ", TextType.PLAIN),
            TextNode("bold", TextType.BOLD),
        ]
        self.assertEqual(split_nodes_delimiter(nodes, "**", TextType.BOLD), expected)

    def test_whole_text_is_bold(self):
        nodes = [TextNode("**bold**", TextType.PLAIN)]
        expected = [TextNode("bold", TextType.BOLD)]
        self.assertEqual(split_nodes_delimiter(nodes, "**", TextType.BOLD), expected)

    def test_multiple_bold_segments(self):
        nodes = [TextNode("**one** middle **two**", TextType.PLAIN)]
        expected = [
            TextNode("one", TextType.BOLD),
            TextNode(" middle ", TextType.PLAIN),
            TextNode("two", TextType.BOLD),
        ]
        self.assertEqual(split_nodes_delimiter(nodes, "**", TextType.BOLD), expected)

    def test_italic(self):
        nodes = [TextNode("This is _italic_ text", TextType.PLAIN)]
        expected = [
            TextNode("This is ", TextType.PLAIN),
            TextNode("italic", TextType.ITALIC),
            TextNode(" text", TextType.PLAIN),
        ]
        self.assertEqual(
            split_nodes_delimiter(nodes, "_", TextType.ITALIC), expected
        )

    def test_code(self):
        nodes = [TextNode("run `ls -la` now", TextType.PLAIN)]
        expected = [
            TextNode("run ", TextType.PLAIN),
            TextNode("ls -la", TextType.CODE),
            TextNode(" now", TextType.PLAIN),
        ]
        self.assertEqual(split_nodes_delimiter(nodes, "`", TextType.CODE), expected)

    def test_multichar_delimiter(self):
        nodes = [TextNode("a ||x|| b", TextType.PLAIN)]
        expected = [
            TextNode("a ", TextType.PLAIN),
            TextNode("x", TextType.BOLD),
            TextNode(" b", TextType.PLAIN),
        ]
        self.assertEqual(split_nodes_delimiter(nodes, "||", TextType.BOLD), expected)

    def test_no_delimiter_keeps_plain_node(self):
        nodes = [TextNode("no markup here", TextType.PLAIN)]
        expected = [TextNode("no markup here", TextType.PLAIN)]
        self.assertEqual(split_nodes_delimiter(nodes, "**", TextType.BOLD), expected)

    def test_empty_text_is_dropped(self):
        nodes = [TextNode("", TextType.PLAIN)]
        self.assertEqual(split_nodes_delimiter(nodes, "**", TextType.BOLD), [])

    def test_empty_input_list(self):
        self.assertEqual(split_nodes_delimiter([], "**", TextType.BOLD), [])

    def test_non_plain_nodes_are_passed_through_unchanged(self):
        bold = TextNode("already **bold**", TextType.BOLD)
        italic = TextNode("plain italic", TextType.ITALIC)
        self.assertEqual(
            split_nodes_delimiter([bold, italic], "**", TextType.BOLD),
            [bold, italic],
        )

    def test_mixed_plain_and_non_plain_nodes_keep_order(self):
        before = TextNode("before", TextType.CODE)
        plain = TextNode("a **b** c", TextType.PLAIN)
        after = TextNode("after", TextType.ITALIC)
        expected = [
            before,
            TextNode("a ", TextType.PLAIN),
            TextNode("b", TextType.BOLD),
            TextNode(" c", TextType.PLAIN),
            after,
        ]
        self.assertEqual(
            split_nodes_delimiter([before, plain, after], "**", TextType.BOLD),
            expected,
        )

    def test_multiple_plain_nodes_are_all_split(self):
        nodes = [
            TextNode("**a**", TextType.PLAIN),
            TextNode("**b**", TextType.PLAIN),
        ]
        expected = [
            TextNode("a", TextType.BOLD),
            TextNode("b", TextType.BOLD),
        ]
        self.assertEqual(split_nodes_delimiter(nodes, "**", TextType.BOLD), expected)

    def test_single_unclosed_delimiter_raises(self):
        nodes = [TextNode("This is **bold", TextType.PLAIN)]
        with self.assertRaises(ValueError):
            _ = split_nodes_delimiter(nodes, "**", TextType.BOLD)

    def test_three_delimiters_raise(self):
        nodes = [TextNode("**a** and **b", TextType.PLAIN)]
        with self.assertRaises(ValueError):
            _ = split_nodes_delimiter(nodes, "**", TextType.BOLD)

    def test_unclosed_delimiter_in_any_node_raises(self):
        nodes = [
            TextNode("ok **bold**", TextType.PLAIN),
            TextNode("bad `code", TextType.PLAIN),
        ]
        with self.assertRaises(ValueError):
            _ = split_nodes_delimiter(nodes, "`", TextType.CODE)

    def test_empty_delimiter_raises(self):
        nodes = [TextNode("text", TextType.PLAIN)]
        with self.assertRaises(ValueError):
            _ = split_nodes_delimiter(nodes, "", TextType.BOLD)

    def test_does_not_mutate_input_list(self):
        nodes = [TextNode("a **b** c", TextType.PLAIN)]
        snapshot = list(nodes)
        _ = split_nodes_delimiter(nodes, "**", TextType.BOLD)
        self.assertEqual(nodes, snapshot)

    def test_returns_new_list(self):
        nodes = [TextNode("plain", TextType.PLAIN)]
        result = split_nodes_delimiter(nodes, "**", TextType.BOLD)
        self.assertIsNot(result, nodes)

    def test_plain_segments_keep_plain_type(self):
        result = split_nodes_delimiter(
            [TextNode("x **y** z", TextType.PLAIN)], "**", TextType.BOLD
        )
        self.assertEqual(result[0].text_type, TextType.PLAIN)
        self.assertEqual(result[1].text_type, TextType.BOLD)
        self.assertEqual(result[2].text_type, TextType.PLAIN)


class TestSplitNodesImage(unittest.TestCase):
    def test_single_image(self):
        nodes = [TextNode("![alt](img.png)", TextType.PLAIN)]
        expected = [TextNode("alt", TextType.IMAGE, "img.png")]
        self.assertEqual(split_nodes_image(nodes), expected)

    def test_image_with_surrounding_text(self):
        nodes = [TextNode("before ![alt](img.png) after", TextType.PLAIN)]
        expected = [
            TextNode("before ", TextType.PLAIN),
            TextNode("alt", TextType.IMAGE, "img.png"),
            TextNode(" after", TextType.PLAIN),
        ]
        self.assertEqual(split_nodes_image(nodes), expected)

    def test_image_at_start(self):
        nodes = [TextNode("![alt](img.png) after", TextType.PLAIN)]
        expected = [
            TextNode("alt", TextType.IMAGE, "img.png"),
            TextNode(" after", TextType.PLAIN),
        ]
        self.assertEqual(split_nodes_image(nodes), expected)

    def test_image_at_end(self):
        nodes = [TextNode("before ![alt](img.png)", TextType.PLAIN)]
        expected = [
            TextNode("before ", TextType.PLAIN),
            TextNode("alt", TextType.IMAGE, "img.png"),
        ]
        self.assertEqual(split_nodes_image(nodes), expected)

    def test_multiple_images_with_separator(self):
        nodes = [TextNode("![a](1.png) and ![b](2.png)", TextType.PLAIN)]
        expected = [
            TextNode("a", TextType.IMAGE, "1.png"),
            TextNode(" and ", TextType.PLAIN),
            TextNode("b", TextType.IMAGE, "2.png"),
        ]
        self.assertEqual(split_nodes_image(nodes), expected)

    def test_adjacent_images_produce_no_empty_plain_node(self):
        nodes = [TextNode("![a](1.png)![b](2.png)", TextType.PLAIN)]
        expected = [
            TextNode("a", TextType.IMAGE, "1.png"),
            TextNode("b", TextType.IMAGE, "2.png"),
        ]
        self.assertEqual(split_nodes_image(nodes), expected)

    def test_no_image_keeps_plain_node(self):
        node = TextNode("just text", TextType.PLAIN)
        self.assertEqual(split_nodes_image([node]), [node])

    def test_empty_text_is_kept_as_plain_node(self):
        node = TextNode("", TextType.PLAIN)
        self.assertEqual(split_nodes_image([node]), [node])

    def test_empty_input_list(self):
        self.assertEqual(split_nodes_image([]), [])

    def test_empty_alt_text(self):
        nodes = [TextNode("![](img.png)", TextType.PLAIN)]
        expected = [TextNode("", TextType.IMAGE, "img.png")]
        self.assertEqual(split_nodes_image(nodes), expected)

    def test_empty_url(self):
        nodes = [TextNode("![alt]()", TextType.PLAIN)]
        expected = [TextNode("alt", TextType.IMAGE, "")]
        self.assertEqual(split_nodes_image(nodes), expected)

    def test_alt_text_with_spaces(self):
        nodes = [TextNode("![alt text](my image.png)", TextType.PLAIN)]
        expected = [TextNode("alt text", TextType.IMAGE, "my image.png")]
        self.assertEqual(split_nodes_image(nodes), expected)

    def test_link_syntax_is_left_untouched(self):
        node = TextNode("[not an image](url)", TextType.PLAIN)
        self.assertEqual(split_nodes_image([node]), [node])

    def test_mixed_link_and_image_keeps_link_as_plain(self):
        nodes = [TextNode("![x](u.png) and [y](v)", TextType.PLAIN)]
        expected = [
            TextNode("x", TextType.IMAGE, "u.png"),
            TextNode(" and [y](v)", TextType.PLAIN),
        ]
        self.assertEqual(split_nodes_image(nodes), expected)

    def test_unclosed_image_is_left_untouched(self):
        node = TextNode("![alt](img.png", TextType.PLAIN)
        self.assertEqual(split_nodes_image([node]), [node])

    def test_url_with_parentheses_is_left_untouched(self):
        node = TextNode("![alt](a(b).png)", TextType.PLAIN)
        self.assertEqual(split_nodes_image([node]), [node])

    def test_multiple_plain_nodes_are_all_split(self):
        nodes = [
            TextNode("![a](1.png)", TextType.PLAIN),
            TextNode("![b](2.png)", TextType.PLAIN),
        ]
        expected = [
            TextNode("a", TextType.IMAGE, "1.png"),
            TextNode("b", TextType.IMAGE, "2.png"),
        ]
        self.assertEqual(split_nodes_image(nodes), expected)

    def test_non_plain_nodes_are_passed_through_unchanged(self):
        bold = TextNode("already ![a](1.png)", TextType.BOLD)
        self.assertEqual(split_nodes_image([bold]), [bold])

    def test_mixed_plain_and_non_plain_nodes_keep_order(self):
        before = TextNode("before", TextType.CODE)
        plain = TextNode("![a](1.png)", TextType.PLAIN)
        after = TextNode("after", TextType.ITALIC)
        expected = [
            before,
            TextNode("a", TextType.IMAGE, "1.png"),
            after,
        ]
        self.assertEqual(split_nodes_image([before, plain, after]), expected)

    def test_does_not_mutate_input_list(self):
        nodes = [TextNode("![a](1.png)", TextType.PLAIN)]
        snapshot = list(nodes)
        _ = split_nodes_image(nodes)
        self.assertEqual(nodes, snapshot)

    def test_returns_new_list(self):
        nodes = [TextNode("plain", TextType.PLAIN)]
        self.assertIsNot(split_nodes_image(nodes), nodes)


class TestSplitNodesLink(unittest.TestCase):
    def test_single_link(self):
        nodes = [TextNode("[text](https://example.com)", TextType.PLAIN)]
        expected = [
            TextNode("text", TextType.LINK, "https://example.com")
        ]
        self.assertEqual(split_nodes_link(nodes), expected)

    def test_link_with_surrounding_text(self):
        nodes = [TextNode("before [text](u) after", TextType.PLAIN)]
        expected = [
            TextNode("before ", TextType.PLAIN),
            TextNode("text", TextType.LINK, "u"),
            TextNode(" after", TextType.PLAIN),
        ]
        self.assertEqual(split_nodes_link(nodes), expected)

    def test_link_at_start(self):
        nodes = [TextNode("[text](u) after", TextType.PLAIN)]
        expected = [
            TextNode("text", TextType.LINK, "u"),
            TextNode(" after", TextType.PLAIN),
        ]
        self.assertEqual(split_nodes_link(nodes), expected)

    def test_link_at_end(self):
        nodes = [TextNode("before [text](u)", TextType.PLAIN)]
        expected = [
            TextNode("before ", TextType.PLAIN),
            TextNode("text", TextType.LINK, "u"),
        ]
        self.assertEqual(split_nodes_link(nodes), expected)

    def test_multiple_links_with_separator(self):
        nodes = [TextNode("[a](1) and [b](2)", TextType.PLAIN)]
        expected = [
            TextNode("a", TextType.LINK, "1"),
            TextNode(" and ", TextType.PLAIN),
            TextNode("b", TextType.LINK, "2"),
        ]
        self.assertEqual(split_nodes_link(nodes), expected)

    def test_adjacent_links_produce_no_empty_plain_node(self):
        nodes = [TextNode("[a](1)[b](2)", TextType.PLAIN)]
        expected = [
            TextNode("a", TextType.LINK, "1"),
            TextNode("b", TextType.LINK, "2"),
        ]
        self.assertEqual(split_nodes_link(nodes), expected)

    def test_no_link_keeps_plain_node(self):
        node = TextNode("just text", TextType.PLAIN)
        self.assertEqual(split_nodes_link([node]), [node])

    def test_empty_text_is_kept_as_plain_node(self):
        node = TextNode("", TextType.PLAIN)
        self.assertEqual(split_nodes_link([node]), [node])

    def test_empty_input_list(self):
        self.assertEqual(split_nodes_link([]), [])

    def test_empty_link_text(self):
        nodes = [TextNode("[](u)", TextType.PLAIN)]
        expected = [TextNode("", TextType.LINK, "u")]
        self.assertEqual(split_nodes_link(nodes), expected)

    def test_empty_url(self):
        nodes = [TextNode("[text]()", TextType.PLAIN)]
        expected = [TextNode("text", TextType.LINK, "")]
        self.assertEqual(split_nodes_link(nodes), expected)

    def test_link_text_with_spaces(self):
        nodes = [TextNode("[click here](https://example.com/a b)", TextType.PLAIN)]
        expected = [
            TextNode("click here", TextType.LINK, "https://example.com/a b")
        ]
        self.assertEqual(split_nodes_link(nodes), expected)

    def test_url_with_query_string(self):
        nodes = [TextNode("[q](https://example.com/?a=1&b=2)", TextType.PLAIN)]
        expected = [
            TextNode("q", TextType.LINK, "https://example.com/?a=1&b=2")
        ]
        self.assertEqual(split_nodes_link(nodes), expected)

    def test_image_syntax_is_left_untouched(self):
        node = TextNode("![not a link](img.png)", TextType.PLAIN)
        self.assertEqual(split_nodes_link([node]), [node])

    def test_mixed_image_and_link_keeps_image_as_plain(self):
        nodes = [TextNode("![x](u.png) and [y](v)", TextType.PLAIN)]
        expected = [
            TextNode("![x](u.png) and ", TextType.PLAIN),
            TextNode("y", TextType.LINK, "v"),
        ]
        self.assertEqual(split_nodes_link(nodes), expected)

    def test_unclosed_link_is_left_untouched(self):
        node = TextNode("[text](url", TextType.PLAIN)
        self.assertEqual(split_nodes_link([node]), [node])

    def test_url_with_parentheses_is_left_untouched(self):
        node = TextNode("[x](https://en.wikipedia.org/wiki/Foo_(bar))", TextType.PLAIN)
        self.assertEqual(split_nodes_link([node]), [node])

    def test_multiple_plain_nodes_are_all_split(self):
        nodes = [
            TextNode("[a](1)", TextType.PLAIN),
            TextNode("[b](2)", TextType.PLAIN),
        ]
        expected = [
            TextNode("a", TextType.LINK, "1"),
            TextNode("b", TextType.LINK, "2"),
        ]
        self.assertEqual(split_nodes_link(nodes), expected)

    def test_non_plain_nodes_are_passed_through_unchanged(self):
        bold = TextNode("already [a](1)", TextType.BOLD)
        self.assertEqual(split_nodes_link([bold]), [bold])

    def test_mixed_plain_and_non_plain_nodes_keep_order(self):
        before = TextNode("before", TextType.CODE)
        plain = TextNode("[a](1)", TextType.PLAIN)
        after = TextNode("after", TextType.ITALIC)
        expected = [
            before,
            TextNode("a", TextType.LINK, "1"),
            after,
        ]
        self.assertEqual(split_nodes_link([before, plain, after]), expected)

    def test_does_not_mutate_input_list(self):
        nodes = [TextNode("[a](1)", TextType.PLAIN)]
        snapshot = list(nodes)
        _ = split_nodes_link(nodes)
        self.assertEqual(nodes, snapshot)

    def test_returns_new_list(self):
        nodes = [TextNode("plain", TextType.PLAIN)]
        self.assertIsNot(split_nodes_link(nodes), nodes)


if __name__ == "__main__":
    _ = unittest.main()
