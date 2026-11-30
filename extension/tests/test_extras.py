from extras import Extras
from automate import AutomataExtended


class ExtendedAutomaton(Extras, AutomataExtended):
    """Combine the Extras methods with the existing DFA implementation."""
    pass


class EpsilonAutomaton(Extras):
    """Small graph fixture that can hold epsilon transitions."""

    def __init__(self, states, input_symbols, transitions, initial_state, final_states):
        self.states = set(states)
        self.input_symbols = set(input_symbols)
        self.transitions = transitions
        self.initial_state = initial_state
        self.final_states = set(final_states)


def make_extras(states, alphabet, transitions, initial, finals):
    extras = Extras()
    extras.states = set(states)
    extras.input_symbols = set(alphabet)
    extras.transitions = transitions
    extras.initial_state = initial
    extras.final_states = set(finals)
    return extras


def make_dfa():
    return ExtendedAutomaton(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "q0"},
            "q1": {"a": "q1", "b": "q2"},
            "q2": {"a": "q2", "b": "q2"},
            "q3": {"a": "q3", "b": "q3"},
        },
        initial_state="q0",
        final_states={"q2"},
    )


def make_epsilon_nfa():
    return EpsilonAutomaton(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"ε": {"q1"}},
            "q1": {"a": {"q2"}},
            "q2": {},
            "q3": {},
        },
        initial_state="q0",
        final_states={"q2"},
    )


def test_epsilon_closure_from_single_state():
    automaton = make_epsilon_nfa()

    assert automaton.epsilon_closure("q0") == {"q0", "q1"}


def test_epsilon_closure_from_multiple_states():
    automaton = make_epsilon_nfa()

    assert automaton.epsilon_closure({"q0", "q2"}) == {"q0", "q1", "q2"}


def test_accessible_states():
    automaton = make_dfa()

    assert automaton.accessible_states() == {"q0", "q1", "q2"}


def test_coaccessible_states():
    automaton = make_dfa()

    assert automaton.coaccessible_states() == {"q0", "q1", "q2"}


def test_strongly_connected_components():
    automaton = make_dfa()

    components = automaton.strongly_connected_components()

    assert {frozenset(component) for component in components} == {
        frozenset({"q0"}),
        frozenset({"q1"}),
        frozenset({"q2"}),
        frozenset({"q3"}),
    }


def test_determinize_handles_epsilon_transitions():
    nfa = make_epsilon_nfa()
    dfa = nfa.determinize()

    assert dfa.initial_state == frozenset({"q0", "q1"})
    assert dfa.accepts_input("a")
    assert not dfa.accepts_input("")
    assert not dfa.accepts_input("b")


def test_determinized_transition_targets_are_declared_states():
    dfa = make_epsilon_nfa().determinize()

    for outgoing in dfa.transitions.values():
        for target in outgoing.values():
            assert target in dfa.states


def test_minimization_partition_excludes_inaccessible_state():
    automaton = make_dfa()

    partition = automaton.minimization_partition()
    partition_members = set().union(*partition)

    assert partition_members == {"q0", "q1", "q2"}
    assert all(isinstance(block, frozenset) for block in partition)


def test_minimize_returns_equivalent_dfa():
    automaton = make_dfa()
    minimized = automaton.minimize()

    assert minimized.accepts_input("ab")
    assert minimized.accepts_input("aab")
    assert not minimized.accepts_input("")
    assert not minimized.accepts_input("a")


def test_distinguishing_word_returns_none_for_equivalent_automata():
    left = make_extras(
        states={"l0"},
        alphabet={"a"},
        transitions={"l0": {"a": "l0"}},
        initial="l0",
        finals={"l0"},
    )
    right = make_extras(
        states={"r0"},
        alphabet={"a"},
        transitions={"r0": {"a": "r0"}},
        initial="r0",
        finals={"r0"},
    )

    # Confirm the test setup really gives both automata the same behavior.
    assert left.input_symbols == right.input_symbols == {"a"}
    assert left.final_states == {"l0"}
    assert right.final_states == {"r0"}
    assert left.transitions["l0"]["a"] == "l0"
    assert right.transitions["r0"]["a"] == "r0"

    assert left.distinguishing_word(right) is None



def test_distinguishing_word_returns_none_for_equivalent_automata():
    left = make_dfa()
    right = make_dfa()

    assert left.distinguishing_word(right) is None


def test_generate_exercises_respects_requested_count():
    automaton = make_dfa()

    exercises = automaton.generate_exercises(count=2, seed=1)

    assert len(exercises) == 2
    assert {exercise["kind"] for exercise in exercises} <= {
        "automaton_to_regex",
        "minimization",
        "determinization",
        "regex_to_automaton",
    }


def test_generate_exercises_returns_empty_for_zero_count():
    assert make_dfa().generate_exercises(count=0) == []

def test_epsilon_closure_handles_cycles():
    automaton = EpsilonAutomaton(
    states={"q0", "q1", "q2"},
    input_symbols={"a"},
    transitions={
        "q0": {"ε": {"q1"}},
        "q1": {"ε": {"q0", "q2"}},
        "q2": {},
    },
    initial_state="q0",
    final_states={"q2"},
)
    assert automaton.epsilon_closure({"q0"}) == {"q0", "q1", "q2"}


def test_epsilon_closure_of_state_without_epsilon_edges():
    automaton = EpsilonAutomaton(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {}, "q1": {}},
        initial_state="q0",
        final_states=set(),
    )

    assert automaton.epsilon_closure({"q1"}) == {"q1"}


def test_determinize_accepts_empty_word_when_start_closure_is_final():
    nfa = EpsilonAutomaton(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"ε": {"q1"}},
            "q1": {},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    dfa = nfa.determinize()

    assert dfa.accepts_input("")


def test_determinize_combines_targets_from_multiple_nfa_paths():
    nfa = EpsilonAutomaton(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": {"q1", "q2"}},
            "q1": {"a": {"q3"}},
            "q2": {},
            "q3": {},
        },
        initial_state="q0",
        final_states={"q3"},
    )

    dfa = nfa.determinize()

    assert dfa.accepts_input("aa")
    assert not dfa.accepts_input("")
    assert not dfa.accepts_input("a")


def test_minimization_merges_equivalent_states():
    automaton = ExtendedAutomaton(
        states={"q0", "q1", "q2", "qf"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "qf", "b": "q1"},
            "q1": {"a": "qf", "b": "q2"},
            "q2": {"a": "qf", "b": "q0"},
            "qf": {"a": "qf", "b": "qf"},
        },
        initial_state="q0",
        final_states={"qf"},
    )

    partition = automaton.minimization_partition()

    assert any({"q0", "q1", "q2"} <= set(block) for block in partition)
    assert any("qf" in block for block in partition)



def test_minimize_preserves_acceptance_for_short_words():
    automaton = ExtendedAutomaton(
        states={"q0", "q1", "q2", "qf", "qd"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "qf", "b": "qd"},
            "q1": {"a": "qf", "b": "qd"},
            "q2": {"a": "qf", "b": "qd"},
            "qf": {"a": "qf", "b": "qf"},
            "qd": {"a": "qd", "b": "qd"},
        },
        initial_state="q0",
        final_states={"qf"},
    )

    minimized = automaton.minimize()

    for word in ("", "a", "b", "aa", "ab", "ba", "bb"):
        assert minimized.accepts_input(word) == automaton.accepts_input(word)


def test_distinguishing_word_can_be_empty_word():
    left = ExtendedAutomaton(
        states={"p"},
        input_symbols={"a"},
        transitions={"p": {"a": "p"}},
        initial_state="p",
        final_states={"p"},
    )
    right = ExtendedAutomaton(
        states={"q"},
        input_symbols={"a"},
        transitions={"q": {"a": "q"}},
        initial_state="q",
        final_states=set(),
    )

    assert left.distinguishing_word(right) == ""


def test_distinguishing_word_handles_different_alphabets():
    left = ExtendedAutomaton(
        states={"p0", "p1"},
        input_symbols={"a"},
        transitions={"p0": {"a": "p1"}, "p1": {"a": "p1"}},
        initial_state="p0",
        final_states={"p1"},
    )
    right = ExtendedAutomaton(
        states={"q0"},
        input_symbols={"b"},
        transitions={"q0": {"b": "q0"}},
        initial_state="q0",
        final_states=set(),
    )

    assert left.distinguishing_word(right) == "a"

def test_distinguishing_word_returns_shortest_counterexample():
    left = make_extras(
        states={"l0", "l1"},
        alphabet={"a", "b"},
        transitions={
            "l0": {"a": "l1"},
            "l1": {"a": "l1"},
        },
        initial="l0",
        finals={"l1"},
    )
    right = make_extras(
        states={"r0"},
        alphabet={"a", "b"},
        transitions={"r0": {"a": "r0"}},
        initial="r0",
        finals=set(),
    )

    assert left.distinguishing_word(right) == "a"


def test_distinguishing_word_returns_empty_string_when_epsilon_differs():
    left = make_extras(
        states={"l0"},
        alphabet={"a"},
        transitions={"l0": {}},
        initial="l0",
        finals={"l0"},
    )
    right = make_extras(
        states={"r0"},
        alphabet={"a"},
        transitions={"r0": {}},
        initial="r0",
        finals=set(),
    )

    assert left.distinguishing_word(right) == ""


def test_distinguishing_word_returns_none_for_equivalent_automata():
    left = make_extras(
        states={"l0"},
        alphabet={"a"},
        transitions={"l0": {"a": "l0"}},
        initial="l0",
        finals={"l0"},
    )
    right = make_extras(
        states={"r0"},
        alphabet={"a"},
        transitions={"r0": {}},
        initial="r0",
        finals={"r0"},
    )

    assert left.distinguishing_word(right) is None


