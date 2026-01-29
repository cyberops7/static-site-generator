import re
from enum import Enum

from htmlnode import HTMLNode, LeafNode, ParentNode
from textnode import TextNode, TextType, text_node_to_html_node


class BlockType(Enum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"


DELIMITERS: dict[TextType, str] = {
    TextType.BOLD: "**",
    TextType.ITALIC: "_",
    TextType.CODE: "`",
}


def block_to_block_type(block: str) -> BlockType:
    if re.match(r"#{1,6} ", block):
        return BlockType.HEADING
    if re.fullmatch(r"```.*```", block, flags=re.DOTALL):
        return BlockType.CODE
    if all(line.startswith(">") for line in block.splitlines()):
        return BlockType.QUOTE
    if all(line.startswith("- ") for line in block.splitlines()):
        return BlockType.UNORDERED_LIST
    if all(re.match(r"\d+. ", line) for line in block.splitlines()):
        return BlockType.ORDERED_LIST
    return BlockType.PARAGRAPH


def extract_markdown_images(text: str) -> list[tuple[str]]:
    # alternate: r"!\[([^\[\]]*)\]\(([^\(\)]*)\)"
    return re.findall(r"!\[(.*?)\]\((.*?)\)", text)


def extract_markdown_links(text: str) -> list[tuple[str]]:
    # alternate: r"(?<!!)\[([^\[\]]*)\]\(([^\(\)]*)\)"
    return re.findall(r"(?<!!)\[(.*?)\]\((.*?)\)", text)


def extract_title(markdown: str) -> str:
    match: Match[str] | None = re.search(r"^#\s* (.*)", markdown, flags=re.MULTILINE)
    if not match:
        raise ValueError("No h1 header found in provided markdown string")
    h1_header = match.group(1).strip()
    return h1_header


def markdown_to_blocks(markdown: str) -> list[str]:
    blocks: list[str] = markdown.split("\n\n")
    stripped_blocks: list[str] = [block.strip() for block in blocks if block != ""]
    return stripped_blocks


def markdown_to_html_node(markdown: str) -> ParentNode:
    blocks: list[str] = markdown_to_blocks(markdown)
    html_nodes: list[HTMLNode] = []
    for block in blocks:
        block_type: BlockType = block_to_block_type(block)
        match block_type:
            case BlockType.PARAGRAPH:
                text = " ".join(block.split("\n"))
                text_nodes: list[TextNode] = text_to_textnodes(text)
                child_nodes: list[LeafNode] = [
                    text_node_to_html_node(text_node) for text_node in text_nodes
                ]
                node: ParentNode = ParentNode(tag="p", children=child_nodes, props=None)
            case BlockType.HEADING:
                parts: list[str] = block.split(" ", 1)
                text_nodes: list[TextNode] = text_to_textnodes(parts[1])
                child_nodes: list[LeafNode] = [
                    text_node_to_html_node(text_node) for text_node in text_nodes
                ]
                node: ParentNode = ParentNode(
                    tag=f"h{len(parts[0])}", children=child_nodes, props=None
                )
            case BlockType.CODE:
                code_text: str = block.lstrip("```\n").rstrip("```")
                text_node: TextNode = TextNode(
                    text=code_text, text_type=TextType.CODE, url=None
                )
                html_node: LeafNode = text_node_to_html_node(text_node)
                node: ParentNode = ParentNode(
                    tag="pre", children=[html_node], props=None
                )
            case BlockType.QUOTE:
                text: str = " ".join(
                    line.lstrip(">").strip() for line in block.split("\n")
                )
                text_nodes: list[TextNode] = text_to_textnodes(text)
                child_nodes: list[LeafNode] = [
                    text_node_to_html_node(text_node) for text_node in text_nodes
                ]
                node: ParentNode = ParentNode(
                    tag="blockquote", children=child_nodes, props=None
                )
            case BlockType.UNORDERED_LIST:
                items: list[str] = block.split("\n")
                parent_nodes: list[ParentNode] = []
                for item in items:
                    text: str = re.sub(r"^- ", "", item)
                    text_nodes: list[TextNode] = text_to_textnodes(text)
                    child_nodes: list[LeafNode] = [
                        text_node_to_html_node(text_node) for text_node in text_nodes
                    ]
                    parent_nodes.append(
                        ParentNode(tag="li", children=child_nodes, props=None)
                    )
                node: ParentNode = ParentNode(
                    tag="ul", children=parent_nodes, props=None
                )
            case BlockType.ORDERED_LIST:
                items: list[str] = block.split("\n")
                parent_nodes: list[ParentNode] = []
                for item in items:
                    text: str = re.sub(r"^\d+\.\s+", "", item)
                    text_nodes: list[TextNode] = text_to_textnodes(text)
                    child_nodes: list[LeafNode] = [
                        text_node_to_html_node(text_node) for text_node in text_nodes
                    ]
                    parent_nodes.append(
                        ParentNode(tag="li", children=child_nodes, props=None)
                    )
                node: ParentNode = ParentNode(
                    tag="ol", children=parent_nodes, props=None
                )
            case _:
                raise ValueError(f"No BlockType matched: {block}")
        html_nodes.append(node)
    parent_node = ParentNode(tag="div", children=html_nodes, props=None)
    return parent_node


def split_nodes_delimiter(
    old_nodes: list[TextNode], delimiter: str, text_type: TextType
) -> list[TextNode | None]:
    new_nodes: list[TextNode | None] = []
    for old_node in old_nodes:
        if old_node.text_type != TextType.TEXT:
            new_nodes.append(old_node)
            continue

        sections: list[str] = old_node.text.split(delimiter)

        if len(sections) % 2 == 0:
            raise ValueError(f"Unable to find matching delimiters in: {old_node.text}")

        split_nodes: list[TextNode] = []
        for index in range(len(sections)):
            if sections[index] == "":
                continue
            if index % 2 == 0:
                split_nodes.append(TextNode(sections[index], TextType.TEXT))
            else:
                split_nodes.append(TextNode(sections[index], text_type))

        new_nodes.extend(split_nodes)

    return new_nodes


def split_nodes_image(old_nodes: list[TextNode]) -> list[TextNode | None]:
    new_nodes: list[TextNode | None] = []
    for old_node in old_nodes:
        if old_node.text_type != TextType.TEXT:
            new_nodes.append(old_node)
            continue
        old_text: str = old_node.text
        images: list[tuple[str]] = extract_markdown_images(old_text)
        if not images:
            new_nodes.append(old_node)
            continue
        print(f"\tImages: {images}")
        for image in images:
            sections: list[str] = old_text.split(f"![{image[0]}]({image[1]})", 1)
            if len(sections) != 2:
                raise ValueError("invalid markdown, image section not closed")
            old_text = sections[1]

            if sections[0] != "":
                new_nodes.append(TextNode(text=sections[0], text_type=TextType.TEXT))

            new_nodes.append(TextNode(text=image[0], text_type=TextType.IMAGE, url=image[1]))

        if old_text != "":
            new_nodes.append(TextNode(old_text, TextType.TEXT))

    return new_nodes


def split_nodes_link(old_nodes) -> list[TextNode | None]:
    new_nodes: list[TextNode | None] = []
    for old_node in old_nodes:
        if old_node.text_type != TextType.TEXT:
            new_nodes.append(old_node)
            continue
        old_text: str = old_node.text
        links: list[tuple[str]] = extract_markdown_links(old_text)
        if not links:
            new_nodes.append(old_node)
            continue
        for link in links:
            sections: list[str] = old_text.split(f"[{link[0]}]({link[1]})", 1)
            if len(sections) != 2:
                raise ValueError("invalid markdown, link section not closed")
            old_text = sections[1]

            split_nodes: list[TextNode | None] = [
                TextNode(text=sections[0], text_type=TextType.TEXT),
                TextNode(text=link[0], text_type=TextType.LINK, url=link[1]),
            ]

            new_nodes.extend(split_nodes)

        if old_text != "":
            new_nodes.append(TextNode(old_text, TextType.TEXT))

    return new_nodes


def text_to_textnodes(text: str) -> list[TextNode]:
    node = TextNode(text=text, text_type=TextType.TEXT, url=None)

    node_list: list[TextNode] = [node]
    for text_type, delimiter in DELIMITERS.items():
        node_list = split_nodes_delimiter(
            old_nodes=node_list, delimiter=delimiter, text_type=text_type
        )

    node_list = split_nodes_image(node_list)
    node_list = split_nodes_link(node_list)

    return node_list
