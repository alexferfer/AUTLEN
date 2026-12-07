"""Tests públicos E6.1/E6.2: valores, tipos, estructuras y errores."""
import unittest
from src.json_parser import parser


class TestJSON(unittest.TestCase):
    def test_primitives(self):
        for text, expected in [('"hola"', 'hola'), ('12', 12), ('-2.5', -2.5),
                               ('true', True), ('false', False), ('null', None)]:
            with self.subTest(text=text):
                result = parser.parse(text)
                self.assertEqual(result, expected)
                self.assertIs(type(result), type(expected))

    def test_containers(self):
        self.assertEqual(parser.parse('{}'), {})
        self.assertEqual(parser.parse('[]'), [])
        self.assertEqual(parser.parse('{"a": [1, false, null, {"b": "ñ"}]}'),
                         {'a': [1, False, None, {'b': 'ñ'}]})

    def test_duplicate_keys(self):
        with self.assertRaises(ValueError):
            parser.parse('{"a": 1, "a": 2}')
        self.assertEqual(parser.parse('{"a": {"a": 1}}'), {'a': {'a': 1}})

    def test_syntax(self):
        for text in ['', '  ', '{"a":1,}', '[1,]', '{"a" 1}', '{} []', '01', '1e3', '+1', '"a\\n"']:
            with self.subTest(text=text), self.assertRaises(SyntaxError):
                parser.parse(text)

    def test_calls_after_errors(self):
        with self.assertRaises(SyntaxError):
            parser.parse('[1,]')
        self.assertIsNone(parser.parse('null'))
        with self.assertRaises(ValueError):
            parser.parse('{"a":0,"a":1}')
        self.assertEqual(parser.parse('{"a":2}'), {'a': 2})


if __name__ == '__main__':
    unittest.main()
