from miniml.nodes import (
    BinOp, DataStmt, FeaturesStmt, ModelStmt, Number, Program, SplitStmt, TargetStmt,
)


def label(node) -> str:
    match node:
        case Program():
            return "Program"
        case DataStmt():
            return f"DataStmt  path={node.path!r}"
        case FeaturesStmt():
            return f"FeaturesStmt  names={node.names}"
        case TargetStmt():
            return f"TargetStmt  name={node.name!r}"
        case ModelStmt():
            return f"ModelStmt  name={node.name!r}"
        case BinOp():
            return f"BinOp {node.op!r}"
        case Number():
            return f"Number {node.value}"
        case _:
            return type(node).__name__


def children(node) -> list[tuple[str, object]]:
    match node:
        case Program():
            return [(label(s), s) for s in node.statements]
        case SplitStmt():
            return [(f"test_size = {label(node.test_size)}", node.test_size)]
        case ModelStmt():
            return [(f"{k} = {label(v)}", v) for k, v in node.params.items()]
        case BinOp():
            return [(label(node.left), node.left), (label(node.right), node.right)]
        case _:
            return []


PRECEDENCE = {"+": 1, "-": 1, "*": 2, "/": 2}


def expr_text(expr) -> str:
    if isinstance(expr, Number):
        return str(expr.value)
    p = PRECEDENCE[expr.op]
    left, right = expr_text(expr.left), expr_text(expr.right)
    if isinstance(expr.left, BinOp) and PRECEDENCE[expr.left.op] < p:
        left = f"({left})"
    if isinstance(expr.right, BinOp) and (
        PRECEDENCE[expr.right.op] < p or (PRECEDENCE[expr.right.op] == p and expr.op in "-/")
    ):
        right = f"({right})"
    return f"{left} {expr.op} {right}"


def format_ast(node) -> str:
    lines = [label(node)]

    def walk(parent, prefix: str) -> None:
        kids = children(parent)
        for i, (text, child) in enumerate(kids):
            last = i == len(kids) - 1
            lines.append(prefix + ("└── " if last else "├── ") + text)
            walk(child, prefix + ("    " if last else "│   "))

    walk(node, "")
    return "\n".join(lines)
