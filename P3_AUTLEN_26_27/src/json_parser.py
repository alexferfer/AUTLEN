"""Ejercicio 6: JSON simplificado, construido mediante atributos sintetizados."""
import sys
from .json_lexer import tokens, literals, new_lexer
from .parser_support import Parser, syntax_error


def p_value_string(p):
    'value : STRING'
    # Ejemplo resuelto: el lexer ya ha retirado las comillas.
    p[0] = p[1]


def p_value_number(p):
    'value : NUMBER'
    # TODO: completar las acciones semánticas.
    raise NotImplementedError("Completar p_value_number")


def p_value_boolean(p):
    """value : TRUE
             | FALSE"""
    # TODO: completar las acciones semánticas.
    raise NotImplementedError("Completar p_value_boolean")


def p_value_null(p):
    'value : NULL'
    # TODO: completar las acciones semánticas.
    raise NotImplementedError("Completar p_value_null")


def p_value_container(p):
    """value : object
             | array"""
    # TODO: completar las acciones semánticas.
    raise NotImplementedError("Completar p_value_container")


def p_object(p):
    """object : '{' '}'
              | '{' members '}'"""
    # TODO: completar las acciones semánticas.
    raise NotImplementedError("Completar p_object")


def p_members(p):
    """members : pair
               | members ',' pair"""
    # TODO: completar las acciones semánticas.
    raise NotImplementedError("Completar p_members")


def p_pair(p):
    "pair : STRING ':' value"
    # TODO: completar las acciones semánticas.
    raise NotImplementedError("Completar p_pair")


def p_array(p):
    """array : '[' ']'
             | '[' elements ']'"""
    # TODO: completar las acciones semánticas.
    raise NotImplementedError("Completar p_array")


def p_elements(p):
    """elements : value
                | elements ',' value"""
    # TODO: completar las acciones semánticas.
    raise NotImplementedError("Completar p_elements")


def p_error(token):
    syntax_error(token)


# Infraestructura suministrada: no modificar.
parser = Parser(sys.modules[__name__], new_lexer, 'value')
