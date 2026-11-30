# tests/test_automatalib_features.py

import pytest

from regex import Regex
from language import Language 
from automate import AutomataExtended
from grammar import Grammar


def make_grammar():
    # S -> aS | b
    return Grammar(
        {"S"},
        {"a", "b"},
        {"S": [("a", "S"), ("b",)]},
        "S",
    )


def test_regex_firstpos_and_derivative():
    regex = Regex({"a", "b"}, "ab")

    assert regex.firstpos() == {1}
    assert regex.derivative("a") == "b"


def test_regex_followpos():
    regex = Regex({"a", "b"}, "ab")

    follow = regex.followpos()
    assert 2 in follow[1]


def test_grammar_derive():
    grammar = make_grammar()

    # S => b
    assert grammar.derive(("S",), 0, ("b",)) == ("b",)


def test_grammar_leftmost_derivation():
    grammar = make_grammar()

    result = grammar.leftmost_derivation(("S",), ("a", "a", "b"))

    assert result[0] == ("S",)
    assert result[-1] == ("a", "a", "b")


def test_grammar_rightmost_derivation():
    grammar = make_grammar()

    result = grammar.rightmost_derivation(("S",), ("a", "a", "b"))

    assert result[0] == ("S",)
    assert result[-1] == ("a", "a", "b")


def test_grammar_parse_returns_tree():
    grammar = make_grammar()

    tree = grammar.parse(("a", "a", "b"))
    assert tree is not None


def test_language_accept():
    language = Language({"a", "b"}, "a*b")

    assert language.accept("b")
    assert language.accept("aab")
    assert not language.accept("")
    assert not language.accept("aba")


def test_language_to_dfa():
    dfa = Language({"a", "b"}, "a*b").to_dfa()

    # automata-lib DFAs expose accepts_input(), not run().
    assert dfa.accepts_input("aab")
    assert not dfa.accepts_input("aba")


def make_partial_dfa():
    return AutomataExtended(
        states={"q0", "q1"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1", "b": "q0"},
        },
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True,
    )

def test_dfa_completion():
    dfa = make_partial_dfa()

    assert not dfa.isComplete()
    completed = dfa.completion()

    assert completed.isComplete()


def test_dfa_complementarity():
    dfa = make_partial_dfa()

    complement = dfa.complementarity()

    assert complement.run("a")[-1] == "reject"
    assert complement.run("b")[-1] == "accept"


def test_dfa_trim_removes_unhelpful_states():
    dfa = make_dfa_with_dead_state()

    trimmed = dfa.trim()

    assert trimmed.states == {"q0", "q1"}


def test_dfa_accessible_states():
    dfa = make_partial_dfa()

    assert dfa.accessible_states("q0") == {"q0", "q1"}


def make_dfa_with_dead_state():
    return AutomataExtended(
        states={"q0", "q1", "dead"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"},
            "dead": {"a": "dead"},
        },
        initial_state="q0",
        final_states={"q1"},
        allow_partial=False,
    )


def test_dfa_coaccessible_states():
    dfa = make_dfa_with_dead_state()

    assert dfa.coaccessible_states() == {"q0", "q1"}

# tests/test_formal_language_tools.py

import pytest
from automata.fa.dfa import DFA

from formal_language_tool import (
    MyhillNerodePartition,
    RegexSolver,
    SyntacticMonoid,
    SystemOfEquations,
    TransitionMonoid,
)


def make_even_a_dfa():
    """Accepts strings with an even number of a's."""
    return DFA(
        states={"even", "odd"},
        input_symbols={"a"},
        transitions={
            "even": {"a": "odd"},
            "odd": {"a": "even"},
        },
        initial_state="even",
        final_states={"even"},
    )


def make_redundant_dfa():
    """Two equivalent accepting states; minification should merge them."""
    return DFA(
        states={"start", "accept_1", "accept_2", "dead"},
        input_symbols={"a"},
        transitions={
            "start": {"a": "accept_1"},
            "accept_1": {"a": "accept_2"},
            "accept_2": {"a": "accept_2"},
            "dead": {"a": "dead"},
        },
        initial_state="start",
        final_states={"accept_1", "accept_2"},
    )


def test_arden_solver_handles_self_loop():
    # X = aX | b, so X = a*b
    solver = SystemOfEquations({
        "X": ({"X": "a"}, "b"),
    })

    assert solver.solve() == {"X": "((a)*)(b)"}


def test_arden_solver_handles_dependency_between_equations():
    result = SystemOfEquations({
        "X": ({"Y": "a"}, "b"),
        "Y": ({}, "c"),
    }).solve()

    assert result["Y"] == "c"
    assert result["X"] == "(b|(a)(c))"



def test_arden_solver_rejects_unknown_variable():
    with pytest.raises(ValueError, match="Unknown equation variables"):
        SystemOfEquations({
            "X": ({"Y": "a"}, "b"),
        })


def test_regex_solver_from_dfa_returns_regex():
    solver = RegexSolver.from_dfa(make_even_a_dfa())

    regex = solver.solve()

    assert isinstance(regex, str)
    assert regex


def test_transition_monoid_contains_identity_and_generators():
    monoid = TransitionMonoid(make_even_a_dfa())

    assert monoid.identity in monoid.elements
    assert monoid.generators["a"] in monoid.elements
    # The even-a DFA induces identity and the swap transformation.
    assert len(monoid.elements) == 2


def test_transition_monoid_word_transformation():
    monoid = TransitionMonoid(make_even_a_dfa())

    assert monoid.word_transformation("") == monoid.identity
    assert monoid.word_transformation("aa") == monoid.identity
    assert monoid.word_transformation("a") == monoid.generators["a"]


def test_transition_monoid_rejects_symbol_outside_alphabet():
    monoid = TransitionMonoid(make_even_a_dfa())

    with pytest.raises(ValueError, match="not in the DFA alphabet"):
        monoid.word_transformation("b")


def test_transition_monoid_composition():
    monoid = TransitionMonoid(make_even_a_dfa())
    swap = monoid.generators["a"]

    assert monoid.compose(monoid.identity, swap) == swap
    assert monoid.compose(swap, swap) == monoid.identity


def test_syntactic_monoid_of_even_a_language():
    monoid = SyntacticMonoid(make_even_a_dfa())

    assert monoid.identity in monoid.elements
    assert monoid.generators["a"] in monoid.elements
    assert len(monoid.elements) == 2


def test_myhill_nerode_partition_merges_equivalent_states():
    partition = MyhillNerodePartition(make_redundant_dfa())

    assert partition.equivalent("accept_1", "accept_2")
    assert not partition.equivalent("start", "accept_1")
    assert not partition.equivalent("dead", "accept_1")


def test_myhill_nerode_classes_are_frozensets():
    partition = MyhillNerodePartition(make_redundant_dfa())

    assert all(isinstance(block, frozenset) for block in partition.classes)
    assert {"accept_1", "accept_2"} in partition.classes

def test_arden_solver_preserves_epsilon_solution():
    # X = ε, so X denotes just the empty word.
    result = SystemOfEquations({
        "X": ({}, "ε"),
    }).solve()

    assert result["X"] == "ε"


def test_arden_solver_returns_empty_language_without_constant_or_loop():
    # X = ∅, so X denotes no words.
    result = SystemOfEquations({
        "X": ({}, "∅"),
    }).solve()

    assert result["X"] == "∅"


def test_arden_solver_self_loop_with_empty_constant():
    # X = aX | ∅ has the empty language as its least solution.
    result = SystemOfEquations({
        "X": ({"X": "a"}, "∅"),
    }).solve()

    assert result["X"] == "∅"


def test_arden_solver_keeps_one_way_dependency():
    # X = aY | b; Y = c
    result = SystemOfEquations({
        "X": ({"Y": "a"}, "b"),
        "Y": ({}, "c"),
    }).solve()

    assert result["X"] == "(b|(a)(c))"
    assert result["Y"] == "c"


def test_arden_solver_rejects_reference_to_undefined_variable():
    with pytest.raises(ValueError, match="Unknown equation variables"):
        SystemOfEquations({
            "X": ({"MISSING": "a"}, "∅"),
        })


def test_transition_monoid_is_closed_under_composition():
    monoid = TransitionMonoid(make_even_a_dfa())

    for first in monoid.elements:
        for second in monoid.elements:
            assert monoid.compose(first, second) in monoid.elements


def test_transition_monoid_identity_acts_as_identity():
    monoid = TransitionMonoid(make_even_a_dfa())

    for transformation in monoid.elements:
        assert monoid.compose(monoid.identity, transformation) == transformation
        assert monoid.compose(transformation, monoid.identity) == transformation


def test_transition_monoid_two_a_symbols_induce_identity():
    monoid = TransitionMonoid(make_even_a_dfa())

    assert monoid.word_transformation("aa") == monoid.identity


def test_syntactic_monoid_elements_are_closed_under_composition():
    monoid = SyntacticMonoid(make_even_a_dfa())

    for first in monoid.elements:
        for second in monoid.elements:
            assert monoid.compose(first, second) in monoid.elements


def test_myhill_nerode_partition_covers_reachable_states():
    dfa = make_redundant_dfa()
    partition = MyhillNerodePartition(dfa)

    covered = set().union(*partition.classes)
    assert covered == {"start", "accept_1", "accept_2"}


def test_myhill_nerode_equivalence_is_symmetric():
    partition = MyhillNerodePartition(make_redundant_dfa())

    assert partition.equivalent("accept_1", "accept_2")
    assert partition.equivalent("accept_2", "accept_1")


def test_regex_solver_returns_same_result_through_both_entry_points():
    dfa = make_even_a_dfa()

    direct = RegexSolver(dfa).solve()
    via_factory = RegexSolver.from_dfa(dfa).solve()

    assert isinstance(direct, str)
    assert direct
    assert via_factory == direct

