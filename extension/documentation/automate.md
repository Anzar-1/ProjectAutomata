# I.AutomataExtended :

## 1. Basics:

### a. isComplete() → bool
Vérifie si l’automate est complet.

Utilisation :
```ruby
incomplete_dfa = AutomataExtended(
			states={"q0", "q1"},
			input_symbols={"a", "b"},
			transitions={
			"q0": {"a": "q1"},
			"q1": {"a": "q1"},
			},
			initial_state="q0",
			final_states={"q1"},
			allow_partial=True,
			)
print(incomplete_dfa.isComplete()) #False
```

### b. isAWell(state : String) → bool
Vérifie si l’état en paramètre est un puit.

Utilisation :

```ruby
incomplete_dfa = AutomataExtended(
			states={"q0", "q1"},
			input_symbols={"a", "b"},
			transitions={
			"q0": {"a": "q1"},
			"q1": {"a": "q1"},
			},
			initial_state="q0",
			final_states={"q1"},
			allow_partial=True,
			)

print( incomplete_dfa.isAWell(‘q0’) )
```


### c. thereIsAWell() → state
Renvoie le puit de l'automate si il existe déjà. Sinon retourne None.

Utilisation:

```ruby
incomplete_dfa = AutomataExtended(
			states={"q0", "q1"},
			input_symbols={"a", "b"},
			transitions={
			"q0": {"a": "q1"},
			"q1": {"a": "q1"},
			},
			initial_state="q0",
			final_states={"q1"},
			allow_partial=True,
			)

print( incomplete_dfa.isAWell(‘q0’) )
```

### d. completion() → AutomataExtended
Retourne l'automate complétée de self.

Utilisation

```ruby
incomplete_dfa = AutomataExtended(
			states={"q0", "q1"},
			input_symbols={"a", "b"},
			transitions={
			"q0": {"a": "q1"},
			"q1": {"a": "q1"},
			},
			initial_state="q0",
			final_states={"q1"},
			allow_partial=True,
			)

incomplete_dfa = incomplete_dfa.completion()
```
### e. complementary() → AutomataExtended
Retourne l'automate complementaire de self.

Utilisation

```ruby
incomplete_dfa = AutomataExtended(
			states={"q0", "q1"},
			input_symbols={"a", "b"},
			transitions={
			"q0": {"a": "q1"},
			"q1": {"a": "q1"},
			},
			initial_state="q0",
			final_states={"q1"},
			allow_partial=True,
			)

incomplete_dfa = incomplete_dfa.complementary()
```
### f. accessible_states(initial_state: String ) → Set()
Retourne la liste des états accessibles

Utilisation
```ruby
incomplete_dfa = AutomataExtended(
			states={"q0", "q1"},
			input_symbols={"a", "b"},
			transitions={
			"q0": {"a": "q1"},
			"q1": {"a": "q1"},
			},
			initial_state="q0",
			final_states={"q1"},
			allow_partial=True,
			)

print(incomplete_dfa.accessible_states(incomplete_dfa.initial_state)) #q0 and q1
```

### g. coaccessible_states() →Set()
Retourne la liste des états coaccessible.

Utilisation
```ruby
incomplete_dfa = AutomataExtended(
			states={"q0", "q1"},
			input_symbols={"a", "b"},
			transitions={
			"q0": {"a": "q1"},
			"q1": {"a": "q1"},
			},
			initial_state="q0",
			final_states={"q1"},
			allow_partial=True,
			)

print(incomplete_dfa.coaccessible_states()) #q0 and q1
```

### h. trim() → AutomataExtended
Emonde l'automate.

Utilisation

```ruby
incomplete_dfa = AutomataExtended(
			states={"q0", "q1"},
			input_symbols={"a", "b"},
			transitions={
			"q0": {"a": "q1"},
			"q1": {"a": "q1"},
			},
			initial_state="q0",
			final_states={"q1"},
			allow_partial=True,
			)

incomplete_dfa = incomplete_dfa.trim()
```

### i. reverse() → AutomataExtended
Renverse l'automate

Utilisation 

```ruby
incomplete_dfa = AutomataExtended(
			states={"q0", "q1"},
			input_symbols={"a", "b"},
			transitions={
			"q0": {"a": "q1"},
			"q1": {"a": "q1"},
			},
			initial_state="q0",
			final_states={"q1"},
			allow_partial=True,
			)

incomplete_dfa = incomplete_dfa.reverse()
```
### j. print_pair_table() → dict
Affiche à l'écran et renvoie la table des classes équivalentes

Utilisation 

```ruby
incomplete_dfa = AutomataExtended(
			states={"q0", "q1"},
			input_symbols={"a", "b"},
			transitions={
			"q0": {"a": "q1"},
			"q1": {"a": "q1"},
			},
			initial_state="q0",
			final_states={"q1"},
			allow_partial=True,
			)

print(incomplete_dfa.print_pair_table())
```
### k. quotient() → AutomataExtended
Renvoie l'automate quotient de self, avec les classes d'équivalences explicitée. elle imprime aussi la tables des classes d'equivalence.

```ruby
incomplete_dfa = AutomataExtended(
			states={"q0", "q1"},
			input_symbols={"a", "b"},
			transitions={
			"q0": {"a": "q1"},
			"q1": {"a": "q1"},
			},
			initial_state="q0",
			final_states={"q1"},
			allow_partial=True,
			)

incomplete_dfa.quotient()
```


## 2. Relations entre les automates:
	
on pose:

```ruby
	dfa_1 =  AutomataExtended(
			states={"q0", "q1"},
			input_symbols={"a", "b"},
			transitions={
			"q0": {"a": "q1"},
			"q1": {"a": "q1"},
			},
			initial_state="q0",
			final_states={"q1"},
			allow_partial=True,
			)

	dfa_2 =  AutomataExtended(
			states={"q0", "q1", "q2"},
			input_symbols={"a", "b"},
			transitions={
			"q0": {"a": "q2"},
			"q1": {"a": "q1"},
			"q2": {"a": "q1"},
			},
			initial_state="q0",
			final_states={"q1"},
			allow_partial=True,
			)

```


### a. is_isomorphic(other) → bool
Prends deux automates et vérifie si ils sont isomorphes l'un de l'autre
```ruby
	dfa_1.is_isomorphic(dfa_2)
```


### b. is_equivalent(other) →bool
Prends deux automates et vérifie si ils sont équivalent l'un de l'autre
```ruby
	dfa_1.is_equivalent(dfa_2)
```


### c. language_equal(other) → bool
Prends deux automates et vérifie si leurs languages sont égaux.
```ruby
	dfa_1.language_equal(dfa_2)
```


### d. language_disjoint(other) → bool
Prends deux automates et vérifie si leurs languages sont disjoints.
```ruby
	dfa_1.language_disjoint(dfa_2)
```


### e. language_subset(other) → bool
Prends deux automates et vérifie si l'un des languages et un sous ensemble de l'autre.
```ruby
	dfa_1.language_subset(dfa_2)
```


## 3. Sauvegarde sous différents formats:
### a. to_pdf(filename)
Sauvegarde l'automate en format PDF.
```ruby
	dfa_1.to_pdf("output.pdf")
```

### b. to_TikZ(filename)
renvoie le TikZ de l'automate.
```ruby
	##dfa_1.to_TikZ("output.tex")
```

### c. to_svg(filename)
Sauvegarde l'automate en format SVG.
```ruby
	dfa_1.to_svg("output.svg")
```

## 4. Déroulage et animation :

### a. run(mot : String)
Prend un mot en paramètre, retourne un string du déroulage du mot

```ruby
print(dfa_1.run("abab"))
```

### b. animate( mot) → html
Crée un fichier html où l'execution est animée
```ruby
html = dfa.animate("aba", delay=800, output="dfa.html")
``` 
