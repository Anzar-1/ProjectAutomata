# ProjectAutomata

Projet pédagogique d’extension de la bibliothèque Python `automata-lib`, consacré à la manipulation des automates et aux liens entre automates, expressions régulières, langages et grammaires.

Le lien vers le repositoire du créateur original "eliotwrobson"  de automatalib : https://github.com/caleb531/automata

## Fonctionnalités

Le projet ajoute notamment :

- une classe `AutomataExtended`, basée sur un AFD, pour analyser et transformer des automates ;
- des opérations sur les AFD : complétion, complémentation, états accessibles et co-accessibles, élagage et déterminisation ;
- des outils d’analyse : composantes fortement connexes, partitions de minimisation et recherche d’un mot distinguant deux automates ;
- des outils liés aux expressions régulières et aux grammaires ;
- des outils de théorie des langages, notamment la résolution d’équations régulières et les monoïdes de transitions ;
- la génération d’exercices et des tests automatisés.

Le dépôt contient les extensions dans le dossier `extension/`. Le détail des fonctionnalités disponibles dépend des modules présents dans ce dossier.

## Prérequis

- Python 3.12 — version utilisée pour les tests du projet ;
- `automata-lib` 9.2.0 — version indiquée dans `requirements.txt`.
- PILLOW 12.3.0
- Numpy 2.5.3
- pyvis 0.3.2
- protrace 0.0.4

Les autres dépendances Python sont également listées dans `requirements.txt`. `automata-lib` nécessite Python 3.9 ou plus récent.

## Installation

Depuis la racine du dépôt :

```bash
git clone (SSH)
cd ProjectAutomata

python3.12 -m venv .venv
source venv/bin/activate
```
Sous windows, utilisez plutôt pour activer l'environement  :
```bash
.venv\Scripts\Activate.ps1
```
Installez ensuite les dépendances avec :
```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```
## Exemples d'utilisation:

Créer et analyser un AFD
L’exemple suivant construit un automate qui reconnaît les mots sur {a, b} se terminant par a.

```ruby

from automate import AutomataExtended

automate = AutomataExtended(
    states={"q0", "q1"},
    input_symbols={"a", "b"},
    transitions={
        "q0": {"a": "q1", "b": "q0"},
        "q1": {"a": "q1", "b": "q0"},
    },
    initial_state="q0",
    final_states={"q1"},
)

regex = Regex(automate.input_symbols, automate)
language = Language.from_dfa(automate.input_symbols , automate)
language.accept("ba") #True
language.accept("bb") #False

```

Analyser et completer une automate:

```ruby
print("Automate complet :", automate.isComplete())
print("États accessibles :", automate.accessible_states())
print("États co-accessibles :", automate.coaccessible_states())

automate_complet = automate.completion()
print("Complet après transformation :", automate_complet.isComplete()) #True

```
Compléter, trim, et minimiser:

```ruby
automate_complementaire = automate.complementarity()
automate_elague = automate.trim()
automate_minimise = automate.minimize()
```
Générer des exercices:

```ruby
    from extras import Extras

    extras = Extras()
    extras.states = automate.states
    extras.input_symbols = automate.input_symbols
    extras.transitions = automate.transitions
    extras.initial_state = automate.initial_state
    extras.final_states = automate.final_states

    exercices = extras.generate_exercises(count=3, seed=1)

    for exercice in exercices:
        print(exercice["kind"])
        print(exercice["prompt"])
        print("Réponse :", exercice["answer"])
```

