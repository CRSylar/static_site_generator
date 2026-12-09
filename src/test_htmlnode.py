import unittest

from htlmnode import HtmlNode, LeafNode


class TestHtmlNode(unittest.TestCase):
    def test_prop_to_htlm(self):
        n1 = HtmlNode("div", "test div", None, {"class": "flex"})
        n1s = n1.props_to_html()
        test = 'class="flex"'
        self.assertEqual(n1s, test)

    def test_prop_to_html_none(self):
        n1 = HtmlNode("div", "test div", None, None)
        n1s = n1.props_to_html()
        test = ""
        self.assertEqual(n1s, test)

    def test_prop_to_htlm_full(self):
        n1 = HtmlNode(
            "a",
            "Link",
            None,
            {
                "href": "https://google.com",
                "target": "_blank",
                "rel": "noopener,noreferrer",
            },
        )
        n1s = n1.props_to_html()
        test = 'href="https://google.com" target="_blank" rel="noopener,noreferrer"'
        self.assertEqual(n1s, test)

    def test_node_print(self):
        n1 = HtmlNode(
            "a",
            "Link",
            None,
            {
                "href": "https://google.com",
                "target": "_blank",
                "rel": "noopener,noreferrer",
            },
        )
        self.assertIsNotNone(n1.__repr__())


class TestLeafNode(unittest.TestCase):
    def test_leaf_to_html_p(self):
        node = LeafNode("p", "Hello, world!")
        self.assertEqual(node.to_html(), "<p>Hello, world!</p>")

    def test_leaf_to_html_div_with_prop(self):
        node = LeafNode("div", "Hello, world!", {"class": "flex flex-col"})
        self.assertEqual(
            node.to_html(), '<div class="flex flex-col">Hello, world!</div>'
        )
