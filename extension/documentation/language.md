# II.Language:

### a. Constructeurs
Il y a 3 constructeur en tout. Un à construire à partir d'un regex (String), l'autre à partir d'un set, et un autre à partir d'une DFA.

Utilisation 

```ruby
    from language import Language
    from automata.da.dfa import DFA

    language1 = Language.from_dfa(dfa1.input_symbols, dfa1)
    language2 = Language.from_regex({'0', '1'},"01*")
    language3 = Language.from_set({'0', '1'},("01", "10", "11"))

```

### b. accept(mot) -> bool
Renvoie vrai si le language accepte le mot.

```ruby
    language2.accept("01") #True
    language2.accept("00") #False
```


### c. to_regex() -> Regex
Renvoie le regex (classe) d'un language

```ruby
    from regex import Regex

    regex: Regex = language.to_regex()
```

### d. to_dfa() -> AutomataExtended
Renvoie l'automate à état fini déterministe associé au language.

```ruby
    from automate import AutomataExtended

    dfa: AutomataExtended = language.to_dfa()
```

### e. reverse()
Renvoie le language renversé de self.
```ruby
language2.reverse()
```

### f. concatenate(other)
Concatine un language avec un autre.
```ruby
language2.concatenate(language3)
```

### g. union(other)
Unit un langugage à un autre.
```ruby
language2.union(language3)
```

### h. shuffle(other)
Mélange deux language entre eux.
```ruby
language2.shuffle(language3)
```

### i. star()
applique ()* au language
```ruby
language2.star()
```

### j. to_cfg() -> dict
transforme le language en dictionaire pouvant être interprété en grammaire linéaire
```ruby
print(language2.to_cfg())
```