import unittest

from htlmnode import HtmlNode


class TestHtmlNode(unittest.TestCase):
    def test_prop_to_htlm(self):
        n1 = HtmlNode("div", "test div", None, {"class": "flex"})
        n1s = n1.props_to_html()
        test = 'class="flex" '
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
        test = 'href="https://google.com" target="_blank" rel="noopener,noreferrer" '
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
        print(n1)
