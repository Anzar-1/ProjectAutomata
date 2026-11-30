import pytest

from grammar import Grammar, ContextFreeGrammar
from automata.base.exceptions import RejectionException


def test_derive_applies_epsilon_production():
    grammar = Grammar(
        variables={"S"},
        terminals={"a"},
        productions={"S": [("",)]},
        start_variable="S",
    )

    assert grammar.derive(("S",), 0, ("",)) == ()


def test_derive_rejects_non_variable_at_index():
    grammar = Grammar(
        variables={"S"},
        terminals={"a"},
        productions={"S": [("a",)]},
        start_variable="S",
    )

    with pytest.raises(ValueError):
        grammar.derive(("a",), 0, ("a",))


def test_leftmost_derivation_obeys_step_limit():
    grammar = Grammar(
        variables={"S", "A"},
        terminals={"a"},
        productions={
            "S": [("A",)],
            "A": [("a",)],
        },
        start_variable="S",
    )

    with pytest.raises(ValueError):
        grammar.leftmost_derivation("a", max_steps=1)


def test_rightmost_derivation_obeys_step_limit():
    grammar = Grammar(
        variables={"S", "A"},
        terminals={"a"},
        productions={
            "S": [("A",)],
            "A": [("a",)],
        },
        start_variable="S",
    )

    with pytest.raises(ValueError):
        grammar.rightmost_derivation("a", max_steps=1)


def test_parse_epsilon_word():
    grammar = Grammar(
        variables={"S"},
        terminals={"a"},
        productions={"S": [("",)]},
        start_variable="S",
    )

    tree = grammar.parse(grammar, "")

    assert tree.root.symbol == "S"
    assert tree.root.children[0].symbol == ""


def test_parse_rejects_extra_input():
    grammar = Grammar(
        variables={"S"},
        terminals={"a"},
        productions={"S": [("a",)]},
        start_variable="S",
    )

    with pytest.raises(ValueError):
        grammar.parse(grammar, "aa")

@pytest.fixture
def anbn_grammar():
    """Grammaire S → aSb | ε, qui génère aⁿbⁿ."""
    return ContextFreeGrammar(
        variables={"S"},
        terminals={"a", "b"},
        productions={
            "S": [
                ("a", "S", "b"),
                (),  # ε
            ]
        },
        start_variable="S",
    )


def accepts(pda, word):
    """Retourne True si le PDA accepte le mot, False s'il le rejette."""
    try:
        pda.read_input(word)
        return True
    except RejectionException:
        return False


def test_grammar_to_pda_returns_npda(anbn_grammar):
    from automata.pda.npda import NPDA

    pda = anbn_grammar.grammar_to_pda()

    assert isinstance(pda, NPDA)


@pytest.mark.parametrize("word", ["", "ab", "aabb", "aaabbb"])
def test_pda_accepts_words_in_grammar_language(anbn_grammar, word):
    pda = anbn_grammar.grammar_to_pda()

    assert accepts(pda, word)


@pytest.mark.parametrize("word", ["a", "b", "aab", "abb", "ba"])
def test_pda_rejects_words_not_in_grammar_language(anbn_grammar, word):
    pda = anbn_grammar.grammar_to_pda()

    assert not accepts(pda, word)


def test_pda_accepts_epsilon_for_epsilon_production():
    grammar = ContextFreeGrammar(
        variables={"S"},
        terminals={"a"},
        productions={"S": [()]},
        start_variable="S",
    )

    pda = grammar.grammar_to_pda()

    assert accepts(pda, "")


def test_pda_accepts_single_terminal():
    grammar = ContextFreeGrammar(
        variables={"S"},
        terminals={"a"},
        productions={"S": [("a",)]},
        start_variable="S",
    )

    pda = grammar.grammar_to_pda()

    assert accepts(pda, "a")
    assert not accepts(pda, "")
    assert not accepts(pda, "aa")


def test_pda_handles_multiple_productions_for_one_variable():
    grammar = ContextFreeGrammar(
        variables={"S"},
        terminals={"a", "b"},
        productions={
            "S": [
                ("a",),
                ("b",),
            ]
        },
        start_variable="S",
    )

    pda = grammar.grammar_to_pda()

    assert accepts(pda, "a")
    assert accepts(pda, "b")
    assert not accepts(pda, "")
    assert not accepts(pda, "ab")