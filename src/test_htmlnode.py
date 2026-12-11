import unittest

from html_node import HTMLNode, LeafNode, ParentNode


class TestHTMLNode(unittest.TestCase):
    def test_defaults_are_none(self):
        node = HTMLNode()
        self.assertIsNone(node.tag)
        self.assertIsNone(node.value)
        self.assertIsNone(node.children)
        self.assertIsNone(node.props)

    def test_init_sets_attributes(self):
        child = HTMLNode(tag="span", value="child")
        props = {"class": "big", "id": "main"}
        node = HTMLNode(tag="div", value="hello", children=[child], props=props)
        self.assertEqual(node.tag, "div")
        self.assertEqual(node.value, "hello")
        self.assertEqual(node.children, [child])
        self.assertEqual(node.props, props)

    def test_to_html_not_implemented(self):
        node = HTMLNode(tag="div")
        with self.assertRaises(NotImplementedError):
            _ = node.to_html()

    def test_to_html_not_implemented_with_full_node(self):
        node = HTMLNode(tag="p", value="x", children=[HTMLNode()], props={"class": "a"})
        with self.assertRaises(NotImplementedError):
            _ = node.to_html()

    def test_props_to_html_none(self):
        self.assertEqual(HTMLNode().props_to_html(), "")

    def test_props_to_html_empty_dict(self):
        self.assertEqual(HTMLNode(props={}).props_to_html(), "")

    def test_props_to_html_single(self):
        node = HTMLNode(props={"href": "https://example.com"})
        self.assertEqual(node.props_to_html(), ' href="https://example.com"')

    def test_props_to_html_multiple(self):
        node = HTMLNode(props={"href": "https://example.com", "target": "_blank"})
        self.assertEqual(
            node.props_to_html(),
            ' href="https://example.com" target="_blank"',
        )

    def test_props_to_html_preserves_insertion_order(self):
        node = HTMLNode(props={"b": "2", "a": "1", "c": "3"})
        self.assertEqual(node.props_to_html(), ' b="2" a="1" c="3"')

    def test_props_to_html_empty_value(self):
        node = HTMLNode(props={"disabled": ""})
        self.assertEqual(node.props_to_html(), ' disabled=""')

    def test_props_to_html_does_not_mutate_props(self):
        props = {"class": "big"}
        node = HTMLNode(props=props)
        _ = node.props_to_html()
        self.assertEqual(node.props, {"class": "big"})

    def test_repr_all_none(self):
        self.assertEqual(repr(HTMLNode()), "HTMLNode(None, None, None, None)")

    def test_repr_with_values(self):
        node = HTMLNode(tag="a", value="click", props={"href": "/x"})
        self.assertEqual(repr(node), "HTMLNode(a, click, None, {'href': '/x'})")

    def test_repr_with_children(self):
        child = HTMLNode(tag="b", value="bold")
        node = HTMLNode(tag="p", children=[child])
        self.assertEqual(
            repr(node),
            "HTMLNode(p, None, [HTMLNode(b, bold, None, None)], None)",
        )

    def test_children_list_is_stored_by_reference(self):
        children = [HTMLNode(tag="span")]
        node = HTMLNode(children=children)
        children.append(HTMLNode(tag="em"))
        self.assertNotEqual(node.children, None)
        self.assertEqual(len(node.children), 2)  # pyright: ignore[reportArgumentType]

    def test_empty_string_values_are_kept(self):
        node = HTMLNode(tag="", value="", props={})
        self.assertEqual(node.tag, "")
        self.assertEqual(node.value, "")
        self.assertEqual(node.props, {})


class TestLeafNode(unittest.TestCase):
    def test_is_html_node(self):
        self.assertIsInstance(LeafNode("p", "x"), HTMLNode)

    def test_children_are_always_none(self):
        self.assertIsNone(LeafNode("p", "x").children)
        self.assertIsNone(LeafNode("p", "x", {"class": "a"}).children)

    def test_children_argument_is_rejected(self):
        with self.assertRaises(TypeError):
            _ = LeafNode("p", "x", props=None, children=[HTMLNode()])  # pyright: ignore[reportCallIssue]

    def test_init_sets_attributes(self):
        props = {"class": "a"}
        node = LeafNode("p", "x", props)
        self.assertEqual(node.tag, "p")
        self.assertEqual(node.value, "x")
        self.assertEqual(node.props, props)

    def test_props_default_to_none(self):
        self.assertIsNone(LeafNode("p", "x").props)

    def test_to_html_raises_on_none_value(self):
        node = LeafNode("p", None)  # pyright: ignore[reportArgumentType]
        with self.assertRaises(ValueError):
            _ = node.to_html()

    def test_to_html_renders_empty_value(self):
        self.assertEqual(LeafNode("p", "").to_html(), "<p></p>")

    def test_to_html_raises_on_empty_value_without_tag(self):
        self.assertEqual(LeafNode(None, "").to_html(), "")  # pyright: ignore[reportArgumentType]

    def test_to_html_without_tag_returns_value(self):
        self.assertEqual(LeafNode(None, "raw").to_html(), "raw")  # pyright: ignore[reportArgumentType]

    def test_to_html_with_empty_tag_returns_value(self):
        self.assertEqual(LeafNode("", "raw").to_html(), "raw")

    def test_to_html_without_tag_ignores_props(self):
        self.assertEqual(LeafNode(None, "raw", {"class": "a"}).to_html(), "raw")  # pyright: ignore[reportArgumentType]

    def test_to_html_with_tag_and_no_props(self):
        self.assertEqual(LeafNode("p", "x").to_html(), "<p>x</p>")

    def test_to_html_with_tag_and_props(self):
        self.assertEqual(
            LeafNode("a", "click", {"href": "/x"}).to_html(),
            '<a href="/x">click</a>',
        )

    def test_to_html_does_not_escape_value(self):
        self.assertEqual(LeafNode("p", "<b>&</b>").to_html(), "<p><b>&</b></p>")

    def test_to_html_keeps_whitespace_value(self):
        self.assertEqual(LeafNode("p", " ").to_html(), "<p> </p>")

    def test_repr_without_props(self):
        self.assertEqual(repr(LeafNode("p", "x")), "LeafNode(p, x, None)")

    def test_repr_with_props(self):
        node = LeafNode("a", "click", {"href": "/x"})
        self.assertEqual(repr(node), "LeafNode(a, click, {'href': '/x'})")

    def test_repr_with_none_tag_and_value(self):
        node = LeafNode(None, None)  # pyright: ignore[reportArgumentType]
        self.assertEqual(repr(node), "LeafNode(None, None, None)")


class TestParentNode(unittest.TestCase):
    def test_to_html_with_children(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(parent_node.to_html(), "<div><span>child</span></div>")

    def test_to_html_with_grandchildren(self):
        grandchild_node = LeafNode("b", "grandchild")
        child_node = ParentNode("span", [grandchild_node])
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(
            parent_node.to_html(),
            "<div><span><b>grandchild</b></span></div>",
        )

    def test_is_html_node(self):
        self.assertIsInstance(ParentNode("div", [LeafNode("p", "x")]), HTMLNode)

    def test_value_is_always_none(self):
        node = ParentNode("div", [LeafNode("p", "x")])
        self.assertIsNone(node.value)

    def test_missing_children_argument_is_rejected(self):
        with self.assertRaises(TypeError):
            ParentNode("div")  # pyright: ignore[reportCallIssue]

    def test_missing_tag_argument_is_rejected(self):
        with self.assertRaises(TypeError):
            ParentNode(children=[LeafNode("p", "x")])  # pyright: ignore[reportCallIssue]

    def test_init_sets_attributes(self):
        child = LeafNode("p", "x")
        props = {"class": "a"}
        node = ParentNode("div", [child], props)
        self.assertEqual(node.tag, "div")
        self.assertEqual(node.children, [child])
        self.assertEqual(node.props, props)

    def test_props_default_to_none(self):
        self.assertIsNone(ParentNode("div", [LeafNode("p", "x")]).props)

    def test_to_html_raises_on_none_tag(self):
        node = ParentNode(None, [LeafNode("p", "x")])  # pyright: ignore[reportArgumentType]
        with self.assertRaises(ValueError):
            _ = node.to_html()

    def test_to_html_raises_on_empty_tag(self):
        node = ParentNode("", [LeafNode("p", "x")])
        with self.assertRaises(ValueError):
            _ = node.to_html()

    def test_to_html_raises_on_empty_children(self):
        node = ParentNode("div", [])
        with self.assertRaises(ValueError):
            _ = node.to_html()

    def test_to_html_raises_on_none_children(self):
        node = ParentNode("div", None)  # pyright: ignore[reportArgumentType]
        with self.assertRaises(ValueError):
            _ = node.to_html()

    def test_to_html_with_props(self):
        node = ParentNode("div", [LeafNode("p", "x")], {"class": "a", "id": "b"})
        self.assertEqual(node.to_html(), '<div class="a" id="b"><p>x</p></div>')

    def test_to_html_with_multiple_children_keeps_order(self):
        node = ParentNode(
            "div",
            [LeafNode("p", "one"), LeafNode("p", "two"), LeafNode("p", "three")],
        )
        self.assertEqual(
            node.to_html(),
            "<div><p>one</p><p>two</p><p>three</p></div>",
        )

    def test_to_html_with_mixed_leaf_and_parent_children(self):
        node = ParentNode(
            "div",
            [
                LeafNode("p", "before"),
                ParentNode("section", [LeafNode("span", "inside")]),
                LeafNode("p", "after"),
            ],
        )
        self.assertEqual(
            node.to_html(),
            "<div><p>before</p><section><span>inside</span></section><p>after</p></div>",
        )

    def test_to_html_deeply_nested(self):
        node = ParentNode(
            "div",
            [
                ParentNode(
                    "section", [ParentNode("article", [LeafNode("p", "deep")])]
                )
            ],
        )
        self.assertEqual(
            node.to_html(),
            "<div><section><article><p>deep</p></article></section></div>",
        )

    def test_to_html_with_untagged_leaf_child(self):
        node = ParentNode("div", [LeafNode(None, "raw")])  # pyright: ignore[reportArgumentType]
        self.assertEqual(node.to_html(), "<div>raw</div>")

    def test_to_html_propagates_child_not_implemented(self):
        node = ParentNode("div", [HTMLNode(tag="p")])
        with self.assertRaises(NotImplementedError):
            _ = node.to_html()

    def test_to_html_propagates_child_value_error(self):
        node = ParentNode("div", [LeafNode("p", None)])  # pyright: ignore[reportArgumentType]
        with self.assertRaises(ValueError):
            _ = node.to_html()

    def test_to_html_is_repeatable(self):
        node = ParentNode("div", [LeafNode("p", "x")])
        self.assertEqual(node.to_html(), node.to_html())

    def test_children_list_is_stored_by_reference(self):
        children = [LeafNode("p", "x")]
        node = ParentNode("div", children)
        children.append(LeafNode("p", "y"))
        self.assertEqual(node.to_html(), "<div><p>x</p><p>y</p></div>")

    def test_repr_uses_inherited_html_node_repr(self):
        node = ParentNode("div", [LeafNode("p", "x")])
        self.assertEqual(
            repr(node), "HTMLNode(div, None, [LeafNode(p, x, None)], None)"
        )


if __name__ == "__main__":
    _ = unittest.main()
