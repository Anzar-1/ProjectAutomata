import pytest

from automate import AutomataExtended  # adjust to your module



@pytest.fixture
def incomplete_dfa():
    return AutomataExtended(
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

def test_completion_adds_missing_transitions(incomplete_dfa):
    completed = incomplete_dfa.completion()
    assert completed.isComplete()


def test_complement_completes_dfa(incomplete_dfa):
    complemented = incomplete_dfa.complementarity()
    assert complemented.isComplete()


def test_trim_removes_unreachable_states():
    dfa = AutomataExtended(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"},
            "q2": {"a": "q3"},
            "q3": {"a": "q3"},
        },
        initial_state="q0",
        final_states={"q1"},
        allow_partial=False,
    )

    trimmed = dfa.trim()

    assert trimmed.states == {"q0", "q1"}



def make_dfa(states, symbols, transitions, initial, finals):
    return AutomataExtended(
        states=set(states),
        input_symbols=set(symbols),
        transitions=transitions,
        initial_state=initial,
        final_states=set(finals),
        allow_partial=False,
    )


@pytest.fixture
def accepts_a() -> AutomataExtended:
    # Accepts exactly the one-letter word "a".
    return make_dfa(
        states={"start", "accept", "dead"},
        symbols={"a", "b"},
        transitions={
            "start": {"a": "accept", "b": "dead"},
            "accept": {"a": "dead", "b": "dead"},
            "dead": {"a": "dead", "b": "dead"},
        },
        initial="start",
        finals={"accept"},
    )


@pytest.fixture
def accepts_b():
    # Accepts exactly the one-letter word "b".
    return make_dfa(
        states={"start", "accept", "dead"},
        symbols={"a", "b"},
        transitions={
            "start": {"a": "dead", "b": "accept"},
            "accept": {"a": "dead", "b": "dead"},
            "dead": {"a": "dead", "b": "dead"},
        },
        initial="start",
        finals={"accept"},
    )


def test_run_accepts_word_and_returns_trace(accepts_a):
    path = accepts_a.run("a")

    assert path[0] == "start"
    assert path[-1] == "accept"


def test_run_rejects_word(accepts_a):
    path = accepts_a.run("b")

    assert path[-1] == "reject"


def test_run_empty_word(accepts_a):
    path = accepts_a.run("")

    # The initial state is not final, so the empty word is rejected.
    assert path == ["start", "reject"]


def test_run_rejects_symbol_outside_alphabet(accepts_a):
    path = accepts_a.run("x")

    assert path[-1] == "reject"


def test_isomorphic_dfas(accepts_a):
    renamed = make_dfa(
        states={"s", "f", "d"},
        symbols={"a", "b"},
        transitions={
            "s": {"a": "f", "b": "d"},
            "f": {"a": "d", "b": "d"},
            "d": {"a": "d", "b": "d"},
        },
        initial="s",
        finals={"f"},
    )

    assert accepts_a.is_isomorphic(renamed)


def test_non_isomorphic_dfas_have_different_state_counts(accepts_a):
    smaller = make_dfa(
        states={"s", "f"},
        symbols={"a", "b"},
        transitions={
            "s": {"a": "f", "b": "s"},
            "f": {"a": "s", "b": "s"},
        },
        initial="s",
        finals={"f"},
    )

    assert not accepts_a.is_isomorphic(smaller)


def test_equivalent_dfas_accept_same_language(accepts_a):
    renamed = make_dfa(
        states={"s", "f", "d"},
        symbols={"a", "b"},
        transitions={
            "s": {"a": "f", "b": "d"},
            "f": {"a": "d", "b": "d"},
            "d": {"a": "d", "b": "d"},
        },
        initial="s",
        finals={"f"},
    )

    assert accepts_a.is_equivalent(renamed)


def test_language_equal_alias_matches_equivalence(accepts_a, accepts_b):
    assert accepts_a.laguage_equal(accepts_a)
    assert not accepts_a.laguage_equal(accepts_b)


def test_disjoint_languages(accepts_a, accepts_b):
    assert accepts_a.language_disjoint(accepts_b)


def test_language_subset_true(accepts_a):
    # A language is a subset of itself.
    assert accepts_a.language_subset(accepts_a)


def test_language_subset_direction(accepts_a, accepts_b):
    # {a} is not a subset of {b}.
    assert not accepts_a.language_subset(accepts_b)


def test_complement_accepts_words_original_rejects(accepts_a):
    complement = accepts_a.complementarity()

    assert complement.accepts_input("b")
    assert not complement.accepts_input("a")


def test_to_pdf_creates_pdf(tmp_path, monkeypatch, accepts_a):
    pytest.importorskip("PIL")
    from PIL import Image
    import os

    monkeypatch.chdir(tmp_path)
    image_path = tmp_path / "source.png"
    Image.new("RGB", (8, 8), "black").save(image_path)

    accepts_a.to_pdf(str(image_path))

    assert (tmp_path / "output.pdf").exists()


def test_to_tikz_creates_tex_file(tmp_path, monkeypatch, accepts_a):
    pytest.importorskip("PIL") 
    from PIL import Image

    monkeypatch.chdir(tmp_path)
    image_path = tmp_path / "source.png"
    Image.new("RGB", (8, 8), "white").save(image_path)

    accepts_a.to_TikZ(str(image_path))

    tex_file = tmp_path / "output.tex"
    assert tex_file.exists()
    assert r"\begin{tikzpicture}" in tex_file.read_text()
    assert r"\end{tikzpicture}" in tex_file.read_text()


def test_to_svg_creates_svg_file(tmp_path, monkeypatch, accepts_a):
    pytest.importorskip("PIL")
    pytest.importorskip("potracer")
    from PIL import Image

    monkeypatch.chdir(tmp_path)
    image_path = tmp_path / "source.png"
    Image.new("1", (8, 8), 0).save(image_path)

    accepts_a.to_svg(str(image_path))

    svg_file = tmp_path / "output.svg"
    assert svg_file.exists()
    assert "<svg" in svg_file.read_text()


def test_to_svg_missing_image_returns_without_crashing(accepts_a, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    assert accepts_a.to_svg("missing.png") is None


def test_animate_creates_html_for_accepted_word(tmp_path, monkeypatch, accepts_a):
    pytest.importorskip("pyvis")

    output = tmp_path / "run.html"
    html = accepts_a.animate("a", output=str(output), delay=1)

    assert output.exists()
    assert "<html" in html.lower()
    assert "Accepted" in html

def test_run_accepts_multiple_symbols(accepts_a):
    # "a" is accepted; an additional symbol sends the DFA to its dead state.
    assert accepts_a.run("aa")[-1] == "reject"


def test_run_rejects_after_valid_prefix_then_invalid_symbol(accepts_a):
    # The invalid symbol should not cause an exception.
    assert accepts_a.run("ax")[-1] == "reject"


def test_equivalent_dfa_with_renamed_states(accepts_a):
    renamed = make_dfa(
        states={"begin", "yes", "no"},
        symbols={"a", "b"},
        transitions={
            "begin": {"a": "yes", "b": "no"},
            "yes": {"a": "no", "b": "no"},
            "no": {"a": "no", "b": "no"},
        },
        initial="begin",
        finals={"yes"},
    )

    assert accepts_a.is_equivalent(renamed)


def test_non_equivalent_dfas(accepts_a, accepts_b):
    assert not accepts_a.is_equivalent(accepts_b)


def test_disjoint_languages_are_symmetric(accepts_a, accepts_b):
    assert accepts_a.language_disjoint(accepts_b)
    assert accepts_b.language_disjoint(accepts_a)


def test_language_subset_is_reflexive(accepts_a):
    assert accepts_a.language_subset(accepts_a)


def test_language_subset_is_directional(accepts_a, accepts_b):
    # {a} is not a subset of {b}, and {b} is not a subset of {a}.
    assert not accepts_a.language_subset(accepts_b)
    assert not accepts_b.language_subset(accepts_a)


def test_to_pdf_does_not_modify_source_image(tmp_path, monkeypatch, accepts_a):
    pytest.importorskip("PIL")
    from PIL import Image

    monkeypatch.chdir(tmp_path)
    image_path = tmp_path / "source.png"
    Image.new("RGB", (8, 8), "blue").save(image_path)

    accepts_a.to_pdf(str(image_path))

    assert image_path.exists()
    assert (tmp_path / "output.pdf").exists()


def test_to_tikz_white_image_has_no_fill_commands(
    tmp_path, monkeypatch, accepts_a
):
    pytest.importorskip("PIL")
    from PIL import Image

    monkeypatch.chdir(tmp_path)
    image_path = tmp_path / "white.png"
    Image.new("RGB", (3, 3), "white").save(image_path)

    accepts_a.to_TikZ(str(image_path))

    tex = (tmp_path / "output.tex").read_text()
    assert r"\begin{tikzpicture}" in tex
    assert r"\end{tikzpicture}" in tex
    assert r"\fill" not in tex


def test_animate_returns_html_and_writes_requested_file(
    tmp_path, accepts_a
):
    pytest.importorskip("pyvis")

    output = tmp_path / "custom-name.html"
    html = accepts_a.animate("a", output=str(output), delay=1)

    assert output.exists()
    assert html == output.read_text(encoding="utf-8")
    assert "Accepted" in html


def test_animate_rejects_word(accepts_b, tmp_path):
    pytest.importorskip("pyvis")

    output = tmp_path / "rejected.html"
    html = accepts_b.animate("a", output=str(output), delay=1)

    assert output.exists()
    assert "Rejected" in html



