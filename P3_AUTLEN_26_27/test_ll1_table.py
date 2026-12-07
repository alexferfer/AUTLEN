"""Ejercicio 4: comprobaciones de tabla independientes de analyze."""
import unittest
from src.utils import GrammarFormat


class TestLL1Table(unittest.TestCase):
    def test_cells_and_empty_production(self):
        grammar = GrammarFormat.read('S -> aS\nS ->')
        table = grammar.get_ll1_table()
        self.assertIsNotNone(table)
        self.assertEqual(table.cells, {'S': {'a': 'aS', '$': ''}})

    def test_missing_cell_is_none(self):
        grammar = GrammarFormat.read('S -> aA\nA -> b')
        table = grammar.get_ll1_table()
        self.assertIsNotNone(table)
        self.assertEqual(table.cells['S']['a'], 'aA')
        self.assertIsNone(table.cells['S']['b'])
        self.assertIsNone(table.cells['S']['$'])
        self.assertEqual(table.cells['A']['b'], 'b')

    def test_first_first_conflict(self):
        grammar = GrammarFormat.read('S -> aA\nS -> aB\nA -> b\nB -> c')
        self.assertIsNone(grammar.get_ll1_table())

    def test_first_follow_conflict(self):
        grammar = GrammarFormat.read('S -> Aa\nA -> a\nA ->')
        self.assertIsNone(grammar.get_ll1_table())

    def test_nullable_follow_conflict_via_chain(self):
        """Comprueba deteccion de conflicto FIRST/FOLLOW propagado a traves de simbolos anulables."""
        grammar = GrammarFormat.read(
            "S -> ABa\n"
            "A -> b\n"
            "A ->\n"
            "B -> a\n"
            "B ->"
        )
        # B puede ser vacio, por lo que 'a' esta en FOLLOW(A) y entra en conflicto con FIRST(Ba)
        self.assertIsNone(grammar.get_ll1_table())

    def test_left_recursive_grammar_is_not_ll1(self):
        """Comprueba que una gramatica con recursion izquierda directa no es LL(1)."""
        grammar = GrammarFormat.read(
            "E -> E+T\n"
            "E -> T\n"
            "T -> i"
        )
        self.assertFalse(grammar.is_ll1())
        self.assertIsNone(grammar.get_ll1_table())

if __name__ == '__main__':
    unittest.main()
