# III.Regex:
    
### a. Constructeurs
    Il y a 4 constructeur. à partir d'un language, à partir d'un DFA, à partir d'un regex, et à partir d'un set.

    Utilisation 

```ruby
    from regex import Regex
    expression = Regex.from_set(
        {"a", "b"},
        {"a", "bb", ""},
    )
    print(expression.regex)

    from language import Language

    langage = Language({"a", "b"}, "a|b")
    expression = Regex.from_language(langage)

    print(expression.regex)


    from automata.fa.dfa import DFA
    

    dfa = DFA(
        states={"q0", "q1"},
        input\_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"},
        },
        initial\_state="q0",
        final\_states={"q1"},
    )

    expression = Regex.from_dfa({"a"}, dfa)
    print(expression.regex)


    expression = Regex.from_regex({"a", "b"}, "a|b")
    print(expression.regex)

```
### b. to_dfa() -> DFA
Converti le Regex en DFA

```ruby 
from regex import Regex

expression = Regex({"a", "b"}, "a(b|a)*")
dfa = expression.to_dfa()

print(dfa.states)
print(dfa.final_states)

```
    
# c. simplify()
Simplifie l'expression regex donnée.

```ruby
from regex import Regex

expression = Regex({"a", "b"}, "(a|b)")
expression.simplify()

print(expression.regex)

```
    
# d. nullable()
Indique si l'expression accepte le mot vide.

```ruby
from regex import Regex

avec\_mot\_vide = Regex({"a"}, "()")
sans\_mot\_vide = Regex({"a"}, "a")

print(avec\_mot\_vide.nullable())
print(sans\_mot\_vide.nullable())

```
    
# e. AST
Renvoie l'AST De l'arbre.

```ruby
from regex import Regex

expression = Regex({"a", "b"}, "a|b")
arbre = expression.AST()

print(arbre)

```
    
# f. derivative
Renvoie la dérivé de l'expression. Accepte un à plusieurs symboles en entrée.

```ruby
from regex import Regex

expression = Regex({"a", "b"}, "ab")

print(expression.derivative("a"))

```
    
# g. firstpos
Retourne l’ensemble des positions auxquelles un symbole donné peut apparaître en premier dans l’expression.
Les positions commencent à 1 et sont attribuées aux nœuds Symbol pendant l’analyse AST. L’appel à firstpos() reconstruit l’AST ; les positions sont donc associées à l’ordre d’analyse de l’expression.

```ruby

from regex import Regex

expression = Regex({"a", "b"}, "ab|ba")

print(expression.firstpos("a"))
print(expression.firstpos("b"))

```

# h. followpos
calcule les ensembles de positions pouvant suivre immédiatement chaque position, puis retourne les positions dont le symbole correspondant est égal à l’argument.

Pour l’expression ab, la position de a est suivie par celle de b. La méthode retourne toutefois les positions associées au symbole demandé, et non le dictionnaire complet 

```ruby
from regex import Regex

expression = Regex({"a", "b"}, "ab")

print(expression.followpos("a"))

```

### Lecture de firstpos et followpos
Dans l’analyse syntaxique d’une expression régulière, chaque symbole de l’expression reçoit un numéro de position. Ces méthodes décrivent où ces positions peuvent apparaître dans les mots générés par l’expression.

firstpos (« premières positions ») : l’ensemble des positions qui peuvent contenir le premier symbole d’un mot reconnu par l’expression.
followpos (« positions suivantes ») : pour chaque position i, l’ensemble des positions qui peuvent contenir le symbole immédiatement après le symbole de position i.
Par exemple, considérons l’expression (a|b)*abb, où les occurrences de symboles sont numérotées ainsi :

(a₁|b₂)*a₃b₄b₅
firstpos vaut {1, 2, 3} : le mot peut commencer par a₁ ou b₂ grâce à l’étoile, ou par a₃ si l’étoile produit le mot vide.

Quelques entrées de followpos :

```ruby
followpos(1) = {1, 2, 3}
followpos(2) = {1, 2, 3}
followpos(3) = {4}
followpos(4) = {5}
followpos(5) = {}
```

Les positions 1 et 2 peuvent être suivies de 1 ou 2 à cause de l’étoile, ou de 3 lorsque la répétition s’arrête. Les positions 3 et 4 sont suivies respectivement de 4 et 5, car les symboles a₃b₄b₅ sont concaténés.

On peut les présenter ainsi dans la documentation : « firstpos indique les positions possibles du premier symbole ; followpos indique, pour chaque position, les positions possibles du symbole suivant. »