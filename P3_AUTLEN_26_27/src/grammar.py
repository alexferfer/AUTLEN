from __future__ import annotations

from collections import deque
from typing import AbstractSet, Collection, MutableSet, Optional, Dict, List


class RepeatedCellError(Exception):
    """Exception for repeated cells in LL(1) tables."""


class SyntaxError(Exception):
    """Exception for parsing errors."""


class Grammar:
    """
    Class that represents a grammar.

    Args:
        terminals: Terminal symbols of the grammar.
        non_terminals: Non terminal symbols of the grammar.
        productions: Dictionary with the production rules for each non terminal
          symbol of the grammar.
        axiom: Axiom of the grammar.

    """

    def __init__(
        self,
        terminals: AbstractSet[str],
        non_terminals: AbstractSet[str],
        productions: Dict[str, List[str]],
        axiom: str,
    ) -> None:
        if terminals & non_terminals:
            raise ValueError(
                "Intersection between terminals and non terminals "
                "must be empty.",
            )

        if axiom not in non_terminals:
            raise ValueError(
                "Axiom must be included in the set of non terminals.",
            )

        if non_terminals != set(productions.keys()):
            raise ValueError(
                "Set of non-terminals and productions keys should be equal."
            )

        for nt, rhs in productions.items():
            if not rhs:
                raise ValueError(
                    f"No production rules for non terminal symbol {nt} "
                )
            for r in rhs:
                for s in r:
                    if (
                        s not in non_terminals
                        and s not in terminals
                    ):
                        raise ValueError(
                            f"Invalid symbol {s}.",
                        )

        self.terminals = terminals
        self.non_terminals = non_terminals
        self.productions = productions
        self.axiom = axiom

        self._first_nt: Dict[str, MutableSet[str]] = self._precompute_first()
        self._follow_nt: Dict[str, MutableSet[str]] = self._precompute_follow()

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}("
            f"terminals={self.terminals!r}, "
            f"non_terminals={self.non_terminals!r}, "
            f"axiom={self.axiom!r}, "
            f"productions={self.productions!r})"
        )

    def _first_of_sequence(
        self,
        sentence: str,
        first_map: Dict[str, MutableSet[str]],
    ) -> MutableSet[str]:
        """Helper to compute FIRST of a validated sequence using a given map."""
        if sentence == "":
            return {""}

        result: MutableSet[str] = set()
        all_nullable = True

        for symbol in sentence:
            if symbol in self.terminals:
                result.add(symbol)
                all_nullable = False
                break

            sym_first = first_map[symbol]
            result.update(sym_first - {""})
            if "" not in sym_first:
                all_nullable = False
                break

        if all_nullable:
            result.add("")

        return result

    def _precompute_first(self) -> Dict[str, MutableSet[str]]:
        """Fixed-point computation of FIRST sets for all non-terminals."""
        first_map: Dict[str, MutableSet[str]] = {
            nt: set() for nt in self.non_terminals
        }

        changed = True
        while changed:
            changed = False
            for nt, rhs_list in self.productions.items():
                for rhs in rhs_list:
                    rhs_first = self._first_of_sequence(rhs, first_map)
                    before = len(first_map[nt])
                    first_map[nt].update(rhs_first)
                    if len(first_map[nt]) > before:
                        changed = True

        return first_map

    def _precompute_follow(self) -> Dict[str, MutableSet[str]]:
        """Fixed-point computation of FOLLOW sets for all non-terminals."""
        follow_map: Dict[str, MutableSet[str]] = {
            nt: set() for nt in self.non_terminals
        }
        follow_map[self.axiom].add("$")

        changed = True
        while changed:
            changed = False
            for lhs, rhs_list in self.productions.items():
                for rhs in rhs_list:
                    for idx, symbol in enumerate(rhs):
                        if symbol not in self.non_terminals:
                            continue

                        suffix = rhs[idx + 1 :]
                        suffix_first = self._first_of_sequence(
                            suffix, self._first_nt
                        )

                        before = len(follow_map[symbol])
                        follow_map[symbol].update(suffix_first - {""})
                        if "" in suffix_first:
                            follow_map[symbol].update(follow_map[lhs])

                        if len(follow_map[symbol]) > before:
                            changed = True

        return follow_map

    def compute_first(self, sentence: str) -> AbstractSet[str]:
        """
        Method to compute the first set of a string.

        Args:
            sentence: string whose first set is to be computed.

        Returns:
            First set of sentence.
        """
        valid_symbols = self.terminals | self.non_terminals
        for symbol in sentence:
            if symbol not in valid_symbols:
                raise ValueError(f"Invalid symbol {symbol!r} in sentence.")

        return set(self._first_of_sequence(sentence, self._first_nt))

    def compute_follow(self, symbol: str) -> AbstractSet[str]:
        """
        Method to compute the follow set of a non-terminal symbol.

        Args:
            symbol: non-terminal whose follow set is to be computed.

        Returns:
            Follow set of symbol.
        """
        if symbol not in self.non_terminals:
            raise ValueError(f"Symbol {symbol!r} is not a non-terminal.")

        return set(self._follow_nt[symbol])

    def get_ll1_table(self) -> Optional[LL1Table]:
        """
        Method to compute the LL(1) table.

        Returns:
            LL(1) table for the grammar, or None if the grammar is not LL(1).
        """
        table = LL1Table(self.non_terminals, self.terminals | {"$"})

        for nt, rhs_list in self.productions.items():
            for rhs in rhs_list:
                rhs_first = self.compute_first(rhs)
                for terminal in rhs_first - {""}:
                    try:
                        table.add_cell(nt, terminal, rhs)
                    except RepeatedCellError:
                        return None

                if "" in rhs_first:
                    for terminal in self.compute_follow(nt):
                        try:
                            table.add_cell(nt, terminal, rhs)
                        except RepeatedCellError:
                            return None

        return table

    def is_ll1(self) -> bool:
        return self.get_ll1_table() is not None


class LL1Table:
    """
    LL1 table. Initially all cells are set to None (empty). Table cells
    must be filled by calling the method add_cell.

    Args:
        non_terminals: Set of non terminal symbols.
        terminals: Set of terminal symbols.

    """

    def __init__(
        self,
        non_terminals: AbstractSet[str],
        terminals: AbstractSet[str],
    ) -> None:

        if terminals & non_terminals:
            raise ValueError(
                "Intersection between terminals and non terminals "
                "must be empty.",
            )

        self.terminals: AbstractSet[str] = terminals
        self.non_terminals: AbstractSet[str] = non_terminals
        self.cells: Dict[str, Dict[str, Optional[str]]] = {
            nt: {t: None for t in terminals} for nt in non_terminals
        }

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}("
            f"terminals={self.terminals!r}, "
            f"non_terminals={self.non_terminals!r}, "
            f"cells={self.cells!r})"
        )

    def add_cell(self, non_terminal: str, terminal: str, cell_body: str) -> None:
        """
        Adds a cell to an LL(1) table.

        Args:
            non_terminal: Non termial symbol (row)
            terminal: Terminal symbol (column)
            cell_body: content of the cell

        Raises:
            RepeatedCellError: if trying to add a cell already filled.
        """
        if non_terminal not in self.non_terminals:
            raise ValueError(
                "Trying to add cell for non terminal symbol not included "
                "in table.",
            )
        if terminal not in self.terminals:
            raise ValueError(
                "Trying to add cell for terminal symbol not included "
                "in table.",
            )
        if not all(x in self.terminals | self.non_terminals for x in cell_body):
            raise ValueError(
                "Trying to add cell whose body contains elements that are "
                "not either terminals nor non terminals.",
            )
        if self.cells[non_terminal][terminal] is not None:
            raise RepeatedCellError(
                f"Repeated cell ({non_terminal}, {terminal}).")
        else:
            self.cells[non_terminal][terminal] = cell_body

    def analyze(self, input_string: str, start: str) -> ParseTree:
        """
        Method to analyze a string using the LL(1) table.

        Args:
            input_string: string to analyze.
            start: initial symbol.

        Returns:
            Complete derivation tree. Epsilon leaves have root ""; the end marker
            "$" is not a tree node. input_string includes one trailing "$".

        Raises:
            SyntaxError: if the input string is not syntactically correct.
        """
        if start not in self.non_terminals:
            raise ValueError(f"Start symbol {start!r} is not a non-terminal.")

        if "$" not in self.terminals:
            raise SyntaxError("End marker '$' is not defined in table.")

        if (
            not input_string.endswith("$")
            or input_string.count("$") != 1
        ):
            raise SyntaxError(
                "Input string must contain exactly one '$' at the end."
            )

        for ch in input_string:
            if ch not in self.terminals:
                raise SyntaxError(f"Unknown terminal symbol {ch!r}.")

        root = ParseTree(start)
        stack: List[tuple[str, Optional[ParseTree]]] = [
            ("$", None),
            (start, root),
        ]
        pos = 0

        while stack:
            top_symbol, top_node = stack.pop()
            lookahead = input_string[pos]

            if top_symbol in self.terminals:
                if top_symbol == lookahead:
                    pos += 1
                else:
                    raise SyntaxError(
                        f"Expected {top_symbol!r}, got {lookahead!r}."
                    )
            elif top_symbol in self.non_terminals:
                production = self.cells[top_symbol].get(lookahead)
                if production is None:
                    raise SyntaxError(
                        f"No rule for ({top_symbol!r}, {lookahead!r})."
                    )

                assert top_node is not None
                if production == "":
                    top_node.add_children([ParseTree("")])
                else:
                    children = [ParseTree(sym) for sym in production]
                    top_node.add_children(children)
                    for sym, child_node in reversed(
                        list(zip(production, children))
                    ):
                        stack.append((sym, child_node))
            else:
                raise SyntaxError(f"Unexpected stack symbol {top_symbol!r}.")

        if pos != len(input_string):
            raise SyntaxError("Input was not completely consumed.")

        return root


class ParseTree():
    """
    Parse Tree.

    Args:
        root: root node of the tree.
        children: list of children, which are also ParseTree objects.
    """
    def __init__(self, root: str, children: Optional[Collection[ParseTree]] = None) -> None:
        self.root = root
        self.children = list(children) if children is not None else []

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}({self.root!r}: {self.children})"
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, type(self)):
            return NotImplemented
        return (
            self.root == other.root
            and len(self.children) == len(other.children)
            and all([x.__eq__(y) for x, y in zip(self.children, other.children)])
        )

    def add_children(self, children: Collection[ParseTree]) -> None:
        self.children = list(children) if children is not None else []