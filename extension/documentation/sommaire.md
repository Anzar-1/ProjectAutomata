# Documentation Automata-Extended:

## I.AutomataExtended :
### 1. Basics:
	a. isComplete() → bool
	b. isAWell() → bool
	c. thereIsAWell() → state
	d. completion() → AutomataExtended
	e. complementary() → AutomataExtended
	f. accessible_states(initial_state: String) → Set()
	g. coaccessible_states() →Set()
	h. trim() → AutomataExtended
	i. reverse() → AutomataExtended
	j. print_pair_table() → dict
	k. quotient() → AutomataExtended
### 2. Relations entre les automates:
	a. is_isomorphic(other) → bool
	b. is_equivalent(other) →bool
	c. language_equal(other) → bool
	d. language_disjoint(other) → bool
	e. language_subset(other) → bool
### 3. Sauvegarde sous différents formats:
	a. to_pdf(filename)
	b. to_TikZ(filename)
	c. to_svg(filename)
### 4. Déroulage et animation :
	a. run(mot : String)
	b. animate( mot) → html


## II.Language:
    a. Constructeurs
    b. accept(mot) -> bool
    c. to_regex() -> Regex
    d. to_dfa() -> AutomataExtended
    e. reverse()
    f. concatenate(other)
    g. union(other)
    h. shuffle(other)
    i. star()
    j. to_cfg()

## III.Regex:
    a. Constructeurs
    b. to_dfa()
    c. simplify()
    d. nullable()
    e. AST
    f. derivative
    g. firstpos
    h. followpos

## IV.Grammar:
### 1.General
    a.Constructeur
    b.parse(cfg, mot)
    c.derive(sentential_form, index, replacement)
    d.leftmost_derivation(target_word)
    e.rightmost_derivation(target_word)
### 2.RegularGrammar
    a.grammar_to_nfa() -> NFA
### 3.ContextFreeGrammar
    a.grammar_to_pda() -> PDA

## V.Formal_Language

### 1.SystemOfEquations()
    a. Constructeur
    b. solve() -> dic (dictionnaire de solutions)

### 2.RegexSolver()
    a. Constructeur
    b. solve()

### 3.TransitionMonoid()
    a. Constructeurs
    b. compose(first, second) -> tuple
    c. word_transformation(word) -> TransitionMonoid

### 4.SyntacticMonoid()

### 5.MyhillNerodePartition()
    a. equivalent(state_a , state_b)

## VI.Extras
    a. epsilon_closure(states, epsilon_symbols=("ε", "epsilon", "eps", ""))
    b. accessible_states(initial_state=None)
    c. coaccessible_states()
    d. strongly_connected_components()
    e. strongly_connected_components()
    f. determinize(epsilon_symbols=("ε", "epsilon", "eps", ""))
    g. minimization_partition()
    h. minimize()
    i. distinguishing_word(other)
    j. regex_to_automaton(regex, input_symbols)
    k. generate_exercises(regexes=(), count=10, seed=None) 
