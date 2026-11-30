### VI Extras

La classe Extras regroupe des opérations d’analyse et de transformation pour les automates. Elle suppose que l’objet possède les attributs states, input_symbols, transitions, initial_state et final_states. Les transitions peuvent pointer vers un seul état ou vers plusieurs états.

## a. epsilon_closure(states, epsilon_symbols=("ε", "epsilon", "eps", ""))
Calcule la fermeture-ε d’un état ou d’un ensemble d’états : l’ensemble des états accessibles en ne suivant que des transitions ε.

Les symboles considérés comme ε peuvent être précisés avec epsilon_symbols.

```ruby
closure = extras.epsilon_closure({"q0"})
```

## b. accessible_states(initial_state=None)
Retourne l’ensemble des états accessibles depuis l’état initial. Si initial_state est fourni, la recherche commence depuis cet état à la place de l’état initial de l’automate.

```ruby
reachable = extras.accessible_states()
reachable_from_q1 = extras.accessible_states("q1")
```

## c. coaccessible_states()
Retourne les états depuis lesquels il est possible d’atteindre au moins un état final.
Un état final est considéré comme coaccessible.

```ruby
useful_states = extras.coaccessible_states()
```

## d .strongly_connected_components()
Retourne les composantes fortement connexes de l’automate sous forme d’une liste de frozenset. Deux états appartiennent à une même composante s’ils peuvent chacun atteindre l’autre.

```ruby
components = extras.strongly_connected_components()
```

## e. determinize(epsilon_symbols=("ε", "epsilon", "eps", ""))
Déterminise l’automate par la construction des sous-ensembles et retourne un nouvel objet AutomataExtended. Les états du nouvel automate sont des ensembles d’états de l’automate d’origine. Les transitions ε sont prises en compte au moyen de leur fermeture.
Le DFA retourné autorise les transitions partielles : les transitions vers l’ensemble vide ne sont pas ajoutées.

```ruby
dfa = extras.determinize()
```

## f. minimization_partition()
Calcule une partition de Myhill–Nerode des états accessibles. Les transitions manquantes sont traitées comme des transitions vers un état puits implicite non final.
La méthode retourne un ensemble de frozenset, chaque ensemble représentant une classe d’états équivalents.

```ruby
partition = extras.minimization_partition()
```

## g. minimize()
Construit et retourne un nouvel AutomataExtended dont les états sont les classes de la partition de minimisation.
L’automate retourné autorise les transitions partielles. Les états inaccessibles sont absents, car la partition porte uniquement sur les états accessibles.

```ruby
minimal_dfa = extras.minimize()
```

## h. distinguishing_word(other)
Recherche le mot le plus court qui est accepté par un seul des deux automates. La méthode parcourt le produit des automates en largeur.
Elle retourne None si les automates reconnaissent le même langage. Les états manquants et les symboles absents de l’alphabet d’un automate sont traités comme des états puits.

```ruby
word = extras.distinguishing_word(other)
```

## i. regex_to_automaton(regex, input_symbols)
Convertit l’automate en expression régulière à l’aide de RegexSolver.

```ruby
regex = extras.to_regex()
regex_to_automaton(regex, input_symbols)
```

Méthode de classe qui convertit une expression régulière en un NFA d’automata-lib.

```ruby
nfa = Extras.regex_to_automaton("a*b", {"a", "b"})
```

L’alphabet doit être fourni explicitement dans input_symbols.


## k. generate_exercises(regexes=(), count=10, seed=None)

Génère une liste d’exercices et de leurs réponses. Les exercices de base portent sur la conversion de l’automate en expression régulière, sa minimisation et sa déterminisation. Des exercices de conversion d’expression régulière en automate peuvent être ajoutés en fournissant des couples (regex, alphabet).
Chaque exercice est un dictionnaire contenant les clés kind, prompt et answer. seed permet de rendre l’ordre des exercices reproductible. count limite le nombre d’exercices retournés.


```ruby
exercises = extras.generate_exercises(
    regexes=[("a*b", {"a", "b"})],
    count=4,
    seed=42,
)
```

