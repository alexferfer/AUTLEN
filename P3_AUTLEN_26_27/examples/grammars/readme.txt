"""
================================================================================
GUÍA RÁPIDA DE ENTORNO Y EJECUCIÓN — PRÁCTICA 3 (AUTLEN)
================================================================================

NOTA GENERAL:
- En Linux (laboratorios/Ubuntu) usa `python3`.
- En Windows (PowerShell/CMD) usa `python` (o `py`).
- Ejecuta SIEMPRE los comandos desde la CARPETA RAÍZ del proyecto
  (donde están `requirements.txt`, `test_*.py` y la carpeta `src/`).
  NUNCA entres dentro de `src/` para lanzar los tests.

--------------------------------------------------------------------------------
1. PREPARAR EL ENTORNO DEL SISTEMA (INSTALAR `ply`)
--------------------------------------------------------------------------------
Solo la Parte B (Ej. 5 y 6: `g1_parser.py` y `json_parser.py`) necesita `ply`.
La Parte A (`grammar.py`) funciona solo con Python estándar.

--- OPCIÓN A: Instalación directa (si deja usar pip) ---
Linux:
    python3 -m pip install -r requirements.txt
Windows:
    python -m pip install -r requirements.txt

--- OPCIÓN B: Con entorno virtual (OBLIGATORIO en Ubuntu si sale el error
    "externally-managed-environment" o no tienes permisos) ---
Linux:
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

Windows (PowerShell):
    python -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt

--- Comprobar que `ply` está bien instalado ---
    python3 -c "import ply; print(ply.__version__)"
    (Si imprime la versión, ej. 3.11, está listo).

--------------------------------------------------------------------------------
2. EJECUTAR LOS TESTS (UNITTEST)
--------------------------------------------------------------------------------
Usa SIEMPRE `python3 -m unittest` (el `-m` añade la carpeta actual al `sys.path`
para que funcionen los `from src... import ...`).

--- Ejecutar TODA la práctica de golpe ---
    python3 -m unittest discover -v

--- Ejecutar tests por ejercicio ---
    Contratos / firmas:     python3 -m unittest -v test_contracts
    Ej. 1 (analyze):        python3 -m unittest -v test_analyze
    Ej. 2 (FIRST):          python3 -m unittest -v test_first
    Ej. 3 (FOLLOW):         python3 -m unittest -v test_follow
    Ej. 4 (Tabla LL1):      python3 -m unittest -v test_ll1_table
    Ej. 5 (g1_parser):      python3 -m unittest -v test_g1
    Ej. 6.1 y 6.2 (JSON):   python3 -m unittest -v test_json test_json_examples

--- Ejecutar UN SOLO test concreto (muy útil para depurar rápido) ---
    Formato: python3 -m unittest -v <fichero>.<Clase>.<metodo>
    Ejemplo: python3 -m unittest -v test_json.TestJSON.test_duplicate_keys

--- Ejecutar la demo del proyecto (si viene en la carpeta) ---
    python3 demo.py

--------------------------------------------------------------------------------
3. PROBAR CASOS RÁPIDOS A MANO DESDE LA TERMINAL (SIN TOCAR LOS TESTS)
--------------------------------------------------------------------------------
Si en el examen te piden "prueba qué devuelve tu código con esta entrada X":

--- Probar Ej. 5 (g1_parser) ---
    python3 -c "from src.g1_parser import parser; print(parser.parse('aabbccc'))"

--- Probar Ej. 6 (json_parser) ---
    python3 -c 'from src.json_parser import parser; print(parser.parse("{\"a\": [1, true, null]}"))'

--- Probar Ej. 1–4 (Grammar: FIRST, FOLLOW, tabla LL(1) y analyze) ---
    python3 -c "
from src.utils import GrammarFormat
g = GrammarFormat.read('S -> AB\nA -> aA\nA ->\nB -> b\nB ->')
print('FIRST(S):', g.compute_first('S'))
print('FOLLOW(A):', g.compute_follow('A'))
t = g.get_ll1_table()
print('Es LL(1)?:', t is not None)
if t:
    print(t.analyze('aab$', 'S'))
"

--------------------------------------------------------------------------------
4. SOLUCIÓN RÁPIDA DE ERRORES TÍPICOS EN EL EXAMEN
--------------------------------------------------------------------------------
1) `ModuleNotFoundError: No module named 'src'`
   -> Estás dentro de `src/` (haz `cd ..`) o ejecutaste `python3 test_x.py`
      en vez de `python3 -m unittest -v test_x`.

2) `ModuleNotFoundError: No module named 'ply'`
   -> Te falta instalar `ply` o se te olvidó activar el venv (`source .venv/bin/activate`).

3) Modificas una regla en `g1_parser.py` o `json_parser.py` y PLY parece
   ignorar el cambio o saca avisos raros:
   -> Borra los ficheros autogenerados por PLY y las cachés antes de re-ejecutar:
      Linux:   rm -rf __pycache__ src/__pycache__ parsetab*.py parser.out
      Windows: Remove-Item -Recurse -Force __pycache__, src\__pycache__, parsetab*.py, parser.out -ErrorAction SilentlyContinue

4) Error de permisos al activar venv en Windows PowerShell:
   -> Ejecuta primero: Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
"""





"""
================================================================================
GUÍA DE CÓDIGO, MODIFICACIONES DE EXAMEN Y TESTS — PRÁCTICA 3 (AUTLEN)
================================================================================

--------------------------------------------------------------------------------
PARTE A: ANALIZADOR LL(1) (`src/grammar.py`)
--------------------------------------------------------------------------------
Estructura del fichero:
  - `class SyntaxError(Exception)` -> Excepción PROPIA de `grammar.py` (¡OJO! No es la nativa).
  - `class RepeatedCellError(Exception)` -> Salta si una casilla de la tabla LL(1) ya está ocupada.
  - `class LL1Table` -> Tiene `analyze()` (Ejercicio 1).
  - `class Grammar`  -> Tiene `compute_first()` (Ej. 2), `compute_follow()` (Ej. 3) y `get_ll1_table()` (Ej. 4).

=== EJERCICIO 1: `LL1Table.analyze(self, input_string, start)` ===
Cómo funciona:
  1. Valida ANTES del bucle:
     - `start not in self.non_terminals` -> lanza `ValueError`.
     - `input_string` debe tener EXACTAMENTE un `$` y estar al final -> si no, `SyntaxError`.
     - Todos los caracteres de `input_string` deben estar en `self.terminals` -> si no, `SyntaxError`.
  2. Crea `root = ParseTree(start)` y la pila `stack = [("$", None), (start, root)]`, con `pos = 0`.
  3. Bucle `while stack`: saca `(top_symbol, top_node)` y mira `lookahead = input_string[pos]`:
     - Si `top_symbol` es terminal (o `$`): si coincide con `lookahead`, `pos += 1`; si no, `SyntaxError`.
     - Si `top_symbol` es no terminal: busca `prod = self.cells[top_symbol].get(lookahead)`.
       * Si `prod is None` -> `SyntaxError`.
       * Si `prod == ""` (λ) -> cuelga `ParseTree("")` a `top_node` y NO apila nada.
       * Si `prod != ""` -> crea hijos `ParseTree(s)` en orden normal para el árbol,
         pero los mete en `stack` en ORDEN INVERSO (`reversed(...)`).
  4. Al salir del bucle: comprueba `pos == len(input_string)` y devuelve `root`.

Qué tocar si te piden modificar `analyze()` en el examen:
  - "No incluyas el nodo vacío `""` en el árbol (o cámbialo por `'λ'`)"
    -> Toca el bloque `if production == "":` (cambia `ParseTree("")` por `ParseTree("λ")` o quita `add_child`).
  - "Devuelve también la lista de reglas aplicadas (derivación más a la izquierda)"
    -> Crea `steps = []` al inicio, haz `steps.append(f"{top_symbol} -> {production}")` al expandir,
       y devuelve `(root, steps)`.
  - "Admite entradas sin `$` al final añadiéndolo automáticamente"
    -> En la validación inicial, si `not input_string.endswith("$")`: `input_string += "$"` (sin lanzar error).
  - Bugs típicos que pueden ponerte para arreglar:
    1) Falta `reversed(...)` al apilar -> lee la cadena al revés y rechaza cadenas válidas.
    2) Falta `top_node.add_child(ParseTree(""))` -> el árbol queda incompleto en reglas λ.
    3) Meter `$` como nodo en el `ParseTree` -> `$` solo va en la pila con `None`.
    4) Lanzar `ValueError` en vez de `SyntaxError` (o al revés).

=== EJERCICIO 2: `Grammar.compute_first(self, sentence)` ===
Cómo funciona:
  - En `__init__` llama a `_precompute_first()` usando punto fijo (`while changed:`):
    recorre todas las reglas `nt -> rhs` y añade `_first_of_sequence(rhs)` a `first_map[nt]`
    hasta que ningún conjunto crezca.
  - `_first_of_sequence(seq)`: recorre `seq` de izq. a der.:
    * Terminal -> lo añade, `all_nullable = False` y `break`.
    * No terminal -> añade `first_map[sym] - {""}`; si `""` NO está en `first_map[sym]`, `all_nullable = False` y `break`.
    * Al final, solo si `all_nullable` sigue `True`, añade `""`.
  - `compute_first(sentence)`: valida TODOS los caracteres de `sentence` ANTES de calcular
    (si hay algo fuera de `terminals | non_terminals`, lanza `ValueError`) y devuelve copia `set(...)`.

Qué tocar si te piden modificar `compute_first()` en el examen:
  - "Añade un método `is_nullable(sentence)`"
    -> `return "" in self.compute_first(sentence)`
  - Bugs típicos que pueden ponerte para arreglar:
    1) Recursión directa en vez de `while changed` -> `RecursionError` con `A -> Aa`.
    2) Validar símbolos dentro del bucle en vez de antes -> falla `compute_first("aZ")` (para en `'a'` y no ve `'Z'`).
    3) No restar `{""}` al copiar `first_map[sym]` -> mete `""` aunque el símbolo siguiente no sea anulable.

=== EJERCICIO 3: `Grammar.compute_follow(self, symbol)` ===
Cómo funciona:
  - En `__init__` llama a `_precompute_follow()` usando punto fijo (`while changed:`):
    1. Mete `"$"` en `follow_map[self.axiom]`.
    2. Recorre cada regla `lhs -> rhs` y CADA posición `idx, sym` con `enumerate(rhs)`:
       - Si `sym` es no terminal, coge `suffix = rhs[idx + 1:]` y calcula `sf = _first_of_sequence(suffix)`.
       - Añade `sf - {""}` a `follow_map[sym]` (`""` NUNCA va en FOLLOW).
       - Si `"" in sf` (está al final o todo lo que sigue es anulable), añade `follow_map[lhs]` a `follow_map[sym]`.
  - `compute_follow(symbol)`: si `symbol not in self.non_terminals` -> `ValueError`; devuelve `set(...)`.

Qué tocar si te piden modificar `compute_follow()` en el examen:
  - Bugs típicos que pueden ponerte para arreglar:
    1) Usar `rhs.find(sym)` en vez de `enumerate(rhs)` -> en `S -> BAB` pierde la segunda `B`.
    2) Heredar `follow[lhs]` solo si `idx == len(rhs) - 1` -> falla en `S -> AB` con `B -> ""`.
    3) Hacer solo una pasada sin `while changed` -> no propaga cadenas de herencia (`S -> A`, `A -> B`).
    4) Olvidar `- {""}` -> mete `""` dentro de FOLLOW.

=== EJERCICIO 4: `Grammar.get_ll1_table(self)` ===
Cómo funciona:
  1. Crea `table = LL1Table(self.non_terminals, self.terminals | {"$"})`.
  2. Por cada regla `lhs -> rhs`:
     - `first_rhs = self.compute_first(rhs)`
     - Por cada `t in first_rhs - {""}`: `table.add_cell(lhs, t, rhs)`
     - Si `"" in first_rhs`: por cada `t in self.compute_follow(lhs)`: `table.add_cell(lhs, t, rhs)`
  3. Si `add_cell` lanza `RepeatedCellError` (conflicto FIRST/FIRST o FIRST/FOLLOW) -> captura y devuelve `None`.
  4. Si no hubo conflictos -> devuelve `table`.

Qué tocar si te piden modificar `get_ll1_table()` en el examen:
  - "Añade un método `is_ll1()`" -> `return self.get_ll1_table() is not None`.
  - "En vez de devolver `None`, devuelve la casilla `(no_terminal, terminal)` donde hubo conflicto"
    -> Dentro del `except RepeatedCellError:`, devuelve `(lhs, t)` (o guarda conflictos en una lista antes de `add_cell`).
  - Bugs típicos que pueden ponerte para arreglar:
    1) Poner `if rhs == "":` en vez de `if "" in first_rhs:` -> falla en `S -> AB` con `A, B` anulables.
    2) Olvidar `| {"$"}` al crear `LL1Table` -> falla al insertar `"$"` de FOLLOW.
    3) Escribir `table.cells[lhs][t] = rhs` a mano sin `add_cell` -> sobrescribe conflictos en vez de devolver `None`.

--------------------------------------------------------------------------------
PARTE B: PARSERS CON PLY (`src/g1_parser.py` y `src/json_parser.py`)
--------------------------------------------------------------------------------
Regla de oro de PLY:
  - `p[0]` = valor que subes hacia arriba (lado izquierdo de la regla).
  - `p[1], p[2], p[3]...` = valores de los símbolos de la derecha (empiezan en 1).
  - NUNCA uses variables globales para contar o guardar claves (rompe llamadas seguidas tras error).
  - Si modificas una regla en PLY y hace cosas raras, borra `parsetab*.py` y `parser.out`.

=== EJERCICIO 5: `src/g1_parser.py` ===
Cómo funciona:
  - `p_a`, `p_b`, `p_c` cuentan cuántas letras hay en cada bloque:
      `p[0] = 1 + p[2] if len(p) == 3 else 0`
  - `p_language` (`Language : A B C`) recibe `p[1]` (#a), `p[2]` (#b), `p[3]` (#c) y comprueba:
      `p[0] = (p[1] == p[2]) and (p[3] >= p[1] + 1)`
  - Errores léxicos/sintácticos devuelven `False` automáticamente por `invalid_is_false=True`.

Qué tocar si te piden modificar `g1_parser.py` en el examen:
  - "Cambia el lenguaje a a^n b^n c^n con n >= 1"
    -> Cambia SOLO `p_language`: `p[0] = (p[1] == p[2] == p[3]) and (p[1] >= 1)`
  - "Cambia el lenguaje a a^n b^m c^(n+m)"
    -> Cambia SOLO `p_language`: `p[0] = (p[3] == p[1] + p[2])`
  - "Devuelve una tupla `(num_a, num_b, num_c)` en vez de True/False"
    -> En `p_language`: `p[0] = (p[1], p[2], p[3])`
  - "Rechaza si hay más de 10 letras en total"
    -> En `p_language`: añade `and (p[1] + p[2] + p[3] <= 10)`

=== EJERCICIOS 6.1 y 6.2: `src/json_parser.py` ===
Cómo funciona:
  - Primitivos: `STRING` y `NUMBER` ya llegan convertidos del lexer (`p[0] = p[1]`).
    `TRUE`/`FALSE` llegan como texto -> `p[0] = (p[1] == 'true')`. `NULL` -> `p[0] = None`.
  - Arrays (`p_array`, `p_elements`): `[]` si `len(p) == 3`; en `elements`: `[p[1]]` si `len(p) == 2`,
    si no `p[1].append(p[3]); p[0] = p[1]`.
  - Objetos (`p_object`, `p_members`, `p_pair`):
    * `p_pair`: `p[0] = (p[1], p[3])`
    * `p_members`: si `len(p) == 2`, `{key: val}`; si no, comprueba `if key in obj: raise ValueError(...)`
      y hace `obj[key] = val; p[0] = obj`.
  - Excepciones:
    * Error de formato/sintaxis (`[1,]`, `01`, `True`, llave sin cerrar) -> `SyntaxError` (nativo de Python).
    * Clave duplicada en el mismo objeto (`{"a": 1, "a": 2}`) -> `ValueError`.

Qué tocar si te piden modificar `json_parser.py` en el examen:
  - "Permite claves duplicadas quedándote con la ÚLTIMA"
    -> En `p_members`, borra el `if key in obj: raise ValueError(...)`.
  - "Permite claves duplicadas quedándote con la PRIMERA"
    -> En `p_members`, cambia el `if` por: `if key not in obj: obj[key] = val`.
  - "Prohíbe claves vacías `""` en objetos (lanza `ValueError`)"
    -> En `p_pair`: añade `if p[1] == "": raise ValueError("Clave vacía")` antes de `p[0] = (p[1], p[3])`.
  - "Permite coma final (trailing comma) en arrays `[1, 2,]` u objetos `{"a": 1,}`"
    -> En `p_array`, añade al docstring `| '[' elements ',' ']'` (sigue devolviendo `p[2]`, porque `len(p)` es 5 != 3).
    -> En `p_object`, añade al docstring `| '{' members ',' '}'` (sigue devolviendo `p[2]`).
  - "Devuelve tuplas en vez de listas para los arrays"
    -> En `p_array`: `p[0] = () if len(p) == 3 else tuple(p[2])`.
  - "Limita el número máximo de elementos en un array a N (lanzando `ValueError`)"
    -> En `p_array` (cuando `len(p) != 3`): `if len(p[2]) > N: raise ValueError(...)`.

--------------------------------------------------------------------------------
CÓMO ESCRIBIR NUEVOS TESTS (`unittest`) EN EL EXAMEN
--------------------------------------------------------------------------------
Reglas clave:
  1. Todos los métodos de test DEBEN empezar por `def test_...` dentro de la clase `Test...`.
  2. NO borres ni modifiques los tests ya existentes; añade tus métodos al final de la clase.
  3. ¡CUIDADO con `SyntaxError`!
     - En `test_analyze.py` (Parte A), se usa la excepción PROPIA:
       `from src.grammar import SyntaxError` (o `grammar.SyntaxError`).
     - En `test_json.py` (Parte B), se usa el `SyntaxError` NATIVO de Python (no se importa).

--- Aserciones más útiles ---
  self.assertEqual(obtenido, esperado)          # Igualdad de valor (conjuntos, listas, dicts, árboles)
  self.assertIs(obtenido, True)                 # Identidad exacta (True, False, None)
  self.assertIsNone(obtenido)                   # Comprobar que devuelve None (ej. tabla con conflicto)
  self.assertIsNotNone(obtenido)                # Comprobar que NO devuelve None
  self.assertIs(type(obtenido), int)            # Comprobar tipo exacto (int vs float, bool vs int)
  with self.assertRaises(ValueError):           # Comprobar que lanza ValueError
      ...
  with self.assertRaises(SyntaxError):          # Comprobar que lanza SyntaxError
      ...

--- Plantilla 1: Nuevo test para Parte A (`test_first.py`, `test_follow.py`, `test_ll1_table.py`, `test_analyze.py`) ---
    def test_mi_caso_nuevo(self):
        '''Descripción breve de qué comprueba este test.'''
        grammar = GrammarFormat.read(
            "S -> AB\n"
            "A -> a\n"
            "A ->\n"
            "B -> b"
        )
        # Ej. 2 (FIRST):
        self.assertEqual(grammar.compute_first("S"), {"a", "b"})
        with self.assertRaises(ValueError):
            grammar.compute_first("aZ")

        # Ej. 3 (FOLLOW):
        self.assertEqual(grammar.compute_follow("A"), {"b"})
        with self.assertRaises(ValueError):
            grammar.compute_follow("$")

        # Ej. 4 (Tabla LL1):
        table = grammar.get_ll1_table()
        self.assertIsNotNone(table)  # o self.assertIsNone(table) si esperas conflicto

        # Ej. 1 (analyze):
        tree = table.analyze("ab$", "S")
        self.assertEqual(tree.root, "S")
        with self.assertRaises(SyntaxError):
            table.analyze("aa$", "S")

--- Plantilla 2: Nuevo test para Ej. 5 (`test_g1.py`) ---
    def test_mi_caso_g1(self):
        '''Descripción breve.'''
        for text in ['abcc', 'aabbccc']:
            with self.subTest(text=text):
                self.assertIs(parser.parse(text), True)
        for text in ['aabbcc', 'ba']:
            with self.subTest(text=text):
                self.assertIs(parser.parse(text), False)

--- Plantilla 3: Nuevo test para Ej. 6 (`test_json.py`) ---
    def test_mi_caso_json(self):
        '''Descripción breve.'''
        self.assertEqual(parser.parse('{"k": [1, false, null]}'), {'k': [1, False, None]})
        with self.assertRaises(ValueError):
            parser.parse('{"k": 1, "k": 2}')
        with self.assertRaises(SyntaxError):
            parser.parse('[1, 2,]')
"""





"""
================================================================================
BANCO DE PREGUNTAS TEÓRICAS Y DE ERRORES (ESTILO EXAMEN P2) — PRÁCTICA 3
================================================================================

--------------------------------------------------------------------------------
BLOQUE 1: `LL1Table.analyze()` (EJERCICIO 1)
--------------------------------------------------------------------------------

P1. Describe el algoritmo implementado en `analyze(input_string, start)`.
R:  Primero se hacen tres comprobaciones antes de empezar: que el símbolo inicial
    `start` sea un no terminal válido (si no, lanza `ValueError`), que la cadena
    termine con un único `$` al final y que todas sus letras sean terminales
    válidos (si no, lanza `SyntaxError`).
    Después se crea la raíz del árbol `ParseTree(start)` y una pila que empieza
    con el fondo `("$", None)` y encima `(start, root)`. En cada paso del bucle
    se saca el elemento de arriba de la pila y se mira la letra actual de la
    entrada:
    - Si arriba de la pila hay un terminal (o `$`), se comprueba que coincida
      con la letra actual y se avanza una posición en la entrada; si no coincide,
      lanza `SyntaxError`.
    - Si arriba de la pila hay un no terminal, se busca en la tabla la regla para
      ese no terminal y esa letra. Si la casilla está vacía, lanza `SyntaxError`.
      Si la regla es vacía (`""`), se cuelga un nodo hoja `ParseTree("")` al nodo
      actual y no se mete nada en la pila. Si no es vacía, se crean los nodos
      hijos en orden normal para el árbol, pero se meten en la pila en orden
      inverso para que el símbolo más a la izquierda quede arriba y salga primero.
    Cuando la pila se vacía, se comprueba que se ha leído toda la cadena y se
    devuelve la raíz del árbol.

P2. ¿Qué pasa si al expandir una regla en `analyze()` metemos los símbolos en la
    pila en orden normal en vez de en orden inverso (`reversed`)?
R:  - Qué pasa: Como una pila saca primero lo último que entra (LIFO), el
      analizador intentará procesar los símbolos de derecha a izquierda (al revés).
    - Ejemplo: Con la regla `E -> TX` y la cadena `"i*i$"`, si apilas `T` y luego
      `X`, arriba de la pila queda `X`. Al mirar la tabla en `[X, 'i']`, la
      casilla está vacía.
    - Consecuencia en tests: Lanza `SyntaxError` y rechaza cadenas totalmente
      válidas (falla `test_analyze.py`).
    - Solución: Colgar los hijos en el árbol en orden normal (`[T, X]`), pero
      meterlos en la pila con `reversed(...)` para que `T` quede arriba.

P3. ¿Qué pasa si olvidamos añadir `ParseTree("")` cuando la regla es vacía (`""`)
    o si metemos el símbolo `$` dentro del árbol?
R:  - Sin `ParseTree("")`: El analizador sigue aceptando y rechazando bien las
      cadenas, pero el árbol que devuelve queda incompleto (los nodos que
      derivaron vacío quedan sin hijos). Fallan los tests que comprueban la
      estructura exacta del árbol (`test_analyze.py`).
    - Metiendo `$` en el árbol: El árbol tendría un nodo extra que no forma parte
      de la gramática y también fallarían las comparaciones de árboles.
    - Solución: En reglas vacías hacer `top_node.add_child(ParseTree(""))` y
      apilar `$` como `("$", None)` sin crearle ningún nodo.

P4. ¿Qué pasa si no validamos el `$` al inicio de `analyze()` o confundimos
    `ValueError` con `SyntaxError`?
R:  - Sin validar `$`: Si entra `"i*i"` (sin `$`) el programa puede salirse del
      rango de la cadena (`IndexError`); si entra `"i*i$i"` (basura detrás) o
      `"i$i$"`, podría aceptarlo mal.
    - Regla de excepciones: `start` que no existe -> `ValueError`. Cualquier
      problema en la cadena de entrada (símbolo raro, falta `$`, celda vacía,
      terminal que no coincide) -> `SyntaxError` (la clase propia de `grammar.py`).

--------------------------------------------------------------------------------
BLOQUE 2: `compute_first()` Y `compute_follow()` (EJERCICIOS 2 Y 3)
--------------------------------------------------------------------------------

P5. Describe cómo funcionan los algoritmos de `compute_first` y `compute_follow`.
    ¿Por qué usan un bucle `while changed` (punto fijo)?
R:  Ambos se precalculan en el `__init__` de `Grammar` usando diccionarios de
    conjuntos vacíos y un bucle `while changed:` que repite todas las reglas
    hasta dar una vuelta completa sin añadir ningún símbolo nuevo.
    - En `FIRST`: para cada regla `A -> α`, se recorre `α` de izquierda a derecha.
      Si sale un terminal se añade y se para; si sale un no terminal se añade su
      `FIRST` sin `""`, y solo se sigue al siguiente símbolo si ese no terminal
      puede desaparecer (`""`). Solo si todos pueden desaparecer se añade `""`.
    - En `FOLLOW`: se empieza metiendo `"$"` en el axioma. Luego, cada vez que un
      no terminal `B` aparece a la derecha de una regla `A -> ... B sufijo`, se
      añade `FIRST(sufijo)` sin `""` a `FOLLOW(B)`. Además, si el sufijo está
      vacío o puede desaparecer entero (`"" in FIRST(sufijo)`), `B` hereda todo
      `FOLLOW(A)`.
    - Por qué hace falta `while changed`: Porque unas reglas dependen de otras
      que pueden aparecer más abajo o formando ciclos (como `A -> Aa` o
      `A -> B`, `B -> A`). Con una sola pasada quedarían símbolos sin propagar,
      y con recursión directa el programa entraría en bucle infinito.

P6. ¿Qué errores ocurren en `compute_first` si:
    (a) Se usa recursión directa sin control en vez de `while changed`?
    (b) Se validan los símbolos dentro del bucle en vez de antes de empezar?
    (c) No se resta `{""}` al copiar el `FIRST` de un no terminal intermedio?
R:  (a) Con recursión izquierda (ej. `A -> Aa | b`), `FIRST(A)` se llama a sí
        mismo sin parar hasta romper con `RecursionError`.
        Solución: Calcular `FIRST` iterativamente con `while changed`.
    (b) Si llamas a `compute_first("aZ")` (donde `Z` no existe), el bucle ve el
        terminal `'a'`, se para con `break` y devuelve `{'a'}` sin enterarse de
        que `'Z'` es inválido. Fallan los tests que esperan `ValueError`.
        Solución: Comprobar primero que TODOS los caracteres de la cadena existen
        en `terminals | non_terminals`.
    (c) En `S -> AB` con `A -> a | ""` y `B -> b`, si copias `FIRST(A)` entero
        sin quitar `""`, metes `""` en `FIRST(S)` aunque `B` no puede desaparecer.
        Solución: Añadir siempre `first[sym] - {""}` y meter `""` solo al final
        si todos los símbolos de la secuencia eran anulables.

P7. ¿Qué errores ocurren en `compute_follow` si:
    (a) Solo se mira la primera aparición del no terminal en cada regla (`find`)?
    (b) Solo se hereda `FOLLOW(lhs)` cuando el símbolo es el último de la regla?
    (c) Se hace una sola pasada sin `while changed` o se olvida quitar `""`?
R:  (a) En `S -> BAB` (con `A -> a`), si solo miras la primera `B` solo sacas
        `'a'` y te olvidas de la segunda `B` del final, perdiendo `'$'` en
        `FOLLOW(B)`. Solución: Recorrer todas las posiciones con `enumerate(rhs)`.
    (b) En `S -> AB` con `B -> b | ""`, `A` no es el último carácter, pero como
        `B` puede desaparecer, `A` también puede quedar al final y necesita
        heredar `FOLLOW(S) = {'$'}`. Si solo miras `idx == len(rhs) - 1`, pierdes
        `'$'`. Solución: Heredar siempre que `"" in FIRST(suffix)`.
    (c) Sin `while changed`, en `B -> C` seguido de `S -> AB`, `C` intenta copiar
        `FOLLOW(B)` cuando todavía está vacío y se queda incompleto. Y si no
        quitas `""` al añadir `FIRST(suffix)`, se cuela `""` en `FOLLOW`, lo cual
        es incorrecto por definición (`""` nunca puede estar en `FOLLOW`).

--------------------------------------------------------------------------------
BLOQUE 3: `get_ll1_table()` (EJERCICIO 4)
--------------------------------------------------------------------------------

P8. Describe cómo se construye la tabla LL(1) y cómo se detecta si una gramática
    NO es LL(1).
R:  Se crea una tabla vacía con los no terminales como filas y los terminales
    junto con `"$"` como columnas. Luego se recorre cada regla `A -> α`:
    1. Se calcula `FIRST(α)` y, para cada terminal `t` (sin contar `""`), se
       guarda `α` en la casilla `[A, t]`.
    2. Si `""` está en `FIRST(α)` (la regla puede desaparecer), se calcula
       `FOLLOW(A)` y se guarda `α` en `[A, t]` para cada símbolo `t` de `FOLLOW(A)`.
    Cada escritura usa `add_cell()`, que lanza `RepeatedCellError` si esa casilla
    ya tenía otra regla distinta (conflicto FIRST/FIRST o FIRST/FOLLOW). Si salta
    esa excepción, `get_ll1_table()` la captura y devuelve `None` (no es LL(1)).
    Si termina sin choques, devuelve la tabla.

P9. ¿Qué errores ocurren en `get_ll1_table()` si:
    (a) Se pone `if rhs == "":` en vez de `if "" in compute_first(rhs):`?
    (b) Se sobrescribe la casilla directamente en vez de usar `add_cell`?
    (c) Se olvida añadir `"$"` a las columnas de la tabla?
R:  (a) Si una regla es `S -> AB` donde tanto `A` como `B` pueden ser vacíos,
        `rhs` es `"AB"` (no es `""`), pero `S -> AB` sí puede derivar vacío. Con
        `if rhs == ""`, no rellenaría la columna `$` de `FOLLOW(S)`, así que la
        tabla rechazaría la cadena vacía `"$"` y no detectaría posibles conflictos
        FIRST/FOLLOW. Solución: Comprobar siempre `if "" in first_rhs:`.
    (b) En una gramática no LL(1) (por ejemplo `A -> ab | ac`), la segunda regla
        machacaría a la primera en `[A, a]` y devolvería una tabla corrupta en
        vez de `None`. Solución: Usar `table.add_cell` y capturar `RepeatedCellError`.
    (c) Cuando una regla anulable intenta escribir en la columna `"$"` de su
        `FOLLOW`, falla porque esa columna no existe. Solución: Crear la tabla con
        `self.terminals | {"$"}`.

--------------------------------------------------------------------------------
BLOQUE 4: PLY Y ATRIBUTOS SINTETIZADOS (`g1_parser.py` Y `json_parser.py`)
--------------------------------------------------------------------------------

P10. ¿Por qué en `g1_parser.py` no basta con la gramática y cómo funcionan los
     atributos sintetizados en PLY?
R:  El lenguaje `a^n b^n c^k` (con `k >= n + 1`) exige contar y comparar tres
    bloques a la vez, algo que una gramática independiente del contexto sola no
    puede hacer. La gramática (`Language : A B C`) solo comprueba que las letras
    vengan en orden (`a* b* c*`).
    Para contar, usamos atributos sintetizados (valores que suben de abajo hacia
    arriba en cada reducción): `p_a`, `p_b` y `p_c` devuelven en `p[0]` cuántas
    letras tienen (`0` si es `empty`, o `1 + p[2]` si hay una letra más). Al
    llegar arriba a `Language : A B C`, `p[1]`, `p[2]` y `p[3]` traen los tres
    contadores ya calculados y solo se devuelve `(p[1] == p[2]) and (p[3] >= p[1] + 1)`.

P11. ¿Qué pasa si en `g1_parser.py` o `json_parser.py` usamos variables globales
     (por ejemplo un contador global o un `set` global de claves) en vez de `p[0]`?
R:  - En `g1_parser.py`: Si guardas `num_a += 1` en una variable global y una
      llamada falla a mitad por error léxico/sintáctico (ej. `"ab?cc"`), la
      variable se queda con basura guardada y estropea la siguiente llamada a
      `parser.parse("abcc")`. Falla `test_calls_after_error`.
    - En `json_parser.py`: Pasan dos fallos graves:
      1) Un JSON válido con la misma clave en objetos distintos o anidados, como
         `{"a": {"a": 1}}` o `[{"a": 1}, {"a": 2}]`, daría error aunque es legal.
      2) Tras un error, el `set` global quedaría sucio y rompería llamadas futuras.
    - Solución: No usar nunca variables globales; subir siempre el dato local en
      `p[0]` y comprobar `if key in obj:` sobre el diccionario local de ese objeto.

P12. ¿Qué pasa en `json_parser.py` si:
     (a) No comprobamos `if key in obj:` en `p_members`?
     (b) Ponemos `p[0] = p[1]` en `TRUE`, `FALSE` o `NULL`?
     (c) ¿Cuándo debe saltar `SyntaxError` y cuándo `ValueError`?
R:  (a) En Python un diccionario sobrescribe silenciosamente la clave repetida,
        así que `{"a": 1, "a": 2}` devolvería `{'a': 2}` en vez de lanzar
        `ValueError`. Fallan `test_duplicate_keys` y los tests del Ej. 6.2.
    (b) El lexer pasa esos tokens como texto (`'true'`, `'false'`, `'null'`), así
        que el parser devolvería strings en vez de `True`, `False` y `None`.
        Falla `test_primitives` porque comprueba el tipo exacto de Python.
    (c) `SyntaxError` salta cuando el JSON está mal escrito o tiene tokens fuera
        del subconjunto (`[1,]`, `01`, `1e3`, `True`, llave sin cerrar).
        `ValueError` salta cuando la sintaxis es correcta pero hay un error
        semántico: clave duplicada dentro del mismo objeto (`{"a": 1, "a": 2}`).

--------------------------------------------------------------------------------
BLOQUE 5: TEORÍA LR(1) Y CONFLICTOS (`Memoria.pdf` — EJERCICIO 6.3)
--------------------------------------------------------------------------------

P13. ¿Por qué en G1 (recursión izquierda) aparece un conflicto en `I0` con `I`
     y en G2 (recursión derecha) no?
R:  - En G1 tenemos `LowUnits -> LowUnits I | λ`. Al hacer el cierre en `I0`, el
      punto en `LowUnits -> • LowUnits I {$}` está delante de `LowUnits` seguido
      de `I`, por lo que `I` se mete en el adelanto de la regla vacía:
      `LowUnits -> • {I, $}`. Entonces, si desde `I0` llega una `I`, el analizador
      tiene un conflicto desplazamiento/reducción: no sabe si desplazar la `I`
      (para `Units -> I V` o `I X`) o reducir `λ` a `LowUnits`.
    - En G2 tenemos `LowUnits -> I LowUnits | λ`. Como el punto está delante del
      terminal `I`, no añade ningún cierre extra y `LowUnits -> •` se queda solo
      con adelanto `{$}`. Así, al ver una `I`, nunca intenta reducir: solo desplaza.

P14. ¿Qué permite concluir encontrar un conflicto en este fragmento de G1, y qué
     NO permite concluir que no haya conflictos en el fragmento de G2?
R:  - En G1: Que aparezca un solo conflicto ya basta para asegurar al 100% que
      G1 NO es LR(1) (ni LALR(1), ni SLR(1), ni LR(0)), sin necesidad de dibujar
      el resto del autómata.
    - En G2: Que no haya conflictos en los estados `I0..I4` NO permite asegurar
      que G2 sea LR(1), porque podría haber un conflicto escondido en alguno de
      los estados que no hemos dibujado. Para afirmarlo habría que construir el
      autómata completo y revisar todas las casillas.

P15. Si en G1 resolvemos el conflicto de `ACTION[I0, I]` eligiendo siempre
     "desplazar", ¿qué pasa al analizar `I` frente a `IV`? ¿Significa esto que
     la recursión izquierda siempre es mala para LR?
R:  - Con `IV` funciona bien: desplaza `I` a `I3` (donde espera `V` o `X`), lee
      `V` y reduce a `Units`.
    - Con `I` (o `II`, `III`) falla: en G1, para poder aplicar `LowUnits -> LowUnits I`,
      el analizador necesitaba reducir antes `λ` a `LowUnits` en `I0`. Al obligarle
      a desplazar la `I`, entra en `I3` esperando obligatoriamente `V` o `X`; como
      viene `$` (o otra `I`), da error sintáctico y rechaza una cadena válida.
    - ¡OJO! NO se puede concluir que la recursión izquierda sea mala para LR (de
      hecho, LR la maneja muy bien). Aquí G1 falla por juntar tres cosas a la vez:
      la regla vacía `LowUnits -> λ`, que `I` entra en su adelanto y que otras
      reglas (`I V`, `I X`) también empiezan por `I` (con 1 solo símbolo de
      adelanto no basta para distinguir `I` de `IV`).