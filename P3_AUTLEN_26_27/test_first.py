import unittest
from typing import AbstractSet

from src.grammar import Grammar
from src.utils import GrammarFormat


class TestFirst(unittest.TestCase):
    def _check_first(
        self,
        grammar: Grammar,
        input_string: str,
        first_set: AbstractSet[str],
    ) -> None:
        with self.subTest(
            string=f"First({input_string}), expected {first_set}",
        ):
            computed_first = grammar.compute_first(input_string)
            self.assertEqual(computed_first, first_set)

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
        self._check_first(grammar, "E", {'(', 'i'})
        self._check_first(grammar, "T", {'(', 'i'})
        self._check_first(grammar, "X", {'', '+'})
        self._check_first(grammar, "Y", {'', '*'})
        self._check_first(grammar, "", {''})
        self._check_first(grammar, "Y+i", {'+', '*'})
        self._check_first(grammar, "YX", {'+', '*', ''})
        self._check_first(grammar, "YXT", {'+', '*', 'i', '('})

    def test_case2_left_recursion_and_nullable_prefix(self) -> None:
        """Comprueba convergencia con recursion izquierda y propagacion tras prefijo anulable."""
        grammar_str = """
        S -> AB
        A -> Aa
        A -> b
        A ->
        B -> c
        """
        grammar = GrammarFormat.read(grammar_str)
        self._check_first(grammar, "A", {"a", "b", ""})
        self._check_first(grammar, "S", {"a", "b", "c"})
        self._check_first(grammar, "AB", {"a", "b", "c"})

    def test_case3_invalid_symbol_after_non_nullable(self) -> None:
        """Comprueba que se valida toda la cadena aunque el prefijo no sea anulable."""
        grammar = GrammarFormat.read("S -> aB\nB -> b")
        with self.assertRaises(ValueError):
            grammar.compute_first("aZ")
        with self.assertRaises(ValueError):
            grammar.compute_first("a$")

if __name__ == '__main__':
    unittest.main()
