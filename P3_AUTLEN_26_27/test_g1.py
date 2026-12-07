"""Tests públicos E5. Añadid vuestros propios casos."""
import unittest
from src.g1_parser import parser


class TestG1(unittest.TestCase):
    def test_valid_words(self):
        for text in ['c', 'ccc', 'abcc', 'aabbccc', ' a b c c\n']:
            with self.subTest(text=text):
                self.assertIs(parser.parse(text), True)

    def test_counter_constraints(self):
        for text in ['', 'ab', 'aabbcc', 'acc', 'abbccc']:
            with self.subTest(text=text):
                self.assertIs(parser.parse(text), False)

    def test_syntax_and_lexical_errors(self):
        for text in ['abaaabbccc', 'ab?cc', 'cabcc', 'abcc$']:
            with self.subTest(text=text):
                self.assertIs(parser.parse(text), False)

    def test_calls_after_error(self):
        self.assertIs(parser.parse('ab?cc'), False)
        self.assertIs(parser.parse('abcc'), True)
        self.assertIs(parser.parse('abaaabbccc'), False)
        self.assertIs(parser.parse('c'), True)

    def test_boundary_counts_and_whitespace(self):
        """Comprueba casos límite con k = n + 1, k > n + 1 y manejo de espacios/tabuladores."""
        for text in ['\t  c \n', 'aaaabbbbccccc', 'aaabbbcccccc']:
            with self.subTest(text=text):
                self.assertIs(parser.parse(text), True)
        self.assertIs(parser.parse('   \t\n'), False)

    def test_imbalanced_counters_and_order_errors(self):
        """Comprueba desequilibrios en contadores (a!=b o k==n), mayúsculas y sufijos inválidos."""
        for text in ['aabccc', 'bccc', 'aaabbbccc', 'ABCC', 'abcca']:
            with self.subTest(text=text):
                self.assertIs(parser.parse(text), False)


if __name__ == '__main__':
    unittest.main()
