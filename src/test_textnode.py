import unittest

from parameterized import parameterized

from textnode import TextNode, TextType, text_node_to_html_node


class TestTextNode(unittest.TestCase):
    def test_eq(self) -> None:
        node = TextNode("This is a text node", TextType.BOLD)
        node2 = TextNode("This is a text node", TextType.BOLD)
        self.assertEqual(node, node2)

    @parameterized.expand(
        [
            ("asdf", TextType.BOLD, None, "asd", TextType.BOLD, None),
            ("asdf", TextType.BOLD, None, "asdf", TextType.CODE, None),
            ("asdf", TextType.BOLD, None, "asdf", TextType.BOLD, "google.com"),
        ],
    )
    def test_not_eq(self, text_1, type_1, url_1, text_2, type_2, url_2) -> None:
        node1 = TextNode(text_1, type_1, url_1)
        node2 = TextNode(text_2, type_2, url_2)
        self.assertNotEqual(node1, node2)


class TestTextNodeToHTMLNode(unittest.TestCase):
    def test_text(self) -> None:
        node = TextNode("This is a text node", TextType.TEXT)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, None)
        self.assertEqual(html_node.value, "This is a text node")

    @parameterized.expand(
        [
            (
                "This is a text node",
                TextType.TEXT,
                None,
                None,
                "This is a text node",
                None,
            ),
            ("Bold", TextType.BOLD, None, "b", "Bold", None),
            ("Italic", TextType.ITALIC, None, "i", "Italic", None),
            ("code()", TextType.CODE, None, "code", "code()", None),
            (
                "link",
                TextType.LINK,
                "https://example.com",
                "a",
                "link",
                {"href": "https://example.com"},
            ),
            (
                "img alt",
                TextType.IMAGE,
                "https://img",
                "img",
                "",
                {"src": "https://img", "alt": "img alt"},
            ),
        ]
    )
    def test_text_node_to_html_node(
        self, text, text_type, url, exp_tag, exp_value, exp_props
    ) -> None:
        node = TextNode(text, text_type, url)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, exp_tag)
        self.assertEqual(html_node.value, exp_value)
        self.assertEqual(html_node.props, exp_props)


if __name__ == "__main__":
    unittest.main()
