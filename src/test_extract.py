import unittest

from markdown import extract_markdown_images, extract_markdown_links


class TestExtract(unittest.TestCase):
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
