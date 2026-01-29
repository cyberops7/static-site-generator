import unittest

from parameterized import parameterized

from htmlnode import ParentNode
from markdown import (
    BlockType,
    block_to_block_type,
    extract_markdown_images,
    extract_markdown_links,
    extract_title,
    markdown_to_blocks,
    markdown_to_html_node,
)


class TestMarkdown(unittest.TestCase):
    def test_images_match(self) -> None:
        text: str = "This is text with a ![rick roll](https://i.imgur.com/aKaOqIh.gif) and ![obi wan](https://i.imgur.com/fJRm4Vk.jpeg)"
        images: list[tuple[str]] = extract_markdown_images(text)
        self.assertEqual(
            [
                ("rick roll", "https://i.imgur.com/aKaOqIh.gif"),
                ("obi wan", "https://i.imgur.com/fJRm4Vk.jpeg"),
            ],
            images,
        )

    def test_links_match(self) -> None:
        text: str = "This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)"
        links: list[tuple[str]] = extract_markdown_links(text)
        self.assertEqual(
            [
                ("to boot dev", "https://www.boot.dev"),
                ("to youtube", "https://www.youtube.com/@bootdotdev"),
            ],
            links,
        )

    def test_images_dont_match_links(self) -> None:
        text: str = "This is text with a ![rick roll](https://i.imgur.com/aKaOqIh.gif) and ![obi wan](https://i.imgur.com/fJRm4Vk.jpeg)"
        links: list[tuple[str]] = extract_markdown_links(text)
        self.assertEqual([], links)

    def test_links_dont_match_images(self) -> None:
        text: str = "This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)"
        images: list[tuple[str]] = extract_markdown_images(text)
        self.assertEqual([], images)

    @parameterized.expand(
        [
            ("# Heading", BlockType.HEADING),
            ("###### Heading", BlockType.HEADING),
            ("###missing space", BlockType.PARAGRAPH),
            ("```look at my code```", BlockType.CODE),
            ("```code missing closing backticks", BlockType.PARAGRAPH),
            ("> block\n> quotes\n> are\n> cool", BlockType.QUOTE),
            ("> don't\n forget\n> each\n line", BlockType.PARAGRAPH),
            ("- one\n- two\n- three", BlockType.UNORDERED_LIST),
            ("- one\n- two\n missing", BlockType.PARAGRAPH),
            ("1. numbers\n2. are\n3. cool\n4. too", BlockType.ORDERED_LIST),
            ("1. numbers\n1. are\n1. cool\n1. too", BlockType.ORDERED_LIST),
            ("1. numbers\n2. are\n3. cool\n10. too", BlockType.ORDERED_LIST),
            ("1. numbers\n1. are\n1.missing space\n1. too", BlockType.PARAGRAPH),
            ("1. numbers\n1. are\n1. cool\n1 missing period", BlockType.PARAGRAPH),
            ("1. numbers\n1. are\n1. cool\n. missing digit", BlockType.PARAGRAPH),
        ]
    )
    def test_block_to_block_type(
        self, block: str, expected_block_type: BlockType
    ) -> None:
        result: BlockType = block_to_block_type(block)
        self.assertEqual(expected_block_type, result)

    def test_markdown_to_blocks(self) -> None:
        md = """
This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items
"""
        blocks: list[str] = markdown_to_blocks(md)
        self.assertEqual(
            blocks,
            [
                "This is **bolded** paragraph",
                "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                "- This is a list\n- with items",
            ],
        )

    def test_paragraph(self) -> None:
        md = """
This is **bolded** paragraph
text in a p
tag here

"""

        node: ParentNode = markdown_to_html_node(md)
        html: str = node.to_html()
        self.assertEqual(
            html,
            "<div><p>This is <b>bolded</b> paragraph text in a p tag here</p></div>",
        )

    def test_paragraphs(self) -> None:
        md = """
This is **bolded** paragraph
text in a p
tag here

This is another paragraph with _italic_ text and `code` here

"""
        node: ParentNode = markdown_to_html_node(md)
        html: str = node.to_html()
        self.assertEqual(
            html,
            "<div><p>This is <b>bolded</b> paragraph text in a p tag here</p><p>This is another paragraph with <i>italic</i> text and <code>code</code> here</p></div>",
        )

    def test_codeblock(self) -> None:
        md = """
```
This is text that _should_ remain
the **same** even with inline stuff
```
"""
        node: ParentNode = markdown_to_html_node(md)
        html: str = node.to_html()
        self.assertEqual(
            html,
            "<div><pre><code>This is text that _should_ remain\nthe **same** even with inline stuff\n</code></pre></div>",
        )

    def test_lists(self) -> None:
        md = """
- This is a list
- with items
- and _more_ items

1. This is an `ordered` list
2. with items
3. and more items

"""
        node: ParentNode = markdown_to_html_node(md)
        html: str = node.to_html()
        self.assertEqual(
            html,
            "<div><ul><li>This is a list</li><li>with items</li><li>and <i>more</i> items</li></ul><ol><li>This is an <code>ordered</code> list</li><li>with items</li><li>and more items</li></ol></div>",
        )

    def test_headings(self) -> None:
        md = """
# this is an h1

this is paragraph text

## this is an h2
"""
        node: ParentNode = markdown_to_html_node(md)
        html: str = node.to_html()
        self.assertEqual(
            html,
            "<div><h1>this is an h1</h1><p>this is paragraph text</p><h2>this is an h2</h2></div>",
        )

    def test_blockquote(self) -> None:
        md = """
> This is a
> blockquote block

this is paragraph text

"""

        node: ParentNode = markdown_to_html_node(md)
        html: str = node.to_html()
        self.assertEqual(
            html,
            "<div><blockquote>This is a blockquote block</blockquote><p>this is paragraph text</p></div>",
        )

    def test_extract_title(self) -> None:
        markdown: str = "# Hello there!"
        title: str = extract_title(markdown)
        self.assertEqual("Hello there!", title)


if __name__ == "__main__":
    unittest.main()
