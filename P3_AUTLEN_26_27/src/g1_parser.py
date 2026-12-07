"""Ejercicio 5: contadores como atributos sintetizados."""
import sys
from .g1_lexer import tokens, new_lexer
from .parser_support import Parser, syntax_error


def p_language(p):
    'Language : A B C'
    # TODO: completar las acciones semánticas.
    raise NotImplementedError("Completar p_language")


def p_a(p):
    """A : a A
         | empty"""
    # TODO: completar las acciones semánticas.
    raise NotImplementedError("Completar p_a")


def p_b(p):
    """B : b B
         | empty"""
    # TODO: completar las acciones semánticas.
    raise NotImplementedError("Completar p_b")


def p_c(p):
    """C : c C
         | empty"""
    # Ejemplo suministrado: contar las c.
    p[0] = 1 + p[2] if len(p) == 3 else 0


def p_empty(p):
    'empty :'
    p[0] = 0


def p_error(token):
    syntax_error(token)


# Infraestructura suministrada: no modificar.
parser = Parser(sys.modules[__name__], new_lexer, 'Language', invalid_is_false=True)
