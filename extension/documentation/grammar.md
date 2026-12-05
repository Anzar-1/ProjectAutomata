# IV.Grammar:
## 1.General

### a.Constructeur

```ruby
from grammar import Grammar

    grammar = Grammar(
    variables={"S", "A"},
    terminals={"a", "b"},
    productions={
        "S": [("a", "A"), ("b",)],
        "A": [("a",), ("",)],
    },
    start_variable="S",
)
```

variables : symboles non terminaux de la grammaire.
terminals : symboles terminaux.
productions : dictionnaire associant chaque variable à une liste de productions.
start_variable : variable de départ.

### b.parse(cfg, mot)
Construit un arbre d’analyse pour le mot si celui-ci est généré par la grammaire. En cas d’échec, la méthode déclenche une ValueError.

L’objet retourné est un ParseTree. Il fournit to_dot() pour obtenir une représentation Graphviz, to_svg() pour produire du SVG et draw() pour afficher l’arbre. 

```ruby
grammar = Grammar(
    variables={"S", "A", "B"},
    terminals={"a", "b"},
    productions={
        "S": [("a",), ("A", "S", "B")],
        "A": [("b",), ("b", "A")],
        "B": [("a",), ("a", "B")],
    },
    start_variable="S",
)

tree =grammar.parse(grammar, "a")
```

### c.derive(sentential_form, index, replacement)
Applique une production à la variable située à l’index indiqué dans une forme sentencielle. La production doit être l’une de celles définies pour cette variable.

Si l’index est invalide, si le symbole à cet emplacement n’est pas une variable ou si la production n’existe pas, la méthode déclenche une exception.

```ruby
form = ("S",)
next_form = grammar.derive(form, 0, ("a", "A"))
print(next_form)  # ('a', 'A')
```

d'autres exemple pour derive():

```ruby
grammar = Grammar(
    variables={"S"},
    terminals={"a", "b"},
    productions={"S": [("a", "S"), ("b",)]},
    start_variable="S",
)

grammar.derive(("S",), 0, ("a", "S"))
# ('a', 'S')

grammar.derive(("a", "S"), 1, ("a", "S"))
# ('a', 'a', 'S')

grammar.derive(("a", "a", "S"), 2, ("b",))
# ('a', 'a', 'b')
 
```

### d.leftmost_derivation(target_word)
Recherche une dérivation qui développe à chaque étape la variable la plus à gauche. Le résultat est une liste de formes sentencielles, du symbole de départ au mot cible.
```ruby
steps = grammar.leftmost_derivation("baa")
for step in steps:
    print(step)
```

### e.rightmost_derivation(target_word)
Meme principe que leftmost_derivation, mais on dérive sur la variable la plus à droite.

```ruby
steps = grammar.rightmost_derivation("baa")
for step in steps:
    print(step)
```
## 2.RegularGrammar
RegularGrammar représente une grammaire régulière à règles droites. Les productions acceptées sont de la forme A → aB, A → a ou A → ε. Elle reprend les méthodes de Grammar, notamment parse, derive, leftmost_derivation et rightmost_derivation.
La classe vérifie la forme des productions à la création. Une règle qui ne respecte pas les contraintes déclenche GrammarValidationError.

### a.grammar_to_nfa() -> NFA
Convertit la grammaire régulière en automate fini non déterministe (NFA). Les variables deviennent des états, et un état final supplémentaire représente l’acceptation d’une production terminale. 

```ruby
from automatalib.grammar import RegularGrammar

regular_grammar = RegularGrammar(
    variables={"S", "A"},
    terminals={"a", "b"},
    productions={
        "S": [("a", "A"), ("b",)],
        "A": [("a",), ("",)],
    },
    start_variable="S",
)

nfa = regular_grammar.grammar_to_nfa()
```

## 3.ContextFreeGrammar
ContextFreeGrammar représente une grammaire hors contexte. Elle reprend les méthodes de Grammar, notamment parse, derive, leftmost_derivation et rightmost_derivation.

### a.grammar_to_pda() -> PDA

```ruby
from automatalib.grammar import ContextFreeGrammar

cfg = ContextFreeGrammar(
    variables={"S"},
    terminals={"a", "b"},
    productions={
        "S": [("a", "S", "b"), ("",)],
    },
    start_variable="S",
)
pda = cfg.grammar_to_pda()

```
