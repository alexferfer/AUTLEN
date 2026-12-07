"""Tests públicos E6.1/E6.2: valores, tipos, estructuras y errores."""
import json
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

    def test_e6_1_edge_primitives_and_types(self):
        """(6.1) Comprueba cadena vacía, Unicode y distinción exacta int/float en ceros y negativos."""
        cases = [
            ('""', ''),
            ('"café con ñ"', 'café con ñ'),
            ('0', 0),
            ('-0', 0),
            ('0.0', 0.0),
            ('-0.75', -0.75),
        ]
        for text, expected in cases:
            with self.subTest(text=text):
                result = parser.parse(text)
                self.assertEqual(result, expected)
                self.assertIs(type(result), type(expected))

    def test_e6_1_deep_nesting_and_whitespace(self):
        """(6.1) Comprueba anidamiento complejo, orden en arrays y espacios/tabuladores frente a json.loads."""
        text = '\n\t[{"k": [1, {}, []], "ok": true}, {"k": {"inner": -42.5, "vacio": null}}]\r\n'
        self.assertEqual(parser.parse(text), json.loads(text))

    def test_e6_2_nested_and_empty_duplicate_keys(self):
        """(6.2) Comprueba ValueError en claves duplicadas anidadas o vacías y permite claves repetidas en objetos hermanos."""
        for text in ['{"x": {"k": 1, "k": 2}}', '[{"a": 1}, {"b": 2, "b": 3}]', '{"": 1, "": 2}']:
            with self.subTest(text=text), self.assertRaises(ValueError):
                parser.parse(text)
        self.assertEqual(parser.parse('[{"a": 1}, {"a": 2}]'), [{'a': 1}, {'a': 2}])

    def test_e6_2_malformed_tokens_and_delimiters(self):
        """(6.2) Comprueba SyntaxError en decimales incompletos, mayúsculas, comillas simples, delimitadores y control en cadenas."""
        invalid_cases = [
            '.5',
            '1.',
            '-01',
            'True',
            'NULL',
            "'hola'",
            '[1 2]',
            '[1,,2]',
            '{"a": [1, 2}',
            '"linea1\nlinea2"',
        ]
        for text in invalid_cases:
            with self.subTest(text=text), self.assertRaises(SyntaxError):
                parser.parse(text)


if __name__ == '__main__':
    unittest.main()