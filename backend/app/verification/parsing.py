"""Shared, inert-source parser envelope."""

import ast
import io
import tokenize

MAX_SOURCE_BYTES = 16_384
MAX_TOKENS = 2048
MAX_GROUP_DEPTH = 48
MAX_AST_NODES = 2048
MAX_AST_DEPTH = 64


class SourceLimit(ValueError):
    """Input exceeded a preflight or parsed-tree limit."""


def parse_source(source: str) -> ast.Module:
    if len(source) > MAX_SOURCE_BYTES or len(source.encode("utf-8")) > MAX_SOURCE_BYTES:
        raise SourceLimit("Source byte limit exceeded.")
    depth = 0
    try:
        for index, token in enumerate(tokenize.generate_tokens(io.StringIO(source).readline)):
            if index >= MAX_TOKENS:
                raise SourceLimit("Source token limit exceeded.")
            if token.type == tokenize.OP:
                if token.string in ("(", "[", "{"):
                    depth += 1
                    if depth > MAX_GROUP_DEPTH:
                        raise SourceLimit("Source nesting limit exceeded.")
                elif token.string in (")", "]", "}"):
                    depth = max(0, depth - 1)
    except tokenize.TokenError:
        # The parser reports ordinary malformed syntax within the envelope.
        pass
    tree = ast.parse(source)
    pending: list[tuple[ast.AST, int]] = [(tree, 1)]
    count = 0
    while pending:
        node, level = pending.pop()
        count += 1
        if count > MAX_AST_NODES or level > MAX_AST_DEPTH:
            raise SourceLimit("Parsed tree limit exceeded.")
        pending.extend((child, level + 1) for child in ast.iter_child_nodes(node))
    return tree
