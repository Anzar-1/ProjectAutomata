from collections import deque

import pytest

from language import Language

def generate_words(grammar, max_steps=20):
    productions = grammar["productions"]
    start = grammar["start"]
    variables = set(productions)

    # Each item is (current sentential form, number of expansion steps).
    pending = [( (start,), 0 )]
    words = set()

    while pending:
        form, steps = pending.pop()

        if steps > max_steps:
            continue

        # If the form has no variables, it is a complete terminal word.
        variable_index = next(
            (
                i for i, symbol in enumerate(form)
                if symbol in variables
            ),
            None,
        )

        if variable_index is None:
            words.add("".join(form))
            continue

        variable = form[variable_index]

        for replacement in productions[variable]:
            new_form = (
                form[:variable_index]
                + replacement
                + form[variable_index + 1:]
            )
            pending.append((new_form, steps + 1))

    return words



import pytest


def make_language(regex, alphabet):
    return Language(alphabet, regex)


@pytest.mark.parametrize(
    ("regex", "alphabet", "accepted", "rejected"),
    [
        ("a", {"a"}, {"a"}, {"", "b", "aa"}),
        ("a|b", {"a", "b"}, {"a", "b"}, {"", "ab", "c"}),
        ("ab", {"a", "b"}, {"ab"}, {"", "a", "b", "ba"}),
        ("a*", {"a"}, {"", "a", "aa", "aaa"}, {"b", "ab"}),
    ],
)
def test_language_accept(regex, alphabet, accepted, rejected):
    language = make_language(regex, alphabet)

    for word in accepted:
        assert language.accept(word)

    for word in rejected:
        assert not language.accept(word)


def test_language_union():
    language = make_language("a", {"a", "b"})
    other = make_language("b", {"a", "b"})

    language.union(other)

    assert language.accept("a")
    assert language.accept("b")
    assert not language.accept("")
    assert not language.accept("ab")


def test_language_concatenate():
    language = make_language("a", {"a", "b"})
    other = make_language("b", {"a", "b"})

    language.concatenate(other)

    assert language.accept("ab")
    assert not language.accept("a")
    assert not language.accept("b")
    assert not language.accept("ba")


def test_language_reverse():
    language = make_language("abc", {"a", "b", "c"})

    language.reverse()

    assert language.accept("cba")
    assert not language.accept("abc")


def test_language_shuffle():
    language = make_language("a", {"a", "b"})
    other = make_language("b", {"a", "b"})

    language.shuffle(other)

    assert language.accept("ab")
    assert language.accept("ba")
    assert not language.accept("a")
    assert not language.accept("b")
    assert not language.accept("aa")


def test_language_star():
    language = make_language("ab", {"a", "b"})
    result = language.star()

    assert result.accept("")
    assert result.accept("ab")
    assert result.accept("abab")
    assert not result.accept("a")
    assert not result.accept("aba")

def test_language_to_dfa_preserves_acceptance():
    language = make_language("a(b|c)*", {"a", "b", "c"})
    dfa = language.to_dfa()

    for word in ("a", "ab", "ac", "abbc", "accc"):
        assert dfa.accepts_input(word) == language.accept(word)

    for word in ("", "b", "ba", "ca"):
        assert dfa.accepts_input(word) == language.accept(word)

def test_language_to_cfg_preserves_acceptance_for_short_words():
    language = make_language("a(b|c)*", {"a", "b", "c"})
    grammar = language.to_cfg()
    generated = generate_words(grammar, max_steps=8)

    # Compare all words over this alphabet up to length 4.
    from itertools import product

    alphabet = ("a", "b", "c")
    words = [""]
    for length in range(1, 5):
        words.extend(
            "".join(chars)
            for chars in product(alphabet, repeat=length)
        )

    for word in words:
        assert (word in generated) == language.accept(word)
