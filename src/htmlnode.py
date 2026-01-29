from __future__ import annotations


class HTMLNode:
    def __init__(
        self,
        tag: str | None = None,
        value: str | None = None,
        children: list[HTMLNode | None] | None = None,
        props: dict[str, str] | None = None,
    ) -> None:
        self.tag = tag
        self.value = value
        self.children = children
        self.props = props

    def __repr__(self) -> str:
        return f"HTMLNode({self, tag}, {self.value}, {self.children}, {self.props})"

    def to_html(self) -> Never:
        raise NotImplementedError("to_html method not implemented")

    def props_to_html(self) -> str:
        if not self.props:
            return ""
        html_list: list[str] = [f'{k}="{v}"' for k, v in self.props.items()]
        return f" {' '.join(html_list)}"


class LeafNode(HTMLNode):
    VOID_TAGS: set[str] = {"img", "br", "hr", "input", "meta", "link"}
    def __init__(
        self,
        tag: str | None,
        value: str,
        props: dict[str, str] | None = None,
    ) -> None:
        super().__init__(tag, value, None, props)

    def __repr__(self) -> str:
        return f"LeafNode({self.tag}, {self.value}, {self.props})"

    def to_html(self) -> str:
        if self.value is None:
            raise ValueError("invalid LeafNode HTML: no value")
        if not self.tag:
            return self.value
        if self.tag in self.VOID_TAGS:
            return f"<{self.tag}{self.props_to_html()}>"
        return f"<{self.tag}{self.props_to_html()}>{self.value}</{self.tag}>"


class ParentNode(HTMLNode):
    def __init__(
        self,
        tag: str | None,
        children: list[HTMLNode | None] | None,
        props: dict[str, str] | None = None,
    ) -> None:
        super().__init__(tag, None, children, props)

    def __repr__(self) -> str:
        return f"ParentNode({self.tag}, children: {self.children}, {self.props})"

    def to_html(self) -> str:
        if not self.tag:
            raise ValueError("invalid ParentNode HTML: no tag")
        if not self.children:
            raise ValueError("invalid ParentNode HTML: no children")

        children_html: str = ""
        for child in self.children:
            # print(f"Processing child: {child}")
            children_html += child.to_html()
        html_string: str = f"<{self.tag}>{children_html}</{self.tag}>"
        # print(f"\tHTML: {html_string}")
        return html_string
