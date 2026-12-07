import unittest
from typing import AbstractSet

from src.grammar import Grammar
from src.utils import GrammarFormat


class TestFollow(unittest.TestCase):
    def _check_follow(
        self,
        grammar: Grammar,
        symbol: str,
        follow_set: AbstractSet[str],
    ) -> None:
        with self.subTest(string=f"Follow({symbol}), expected {follow_set}"):
            computed_follow = grammar.compute_follow(symbol)
            self.assertEqual(computed_follow, follow_set)

    def test_case1(self) -> None:
        """Test Case 1."""
        grammar_str = """
        E -> TX
        X -> +E
        X ->
        T -> iY
        T -> (E)
        Y -> *T
        Y ->
        """

        grammar = GrammarFormat.read(grammar_str)
        self._check_follow(grammar, "E", {'$', ')'})
        self._check_follow(grammar, "T", {'$', ')', '+'})
        self._check_follow(grammar, "X", {'$', ')'})
        self._check_follow(grammar, "Y", {'$', ')', '+'})

    def test_case2_multiple_occurrences_and_trailing_nullable(self) -> None:
        """Comprueba multiples apariciones en una misma regla y sufijos anulables hasta el final."""
        grammar_str = """
        S -> BAB
        A -> a
        B -> b
        B ->
        """
        grammar = GrammarFormat.read(grammar_str)
        self._check_follow(grammar, "S", {"$"})
        self._check_follow(grammar, "A", {"b", "$"})
        self._check_follow(grammar, "B", {"a", "$"})

    def test_case3_mutual_recursion_and_invalid_symbol(self) -> None:
        """Comprueba propagacion en ciclos mutuos y validacion de argumentos no validos."""
        grammar_str = """
        S -> A
        A -> Bc
        B -> Ad
        B ->
        """
        grammar = GrammarFormat.read(grammar_str)
        self._check_follow(grammar, "S", {"$"})
        self._check_follow(grammar, "A", {"$", "d"})
        self._check_follow(grammar, "B", {"c"})
        with self.assertRaises(ValueError):
            grammar.compute_follow("$")

if __name__ == '__main__':
    unittest.main()
