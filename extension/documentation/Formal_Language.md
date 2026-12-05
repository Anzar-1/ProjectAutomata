# V.Formal_Language
Le module fournit des outils pour convertir un DFA en expression régulière, résoudre des systèmes d’équations régulières et analyser les transformations induites par les mots.

## 1.SystemOfEquations()
Résout un système fini d’équations linéaires sur les langages réguliers en appliquant le lemme d’Arden. Le constructeur reçoit un dictionnaire associant à chaque variable ses coefficients et sa constante 

Chaque équation est représentée par le couple (coefficients, constante). Dans coefficients, les clés sont les variables de l’équation et les valeurs sont les expressions régulières qui les précèdent. Les constantes et expressions régulières sont fournies sous forme de chaînes.
    
### b. solve() -> dic (dictionnaire de solutions)
Retourne un dictionnaire associant à chaque variable son expression régulière solution. Une ValueError est levée si une équation fait référence à une variable absente du système.

```ruby
equations = {
    "X": ({"X": "a", "Y": "b"}, "ε"),
    "Y": ({"X": "c"}, "∅"),
}

system = SystemOfEquations(equations)
solutions = system.solve()
```

## 2. RegexSolver()
Convertit un DFA en expression régulière à l’aide de la représentation GNFA d’automata-lib.

### b. solve()
Retourne une chaîne représentant une expression régulière équivalente au langage reconnu par le DFA.

```ruby
solver = RegexSolver.from_dfa(dfa)
regex = solver.solve()
```

## 3.TransitionMonoid()
Calcule le monoïde de transition d’un DFA. Chaque élément représente la transformation des états induite par un mot. Les transformations sont stockées sous forme de tuples : chaque entrée indique l’indice de l’état atteint depuis l’état correspondant. La valeur -1 représente une transition absente


### b. compose(first, second) -> tuple
Compose deux transformations en appliquant d’abord first, puis second.

```ruby
monoid = TransitionMonoid(dfa)
transformations = monoid.elements  #Attribut contenant l’ensemble des transformations du monoïde, y compris l’identité.
combined = monoid.compose(first, second)
```

### c. word_transformation(word) -> TransitionMonoid

Retourne la transformation induite par le mot donné. Lève une ValueError si le mot contient un symbole qui n’appartient pas à l’alphabet du DFA.

```ruby
transformation = monoid.word_transformation("ab")
```

## 4.SyntacticMonoid()
Calcule le monoïde de transition du DFA minimal équivalent à l’automate fourni. Le constructeur minimise le DFA avant de calculer les transformations.

SyntacticMonoid hérite aussi des méthodes publiques de TransitionMonoid, notamment compose() et word_transformation().

```ruby
syntactic_monoid = SyntacticMonoid(dfa)
classes = syntactic_monoid.elements #Attribut contenant les transformations du monoïde de l’automate minimal.
```

## 5.MyhillNerodePartition()
Calcule les classes d’équivalence de Myhill–Nerode des états accessibles d’un DFA. Deux états sont dans la même classe si les mots acceptés à partir de ces états sont identiques.

### a. equivalent(state_a , state_b)
Retourne True si les deux états appartiennent à la même classe, et False sinon.

```ruby
partition = MyhillNerodePartition(dfa)

for equivalence_class in partition.classes:
    print(equivalence_class) #Attribut contenant les classes sous forme d’un ensemble de frozenset (partition.classes)


partition.equivalent(state_a, state_b)

```


