from dataclasses import dataclass

from miniml.frontend.ast_printer import expr_text
from miniml.nodes import BinOp, Expr, Number


@dataclass
class Symbol:
    name: str
    kind: str   # dataset | feature | target | split | model | param
    type: str
    value: object = None
    line: int = 0


class SymbolTable:
    def __init__(self):
        self.symbols: dict[str, Symbol] = {}
        self.columns: list[str] | None = None
        self.warnings: list[str] = []
        self.trained = False
        self.predicted = False

    def define(self, key: str, symbol: Symbol) -> None:
        self.symbols[key] = symbol

    def lookup(self, key: str) -> Symbol | None:
        return self.symbols.get(key)

    def __contains__(self, key: str) -> bool:
        return key in self.symbols

    def of_kind(self, kind: str) -> list[Symbol]:
        return [s for s in self.symbols.values() if s.kind == kind]

    def _name(self, key: str) -> str | None:
        symbol = self.lookup(key)
        return symbol.name if symbol else None

    @property
    def dataset(self) -> str | None:
        return self._name("dataset")

    @property
    def features(self) -> list[str]:
        return [s.name for s in self.of_kind("feature")]

    @property
    def target(self) -> str | None:
        return self._name("target")

    @property
    def model(self) -> str | None:
        return self._name("model")

    @property
    def params(self) -> dict[str, Expr]:
        return {s.name: s.value for s in self.of_kind("param")}

    @property
    def test_size(self) -> Expr | None:
        symbol = self.lookup("split")
        return symbol.value if symbol else None

    def dump(self) -> str:
        headers = ("NAME", "KIND", "TYPE", "VALUE", "LINE")
        rows = [
            (s.name, s.kind, s.type, _show(s.value), str(s.line))
            for s in self.symbols.values()
        ]
        widths = [max([len(h)] + [len(r[i]) for r in rows]) for i, h in enumerate(headers)]
        fmt = "  ".join(f"{{:<{w}}}" for w in widths)
        lines = [fmt.format(*headers), fmt.format(*("-" * w for w in widths))]
        lines += [fmt.format(*row) for row in rows]
        if self.warnings:
            lines += ["", "Warnings:"] + [f"  {w}" for w in self.warnings]
        return "\n".join(lines)


def _show(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, (Number, BinOp)):
        return expr_text(value)
    return str(value)
