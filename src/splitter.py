from textnode import TextNode, TextType


def split_nodes_delimiter(
    old_nodes: list[TextNode], delimiter: str, text_type: TextType
) -> list[TextNode]:

    new_nodes: list[TextNode] = []
    for node in old_nodes:
        if node.text_type is not TextType.PLAIN_TEXT:
            new_nodes.append(node)
        if node.text.count(delimiter) % 2 != 0:
            raise Exception("delimiters are odd, this mean that a delimiter is missing")
        splitted_text = node.text.split(delimiter)
        acc: list[TextNode] = []
        for idx, t in enumerate(splitted_text):
            if idx % 2 == 0:
                nn = TextNode(t, TextType.PLAIN_TEXT)
                acc.append(nn)
            else:
                nn = TextNode(t, text_type)
                acc.append(nn)
        new_nodes.extend(acc)

    return new_nodes
