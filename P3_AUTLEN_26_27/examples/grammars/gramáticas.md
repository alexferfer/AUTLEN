# Chuleta Práctica de Examen — Práctica 3 (AUTLEN)

## 1. Protocolo en el Laboratorio (Primeros 3 minutos)

1. **Descarga de Moodle** el material base de la práctica (`src/utils.py`, `src/g1_lexer.py`, `src/json_lexer.py`, `src/parser_support.py`, `demo.py`, `requirements.txt`, `examples/`) y vuestra entrega (`P3_AUTLEN_26_27_GXXXX_PYY.zip`).
2. **Copia vuestros ficheros** (`src/grammar.py`, `src/g1_parser.py`, `src/json_parser.py` y todos los `test_*.py`) dentro de la carpeta del material base, sobrescribiendo las plantillas.
3. **Prepara el entorno virtual e instala PLY:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   ```
4. **Comprueba que todo pasa antes de empezar:**
   ```bash
   # Todos los tests (LL(1) + LALR)
   python3 -m unittest discover -v

   # Solo bloque LL(1) (Ejercicios 1-4)
   python3 -m unittest -v test_analyze test_first test_follow test_ll1_table test_contracts

   # Solo bloque LALR (Ejercicios 5 y 6)
   python3 -m unittest -v test_g1 test_json test_json_examples
   ```

---

## 2. Cómo usar `demo.py` y ejecutar pruebas rápidas desde consola

* **Analizar una gramática LL(1) desde archivo y ver FIRST, FOLLOW, tabla y árbol:**
  ```bash
  python3 demo.py examples/grammars/expressions.txt "i*i+i$"
  ```
* **Pasar una gramática LL(1) directamente como texto entre comillas:**
  ```bash
  python3 demo.py $'S -> aS\nS ->' "aa$"
  ```
* **Comprobar el parser G1 (Ejercicio 5) con una cadena:**
  ```bash
  python3 demo.py --g1 "aabbccc"
  ```
* **Comprobar el parser JSON (Ejercicio 6) con una cadena o un archivo:**
  ```bash
  python3 demo.py --json '{"a": [1, true, null]}'
  python3 demo.py --json examples/json/movies.json
  ```
* **Ejecutar un único test concreto que acabes de escribir:**
  ```bash
  python3 -m unittest -v test_json.TestJSON.test_examen
  ```
* **Ejecutar una consulta rápida en Python desde la terminal (sin tocar ficheros):**
  ```bash
  python3 -c "from src.utils import GrammarFormat; g = GrammarFormat.read('S -> aS\nS ->'); print(g.compute_first('S'), g.compute_follow('S'), g.is_ll1())"
  ```

---

## 3. Modificaciones típicas en `src/g1_parser.py` (Ejercicio 5)

*(Recuerda: en `p_language`, `p[1]` = nº de `a`, `p[2]` = nº de `b`, `p[3]` = nº de `c`).*

### Caso 5.1 — Cambiar la condición a $L = \{a^n b^n c^n \mid n \ge 0\}$ (tres bloques iguales)
```python
def p_language(p):
    'Language : A B C'
    p[0] = (p[1] == p[2] == p[3])
```

### Caso 5.2 — Exigir al menos una `a` ($n \ge 1$) y que $k = 2n$
```python
def p_language(p):
    'Language : A B C'
    p[0] = (p[1] >= 1) and (p[1] == p[2]) and (p[3] == 2 * p[1])
```

### Caso 5.3 — Relación aditiva $L = \{a^n b^m c^{n+m} \mid n, m \ge 0\}$
```python
def p_language(p):
    'Language : A B C'
    p[0] = (p[3] == p[1] + p[2])
```

### Caso 5.4 — Exigir $n > m > k \ge 1$ ($a^n b^m c^k$ estrictamente decreciente)
```python
def p_language(p):
    'Language : A B C'
    p[0] = (p[1] > p[2] > p[3] >= 1)
```

### Caso 5.5 — Exigir que la suma total de caracteres sea par y haya al menos una `'c'`
```python
def p_language(p):
    'Language : A B C'
    p[0] = (p[3] >= 1) and ((p[1] + p[2] + p[3]) % 2 == 0)
```

### Caso 5.6 — Obligar en la gramática a que haya al menos una `'a'` y una `'b'` (no anulables)
```python
def p_a(p):
    """A : a A
         | a"""
    p[0] = 1 + p[2] if len(p) == 3 else 1


def p_b(p):
    """B : b B
         | b"""
    p[0] = 1 + p[2] if len(p) == 3 else 1
```

### Caso 5.7 — Hacer que `A`, `B` y `C` usen recursión izquierda en lugar de derecha
```python
def p_a(p):
    """A : A a
         | empty"""
    p[0] = p[1] + 1 if len(p) == 3 else 0


def p_b(p):
    """B : B b
         | empty"""
    p[0] = p[1] + 1 if len(p) == 3 else 0


def p_c(p):
    """C : C c
         | empty"""
    p[0] = p[1] + 1 if len(p) == 3 else 0
```

### Caso 5.8 — Devolver una tupla `(es_valido, n_a, n_b, n_c)` en lugar de solo `bool`
```python
def p_language(p):
    'Language : A B C'
    valid = (p[1] == p[2]) and (p[3] >= p[1] + 1)
    p[0] = (valid, p[1], p[2], p[3])
```

### Caso 5.9 — Lanzar `ValueError` cuando el orden es correcto pero fallan los contadores
```python
def p_language(p):
    'Language : A B C'
    if not ((p[1] == p[2]) and (p[3] >= p[1] + 1)):
        raise ValueError(f"Contadores inválidos: a={p[1]}, b={p[2]}, c={p[3]}")
    p[0] = True
```

### Caso 5.10 — Que en caso de error sintáctico/léxico lance `SyntaxError` en lugar de devolver `False`
```python
# Sustituir la última línea de src/g1_parser.py:
parser = Parser(sys.modules[__name__], new_lexer, 'Language', invalid_is_false=False)
```

### Caso 5.11 — Añadir una cuarta letra `'d'` al final: $L = \{a^n b^n c^k d^n \mid n \ge 0,\; k \ge n + 1\}$
```python
# 1) En src/g1_lexer.py:
tokens = ('a', 'b', 'c', 'd')
t_d = r'd'

# 2) En src/g1_parser.py:
def p_language(p):
    'Language : A B C D'
    p[0] = (p[1] == p[2] == p[4]) and (p[3] >= p[1] + 1)


def p_d(p):
    """D : d D
         | empty"""
    p[0] = 1 + p[2] if len(p) == 3 else 0
```

### Caso 5.12 — Rechazar espacios en blanco (que `'a b c c'` dé `False`)
```python
# En src/g1_lexer.py, sustituir t_ignore = ' \t\n' por:
t_ignore = ''
```

---

## 4. Modificaciones típicas en `src/json_parser.py` (Ejercicio 6)

### Caso 6.1 — Permitir claves duplicadas en un mismo objeto (sobrescribiendo con la última)
```python
def p_members(p):
    """members : pair
               | members ',' pair"""
    if len(p) == 2:
        key, val = p[1]
        p[0] = {key: val}
    else:
        obj = p[1]
        key, val = p[3]
        obj[key] = val
        p[0] = obj
```

### Caso 6.2 — Permitir claves duplicadas guardando sus valores en una lista
```python
def p_members(p):
    """members : pair
               | members ',' pair"""
    if len(p) == 2:
        key, val = p[1]
        p[0] = {key: val}
    else:
        obj = p[1]
        key, val = p[3]
        if key in obj:
            if isinstance(obj[key], list):
                obj[key].append(val)
            else:
                obj[key] = [obj[key], val]
        else:
            obj[key] = val
        p[0] = obj
```

### Caso 6.3 — Prohibir objetos vacíos `{}` y/o arrays vacíos `[]` (lanzando `SyntaxError`)
```python
def p_object(p):
    """object : '{' members '}'"""
    p[0] = p[2]


def p_array(p):
    """array : '[' elements ']'"""
    p[0] = p[2]
```

### Caso 6.4 — Permitir coma final opcional (*trailing comma*: `[1, 2,]` y `{"a": 1,}`)
```python
def p_object(p):
    """object : '{' '}'
              | '{' members '}'
              | '{' members ',' '}'"""
    p[0] = {} if len(p) == 3 else p[2]


def p_array(p):
    """array : '[' ']'
             | '[' elements ']'
             | '[' elements ',' ']'"""
    p[0] = [] if len(p) == 3 else p[2]
```

### Caso 6.5 — Normalizar claves (ej. pasar todas las claves a minúsculas y prohibir duplicados tras normalizar)
```python
def p_pair(p):
    "pair : STRING ':' value"
    p[0] = (p[1].lower(), p[3])
```

### Caso 6.6 — Prohibir claves vacías `""` en los objetos (lanzando `ValueError`)
```python
def p_pair(p):
    "pair : STRING ':' value"
    if p[1] == "":
        raise ValueError("No se permiten claves vacías")
    p[0] = (p[1], p[3])
```

### Caso 6.7 — Prohibir valores `null` dentro de objetos (permitiéndolos en arrays o en la raíz)
```python
def p_pair(p):
    "pair : STRING ':' value"
    if p[3] is None:
        raise ValueError(f"No se permite valor null en la clave {p[1]!r}")
    p[0] = (p[1], p[3])
```

### Caso 6.8 — Exigir que todos los elementos de un array sean del mismo tipo (lanzando `ValueError` si se mezclan)
```python
def p_elements(p):
    """elements : value
                | elements ',' value"""
    if len(p) == 2:
        p[0] = [p[1]]
    else:
        if type(p[3]) is not type(p[1][0]):
            raise ValueError("Todos los elementos del array deben ser del mismo tipo")
        p[1].append(p[3])
        p[0] = p[1]
```

### Caso 6.9 — Convertir todos los `int` a `float` (o redondear `float` a 2 decimales)
```python
def p_value_number(p):
    'value : NUMBER'
    p[0] = float(p[1])  # o round(p[1], 2)
```

### Caso 6.10 — Sumar todos los valores numéricos del JSON (ignorando strings, bools y null)
```python
def p_value_string(p):
    'value : STRING'
    p[0] = 0


def p_value_number(p):
    'value : NUMBER'
    p[0] = p[1]


def p_value_boolean(p):
    """value : TRUE
             | FALSE"""
    p[0] = 0


def p_value_null(p):
    'value : NULL'
    p[0] = 0


def p_object(p):
    """object : '{' '}'
              | '{' members '}'"""
    p[0] = 0 if len(p) == 3 else p[2]


def p_members(p):
    """members : pair
               | members ',' pair"""
    p[0] = p[1] if len(p) == 2 else p[1] + p[3]


def p_pair(p):
    "pair : STRING ':' value"
    p[0] = p[3]


def p_array(p):
    """array : '[' ']'
             | '[' elements ']'"""
    p[0] = 0 if len(p) == 3 else p[2]


def p_elements(p):
    """elements : value
                | elements ',' value"""
    p[0] = p[1] if len(p) == 2 else p[1] + p[3]
```

### Caso 6.11 — Contar cuántos pares `"clave": valor` hay en todo el JSON
```python
def p_value_string(p):
    'value : STRING'
    p[0] = 0


def p_value_number(p):
    'value : NUMBER'
    p[0] = 0


def p_value_boolean(p):
    """value : TRUE
             | FALSE"""
    p[0] = 0


def p_value_null(p):
    'value : NULL'
    p[0] = 0


def p_object(p):
    """object : '{' '}'
              | '{' members '}'"""
    p[0] = 0 if len(p) == 3 else p[2]


def p_members(p):
    """members : pair
               | members ',' pair"""
    p[0] = p[1] if len(p) == 2 else p[1] + p[3]


def p_pair(p):
    "pair : STRING ':' value"
    p[0] = 1 + p[3]


def p_array(p):
    """array : '[' ']'
             | '[' elements ']'"""
    p[0] = 0 if len(p) == 3 else p[2]


def p_elements(p):
    """elements : value
                | elements ',' value"""
    p[0] = p[1] if len(p) == 2 else p[1] + p[3]
```

### Caso 6.12 — Calcular la profundidad máxima de anidamiento de objetos/arrays (`0` para primitivos, `1` para `{}` o `[]`)
```python
def p_value_string(p):
    'value : STRING'
    p[0] = 0


def p_value_number(p):
    'value : NUMBER'
    p[0] = 0


def p_value_boolean(p):
    """value : TRUE
             | FALSE"""
    p[0] = 0


def p_value_null(p):
    'value : NULL'
    p[0] = 0


def p_object(p):
    """object : '{' '}'
              | '{' members '}'"""
    p[0] = 1 if len(p) == 3 else 1 + p[2]


def p_members(p):
    """members : pair
               | members ',' pair"""
    p[0] = p[1] if len(p) == 2 else max(p[1], p[3])


def p_pair(p):
    "pair : STRING ':' value"
    p[0] = p[3]


def p_array(p):
    """array : '[' ']'
             | '[' elements ']'"""
    p[0] = 1 if len(p) == 3 else 1 + p[2]


def p_elements(p):
    """elements : value
                | elements ',' value"""
    p[0] = p[1] if len(p) == 2 else max(p[1], p[3])
```

### Caso 6.13 — Añadir un nuevo token (ej. `UNDEFINED` que devuelva `'undefined'`)
```python
# 1) En src/json_lexer.py:
tokens = ('STRING', 'NUMBER', 'TRUE', 'FALSE', 'NULL', 'UNDEFINED')
t_UNDEFINED = r'undefined'

# 2) En src/json_parser.py:
def p_value_undefined(p):
    'value : UNDEFINED'
    p[0] = 'undefined'
```

### Caso 6.14 — Permitir usar `;` como separador alternativo a `,` en arrays (`[1; 2, 3]`)
```python
# 1) En src/json_lexer.py:
literals = '{}[]:,;'

# 2) En src/json_parser.py:
def p_elements(p):
    """elements : value
                | elements ',' value
                | elements ';' value"""
    if len(p) == 2:
        p[0] = [p[1]]
    else:
        p[1].append(p[3])
        p[0] = p[1]
```

### Caso 6.15 — Exigir que la raíz del JSON sea siempre un objeto `{...}` o un array `[...]` (rechazar primitivos sueltos)
```python
# Sustituir la última línea de src/json_parser.py:
parser = Parser(sys.modules[__name__], new_lexer, 'object')  # o 'array'
```

---

## 5. Modificaciones y métodos extra en `src/grammar.py` (Ejercicios 1–4)

### Caso 1–4.1 — Imprimir o guardar el conflicto exacto en `get_ll1_table` antes de devolver `None`
```python
    def get_ll1_table(self) -> Optional[LL1Table]:
        table = LL1Table(self.non_terminals, self.terminals | {"$"})

        for nt, rhs_list in self.productions.items():
            for rhs in rhs_list:
                rhs_first = self.compute_first(rhs)
                for terminal in rhs_first - {""}:
                    try:
                        table.add_cell(nt, terminal, rhs)
                    except RepeatedCellError:
                        print(f"Conflicto FIRST/FIRST en ({nt}, {terminal}): {table.cells[nt][terminal]!r} vs {rhs!r}")
                        return None

                if "" in rhs_first:
                    for terminal in self.compute_follow(nt):
                        try:
                            table.add_cell(nt, terminal, rhs)
                        except RepeatedCellError:
                            print(f"Conflicto FIRST/FOLLOW en ({nt}, {terminal}): {table.cells[nt][terminal]!r} vs {rhs!r}")
                            return None

        return table
```

### Caso 1–4.2 — Devolver todos los conflictos `{(nt, terminal): [prod1, prod2, ...]}` en lugar de cortar en el primero
```python
    def find_ll1_conflicts(self) -> Dict[tuple[str, str], List[str]]:
        cell_rules: Dict[tuple[str, str], List[str]] = {}
        for nt, rhs_list in self.productions.items():
            for rhs in rhs_list:
                rhs_first = self.compute_first(rhs)
                targets = set(rhs_first - {""})
                if "" in rhs_first:
                    targets |= self.compute_follow(nt)
                for terminal in targets:
                    cell_rules.setdefault((nt, terminal), []).append(rhs)
        return {k: v for k, v in cell_rules.items() if len(v) > 1}
```

### Caso 1–4.3 — Devolver el conjunto de símbolos anulables de la gramática (añadir dentro de `Grammar`)
```python
    def get_nullable_symbols(self) -> set[str]:
        return {nt for nt, first_set in self._first_nt.items() if "" in first_set}
```

### Caso 1–4.4 — Comprobar si una cadena o símbolo es anulable (añadir dentro de `Grammar`)
```python
    def is_nullable(self, sentence: str) -> bool:
        return "" in self.compute_first(sentence)
```

### Caso 1–4.5 — Calcular los conjuntos directores `SELECT(A -> α)` de una regla (añadir dentro de `Grammar`)
```python
    def compute_select(self, lhs: str, rhs: str) -> AbstractSet[str]:
        if lhs not in self.non_terminals:
            raise ValueError(f"Invalid non-terminal {lhs!r}")
        first_rhs = self.compute_first(rhs)
        if "" in first_rhs:
            return (first_rhs - {""}) | self.compute_follow(lhs)
        return first_rhs
```

### Caso 1–4.6 — Devolver la lista de producciones aplicadas durante `analyze` (añadir dentro de `LL1Table`)
```python
    def analyze_productions(self, input_string: str, start: str) -> list[str]:
        if start not in self.non_terminals:
            raise ValueError(f"Start symbol {start!r} is not a non-terminal.")
        if "$" not in self.terminals or not input_string.endswith("$") or input_string.count("$") != 1:
            raise SyntaxError("Invalid end marker.")
        for ch in input_string:
            if ch not in self.terminals:
                raise SyntaxError(f"Unknown symbol {ch!r}.")

        applied: list[str] = []
        stack: list[str] = ["$", start]
        pos = 0

        while stack:
            top = stack.pop()
            lookahead = input_string[pos]
            if top in self.terminals:
                if top == lookahead:
                    pos += 1
                else:
                    raise SyntaxError(f"Expected {top!r}, got {lookahead!r}.")
            elif top in self.non_terminals:
                prod = self.cells[top].get(lookahead)
                if prod is None:
                    raise SyntaxError(f"No rule for ({top!r}, {lookahead!r}).")
                applied.append(f"{top} -> {prod if prod != '' else 'λ'}")
                for sym in reversed(prod):
                    stack.append(sym)
            else:
                raise SyntaxError(f"Unexpected {top!r}.")

        return applied
```

### Caso 1–4.7 — Reconstruir la palabra generada a partir de un `ParseTree` (añadir dentro de `ParseTree`)
```python
    def yield_word(self) -> str:
        if not self.children:
            return self.root
        return "".join(child.yield_word() for child in self.children)
```

### Caso 1–4.8 — Contar el número de nodos, hojas o altura de un `ParseTree` (añadir dentro de `ParseTree`)
```python
    def size(self) -> int:
        return 1 + sum(child.size() for child in self.children)

    def leaves_count(self) -> int:
        if not self.children:
            return 1
        return sum(child.leaves_count() for child in self.children)

    def height(self) -> int:
        if not self.children:
            return 0
        return 1 + max(child.height() for child in self.children)
```

---

## 6. Plantillas rápidas para escribir un test nuevo en 30 segundos

### En `test_g1.py`
```python
    def test_examen_g1(self):
        self.assertIs(parser.parse("aaabbbcccc"), True)
        self.assertIs(parser.parse("aaabbbccc"), False)
```

### En `test_json.py`
```python
    def test_examen_json(self):
        self.assertEqual(parser.parse('{"k": [1, 2.5, false, null]}'), {'k': [1, 2.5, False, None]})
        with self.assertRaises(ValueError):
            parser.parse('{"k": 1, "k": 2}')
        with self.assertRaises(SyntaxError):
            parser.parse('{"k": }')
```

### En `test_analyze.py` / `test_first.py` / `test_follow.py`
```python
    def test_examen_ll1(self):
        g = GrammarFormat.read("S -> aA\nA -> b\nA ->")
        self.assertEqual(g.compute_first("S"), {"a"})
        self.assertEqual(g.compute_follow("A"), {"$"})
        self.assertTrue(g.is_ll1())
        table = g.get_ll1_table()
        self.assertEqual(
            table.analyze("a$", "S"),
            ParseTree("S", [ParseTree("a"), ParseTree("A", [ParseTree("")])]),
        )
```

# Respuestas Clave al Guion de Clase (`DEMO_CLASE.md`)

## 1. Gramática $S \to aSb \mid \varepsilon$ (`--grammar-text 'S -> aSb; S ->'`)

* **Comando de prueba:**
  ```bash
  python demo.py ll1 --grammar-text 'S -> aSb; S ->' --input '$' 'ab$' 'aabb$' 'aab$' --trace
  ```
* **¿Qué cadenas se aceptan y cuáles se rechazan?**
  * Solo se aceptan las del lenguaje $L = \{a^n b^n \mid n \ge 0\}$ terminadas en `$`.
  * Se aceptan `'$'` ($n=0$), `'ab$'` ($n=1$) y `'aabb$'` ($n=2$).
  * Se rechaza `'aab$'` con `SyntaxError` (`Expected 'b', got '$'`), porque tras leer las dos `'a'` y expandir `S -> ε`, en la pila quedan dos `'b'` pendientes por emparejar pero llega el fin de entrada `'$'`.
* **¿Por qué `FOLLOW(S)` contiene `'b'` y `'$'`?**
  * Contiene **`'$'`** por definición, porque `S` es el axioma (símbolo inicial) de la gramática.
  * Contiene **`'b'`** porque en la producción `S -> aSb`, inmediatamente a la derecha de `S` aparece el terminal `'b'`.

---

## 2. Expresiones y conflictos (`expressions.txt` y `conflict.txt`)

* **Comandos de prueba:**
  ```bash
  python demo.py ll1 --grammar examples/grammars/expressions.txt --input 'i+i*i$' '(i+i)*i$' '(i$' --trace
  python demo.py ll1 --grammar examples/grammars/conflict.txt
  ```
* **Diferencia entre el árbol de `i+i*i$` y el de `(i+i)*i$`:**
  * En `i+i*i$`, el operador `*` tiene mayor precedencia que `+`, por lo que `*` queda **más abajo (más profundo)** en el árbol (dentro de `T -> iY`, `Y -> *T`) para evaluarse antes que `+` (que está arriba en `X -> +E`).
  * En `(i+i)*i$`, los paréntesis `T -> (E)` invierten esa jerarquía y sitúan la suma `+` en un nivel más profundo dentro de `T`.
* **¿Por qué falla `'(i$'` y qué pasa con `'$'` en el árbol?**
  * Falla porque se abre un paréntesis con `T -> (E)`, pero antes de encontrar `')'` aparece `'$'`.
  * El símbolo **`'$'`** se pasa explícitamente en la cadena de entrada para marcar el fin de lectura, pero **nunca forma parte del `ParseTree`**.
* **¿Qué sucede en `M[A, a]` en `conflict.txt`?**
  * Se produce un **conflicto `FIRST / FOLLOW`**:
    * La producción `A -> a` quiere ocupar `M[A, a]` porque `'a'` pertenece a `FIRST(a)`.
    * La producción `A -> ε` también quiere ocupar `M[A, a]` porque `A` es anulable ($\varepsilon \in \text{FIRST}(A)$) y `'a'` pertenece a `FOLLOW(A)`.
  * Al haber dos reglas distintas para la misma celda `M[A, a]`, la gramática **no es `LL(1)`**.

---

## 3. Sintaxis frente a atributos (`g1`)

* **Comando de prueba:**
  ```bash
  python demo.py g1 --input 'c' 'abcc' 'aabbcc' 'abaaabbccc'
  ```
* **Diferencia entre el rechazo de `'aabbcc'` y el de `'abaaabbccc'`:**
  * Ambas devuelven `False`, pero por motivos completamente distintos:
    * **`'aabbcc'` (fallo semántico / de atributos):** Cumple la gramática regular $a^*b^*c^*$ (la sintaxis es válida), pero al reducir el axioma `Language : A B C` falla la condición de contadores $k \ge n + 1$ ($n=2$, $k=2$, no se cumple $2 \ge 3$).
    * **`'abaaabbccc'` (fallo sintáctico):** Falla antes de llegar a evaluar contadores porque aparece una `'a'` después de una `'b'`, rompiendo el orden de bloques $a^*b^*c^*$. No debe aceptarse por el hecho de contener un sufijo válido (`'aaabbccc'`).

---

## 4. JSON: tipos sintetizados, errores y traza PLY (`json`)

* **Comandos de prueba:**
  ```bash
  python demo.py json --input '{"title":"Toy Story","genres":["Animation"],"rating":null}'
  python demo.py json --input '{"a":1,"a":2}' '{"a":{"a":1}}' '[1,]' 'null'
  python demo.py json --input '[1,true]' --trace --parser-out /tmp/p3-json-parser.out
  ```
* **¿Qué tipo de Python se sintetiza en cada regla?**
  * `pair` (`STRING ':' value`) $\to$ **`tuple`** de dos elementos `(clave, valor)` (`(str, Any)`).
  * `members` $\to$ **`dict`** (`{clave: valor, ...}`).
  * `elements` $\to$ **`list`** (`[elem1, elem2, ...]`).
  * `value : NULL` $\to$ **`None`** (`NoneType`).
* **Diferencia entre `ValueError`, `SyntaxError` y `None` válido:**
  * `{"a":1,"a":2}` lanza **`ValueError`** porque la sintaxis JSON es correcta, pero repite una clave dentro del **mismo** objeto.
  * `{"a":{"a":1}}` es **válido** (`{'a': {'a': 1}}`) porque las dos claves `'a'` pertenecen a objetos distintos (uno anidado dentro del otro).
  * `[1,]` lanza **`SyntaxError`** porque una coma final antes de `']'` viola la gramática.
  * `'null'` es **válido** y devuelve el valor Python `None` (`NoneType`).
* **Sobre `--trace` en `demo.py json`:**
  * La traza de desplazamientos y reducciones de PLY va a `stderr` y el resultado va a `stdout` (con `2>&1` se ven juntos). Conviene usar `--trace` solo con entradas muy cortas.

---

## 5. Datos reales y subconjunto léxico (`outside_subset.json`)

* **Comandos de prueba:**
  ```bash
  python demo.py json --input-file examples/json/movies.json
  python demo.py json --input-file examples/json/properties.json --summary
  python demo.py json --input-file examples/json/stays.json --summary
  python demo.py json --input-file examples/json/outside_subset.json
  ```
* **¿Por qué falla `outside_subset.json` si es JSON estándar válido?**
  * Porque contiene una secuencia de escape (como `\uXXXX`) que está deliberadamente excluida del subconjunto de JSON definido en el enunciado de la práctica y en `src/json_lexer.py` (por lo que el lexer la rechaza con `SyntaxError`).
 
  # Guía Rápida: FIRST, FOLLOW y Tabla LL(1) (Explicado fácil)

Esta guía resume de forma directa cómo sacar a mano (y cómo funciona en tu código) los conjuntos `FIRST`, `FOLLOW` y la **tabla LL(1)** para no fallar ni una en el examen.

---

## 1. Conjunto `FIRST` (Primero) — "¿Con qué letra puede empezar esto?"

Imagina que tienes una regla o un trozo de regla (por ejemplo `AB` o `aSb`). El conjunto **`FIRST`** te responde a una pregunta muy simple: **si desarrollo esto hasta dejar solo letras finales (terminales), ¿cuál puede ser la primera letra que salga?**

* Si además se puede borrar todo y quedarse en nada (palabra vacía $\varepsilon$, o `""` en Python), entonces metemos **`ε`** en el conjunto.

### Cómo sacarlo paso a paso:
1. **Si es un terminal** (ej. `'a'`, `'+'`, `'('`):
   * Su `FIRST` es él mismo: `FIRST('a') = {'a'}`.
2. **Si es vacío (`ε` / `""`):**
   * `FIRST(ε) = {ε}`.
3. **Si es un no terminal** (ej. `A`):
   * Miras todas sus reglas (`A -> ...`).
   * Si tiene `A -> ` (vacía), metes `ε`.
   * Si tiene `A -> X Y Z`:
     * Metes todo lo que tenga `FIRST(X)` **menos `ε`**.
     * **¿`X` se puede hacer vacío (`ε ∈ FIRST(X)`)?** Entonces `X` puede desaparecer, así que miras también `FIRST(Y)` (sin `ε`).
     * Si **todos** (`X`, `Y` y `Z`) pueden desaparecer a la vez, entonces `A` entero puede desaparecer y metes `ε` en `FIRST(A)`.

*(Repites esto dando pasadas a las reglas hasta que ya no añadas nada nuevo).*

---

## 2. Conjunto `FOLLOW` (Siguiente) — "¿Qué letra puede venir justo después?"

Aquí solo miramos **no terminales** (`S`, `A`, `B`...). El **`FOLLOW(A)`** responde a: **en cualquier frase válida de la gramática, ¿qué terminal (o `$`) puede aparecer pegado justo a la derecha de `A`?**

> **Regla de oro:** En `FOLLOW` **NUNCA** entra `ε` (`""`). Solo entran terminales y `$`.

### Cómo sacarlo paso a paso:
1. **Al símbolo inicial (axioma `S`) siempre le pones `$`:**
   * Porque al terminar de leer la frase siempre viene el fin de entrada `$`.
2. **Buscas dónde aparece `A` en la parte derecha de las reglas** (por ejemplo `B -> algo A resto`):
   * **Lo que venga justo detrás (`resto`):** Todo lo de `FIRST(resto)` (quitando `ε`) va directo a `FOLLOW(A)`.
   * **Si `A` está al final (`B -> algo A`) o si todo el `resto` puede desaparecer (`ε ∈ FIRST(resto)`):** Entonces `A` puede quedarse en el borde derecho de `B`, así que **hereda todo `FOLLOW(B)`**.

*(Igual que antes: das pasadas hasta que ningún `FOLLOW` cambie).*

---

## 3. La Tabla `LL(1)` — El mapa de decisiones del parser

La tabla `LL(1)` es simplemente una cuadrícula donde:
* **Filas:** los no terminales (`S`, `A`, `B`...).
* **Columnas:** los terminales + `$` (`'a'`, `'b'`, `'$'`...).
* **Casillas:** qué regla usar cuando en la pila tenemos esa fila y en la entrada estamos leyendo esa columna.

### Cómo rellenarla sin pensar:
Vas regla por regla (`A -> α`):
1. Calculas `FIRST(α)`.
2. Para cada letra `a` de `FIRST(α)` (que no sea `ε`), apuntas la regla `A -> α` en la casilla **`M[A, a]`**.
3. **Si `α` puede ser vacía (`ε ∈ FIRST(α)`):** Miras `FOLLOW(A)`, y para cada símbolo `b` que haya en `FOLLOW(A)` (incluido `$`), apuntas `A -> α` en **`M[A, b]`**.

### ¿Cuándo NO es `LL(1)`?
Cuando al rellenar la tabla **dos reglas distintas caen en la misma casilla**. El parser no sabría cuál elegir. Pasa por dos motivos:
* **Conflicto `FIRST / FIRST`:** Dos reglas de `A` pueden empezar por la misma letra (ej. `A -> aB` y `A -> aC`).
* **Conflicto `FIRST / FOLLOW`:** Una regla de `A` puede hacerse vacía (`ε`) y otra regla empieza por una letra que también está en `FOLLOW(A)`.

*(Truco rápido: si una regla tiene recursión por la izquierda como `E -> E + T`, **nunca** es LL(1)).*

---

## 4. Cómo funciona `analyze` (la pila)

Cuando le pasas `"ab$"` a la tabla:
1. Metes en la pila `['$', S]` (con `S` arriba del todo).
2. Miras qué hay arriba de la pila (`top`) y qué letra toca leer (`lookahead`):
   * Si son dos letras iguales (ej. `'a'` y `'a'`), las tachas y avanzas.
   * Si arriba hay un no terminal `A`, miras en la tabla `M[A, lookahead]`:
     * Si la casilla está vacía $\to$ **`SyntaxError`**.
     * Si pone `A -> X Y Z`, quitas `A` y metes `Z`, luego `Y` y luego `X` (**al revés**, para que `X` quede arriba y sea lo primero que se procese).
     * Si pone `A -> ε`, simplemente quitas `A` de la pila.
3. Si llegas a `'$'` en la pila y `'$'` en la entrada a la vez $\to$ **¡Aceptada!**

---

## 5. Ejemplo rápido paso a paso

Imagina esta gramática:
```text
S -> A B
A -> a
A -> 
B -> b
B -> 
```

1. **Sacamos `FIRST`:**
   * `FIRST(A) = {'a', ε}`
   * `FIRST(B) = {'b', ε}`
   * `FIRST(S)`: empieza por `A` (metemos `'a'`), como `A` puede ser vacío seguimos a `B` (metemos `'b'`), y como `B` también puede ser vacío metemos `ε`.
     $\to$ **`FIRST(S) = {'a', 'b', ε}`**.

2. **Sacamos `FOLLOW`:**
   * `FOLLOW(S) = {'$'}` (es el axioma).
   * `FOLLOW(B)`: en `S -> A B` está al final $\to$ hereda `FOLLOW(S)` = **`{'$'}`**.
   * `FOLLOW(A)`: en `S -> A B` tiene detrás a `B` $\to$ coge `'b'` de `FIRST(B)`, y como `B` puede desaparecer, también hereda `FOLLOW(S)` = **`{'b', '$'}`**.

3. **Rellenamos la tabla:**
   * Regla `S -> AB`: como `FIRST(AB) = {'a', 'b', ε}`, va a `M[S, 'a']`, `M[S, 'b']` y (por el `ε` + `FOLLOW(S)`) a `M[S, '$']`.
   * Regla `A -> a`: va a `M[A, 'a']`.
   * Regla `A -> ε`: como es vacía, va a todo `FOLLOW(A)` $\to$ `M[A, 'b']` y `M[A, '$']`.
   * Regla `B -> b`: va a `M[B, 'b']`.
   * Regla `B -> ε`: como es vacía, va a todo `FOLLOW(B)` $\to$ `M[B, '$']`.

| | `'a'` | `'b'` | `'$'` |
| :--- | :--- | :--- | :--- |
| **`S`** | `S -> AB` | `S -> AB` | `S -> AB` |
| **`A`** | `A -> a` | `A -> ε` | `A -> ε` |
| **`B`** | — | `B -> b` | `B -> ε` |

Como ninguna casilla tiene dos reglas juntas, **¡es LL(1)!**
