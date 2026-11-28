"""Utilities for regular languages, automata, and syntactic monoids.

RegexSolver:
    RegexSolver.from_dfa(dfa).solve() -> regex string

SystemOfEquations:
    Equations use X = (aY | bZ | ...) | constant.
    Pass {X: ({Y: "a", Z: "b"}, "c")} for that equation.

TransitionMonoid:
    TransitionMonoid(dfa).elements -> set of state transformations

SyntacticMonoid:
    SyntacticMonoid(dfa).elements -> set of transformations of a minimized DFA

MyhillNerodePartition:
    MyhillNerodePartition(dfa).classes -> set of frozensets of equivalent states
"""

from collections import deque
from automata.fa.gnfa import GNFA


_EMPTY = "∅"
_EPSILON = "ε"


def _union(left, right):
    """Return a regex string denoting the union of two regex strings."""
    if left == _EMPTY:
        return right
    if right == _EMPTY or left == right:
        return left
    return f"({left}|{right})"


def _concat(left, right):
    """Return a regex string denoting concatenation."""
    if left == _EMPTY or right == _EMPTY:
        return _EMPTY
    if left == _EPSILON:
        return right
    if right == _EPSILON:
        return left
    return f"({left})({right})"


def _star(regex):
    """Return a regex string denoting Kleene star."""
    if regex in (_EMPTY, _EPSILON):
        return _EPSILON
    return f"({regex})*"


class SystemOfEquations:
    """Solve a finite system of linear regular-language equations by Arden's lemma.

    Each equation is represented as:

        variable = (coefficient_1 variable_1 | ...) | constant

    Example:
        equations = {
            "X": ({"X": "a", "Y": "b"}, "ε"),
            "Y": ({"X": "c"}, "∅"),
        }

    Here, the first equation means X = aX | bY | ε.

    The solver eliminates variables using Arden's lemma. It returns a
    dictionary mapping each variable to its resulting regex string.
    """

    def __init__(self, equations):
        self.equations = {
            variable: (dict(coefficients), constant)
            for variable, (coefficients, constant) in equations.items()
        }

        variables = set(self.equations)
        for coefficients, _ in self.equations.values():
            unknown = set(coefficients) - variables
            if unknown:
                raise ValueError(f"Unknown equation variables: {unknown}")

    def solve(self):
        variables = list(self.equations)
        solutions = {}
    
        for target in variables:
            # Work on a fresh copy for each target variable.
            coeff = {
                variable: dict(self.equations[variable][0])
                for variable in variables
            }
            const = {
                variable: self.equations[variable][1]
                for variable in variables
            }
    
            # Eliminate every variable except the one being solved for.
            for pivot in variables:
                if pivot == target:
                    continue
                
                # Normalize the pivot equation using Arden's lemma:
                # P = A P | R  =>  P = A* R
                loop = _star(coeff[pivot].get(pivot, _EMPTY))
                pivot_const = _concat(loop, const[pivot])
                pivot_coeff = {
                    variable: _concat(loop, expression)
                    for variable, expression in coeff[pivot].items()
                    if variable != pivot and expression != _EMPTY
                }
    
                # Substitute the normalized pivot equation into every
                # other equation that refers to the pivot.
                for row in variables:
                    if row == pivot:
                        continue
                    
                    prefix = coeff[row].pop(pivot, _EMPTY)
                    if prefix == _EMPTY:
                        continue
                    
                    const[row] = _union(
                        const[row],
                        _concat(prefix, pivot_const),
                    )
    
                    for variable, expression in pivot_coeff.items():
                        coeff[row][variable] = _union(
                            coeff[row].get(variable, _EMPTY),
                            _concat(prefix, expression),
                        )
    
                # The pivot has been substituted into the remaining equations.
                coeff.pop(pivot)
                const.pop(pivot)
    
            # The remaining target equation has the form:
            # target = A target | B  =>  target = A* B
            loop = _star(coeff[target].get(target, _EMPTY))
            solutions[target] = _concat(loop, const[target])
    
        return solutions
    


class RegexSolver:
    """Convert a DFA to a regular expression using automata-lib's GNFA."""

    def __init__(self, dfa):
        self.dfa = dfa

    @classmethod
    def from_dfa(cls, dfa):
        return cls(dfa)

    def solve(self):

        return GNFA.from_dfa(self.dfa).to_regex()


def _reachable_states(dfa):
    """Return states reachable from the DFA's initial state."""
    reached = {dfa.initial_state}
    pending = [dfa.initial_state]

    while pending:
        state = pending.pop()
        for target in dfa.transitions.get(state, {}).values():
            if target not in reached:
                reached.add(target)
                pending.append(target)

    return reached


def _transition_function(dfa, states):
    """Build a total transition function, using None for missing transitions."""
    states = tuple(states)
    index = {state: i for i, state in enumerate(states)}
    symbols = tuple(sorted(dfa.input_symbols, key=str))

    def image(state, symbol):
        target = dfa.transitions.get(state, {}).get(symbol)
        return index[target] if target in index else -1

    return states, symbols, index, image


class TransitionMonoid:
    """The finite monoid of state transformations induced by DFA words.

    A transformation is stored as a tuple: its i-th entry is the index of
    the state reached from state i. A missing transition is represented by -1.
    """

    def __init__(self, dfa):
        self.dfa = dfa
        self.states, self.symbols, self.state_index, image = (
            _transition_function(dfa, _reachable_states(dfa))
        )
        self.identity = tuple(range(len(self.states)))
        self.generators = {
            symbol: tuple(image(state, symbol) for state in self.states)
            for symbol in self.symbols
        }
        self.elements = self._close()

    def compose(self, first, second):
        """Return the transformation that applies first, then second."""
        return tuple(
            -1 if state_index < 0 else second[state_index]
            for state_index in first
        )

    def _close(self):
        found = {self.identity}
        pending = deque([self.identity])

        while pending:
            current = pending.popleft()
            for generator in self.generators.values():
                product = self.compose(current, generator)
                if product not in found:
                    found.add(product)
                    pending.append(product)

        return found

    def word_transformation(self, word):
        result = self.identity
        for symbol in word:
            if symbol not in self.generators:
                raise ValueError(f"Symbol {symbol!r} is not in the DFA alphabet.")
            result = self.compose(result, self.generators[symbol])
        return result


class SyntacticMonoid(TransitionMonoid):
    """Syntactic monoid of the language recognized by a DFA.

    The DFA is minimized first. For a minimal DFA, distinct induced state
    transformations correspond to distinct syntactic classes.
    """

    def __init__(self, dfa):
        self.dfa = dfa.minify()
        super().__init__(self.dfa)


class MyhillNerodePartition:
    """Compute the equivalence classes of DFA states by language accepted."""

    def __init__(self, dfa):
        self.dfa = dfa
        self.classes = self._refine()

    def _refine(self):
        states = _reachable_states(self.dfa)
        final = frozenset(states & set(self.dfa.final_states))
        nonfinal = frozenset(states - set(self.dfa.final_states))

        blocks = [block for block in (final, nonfinal) if block]

        changed = True
        while changed:
            changed = False
            block_of = {
                state: i
                for i, block in enumerate(blocks)
                for state in block
            }
            refined = []

            for block in blocks:
                groups = {}
                for state in block:
                    signature = tuple(
                        block_of.get(
                            self.dfa.transitions.get(state, {}).get(symbol),
                            -1,
                        )
                        for symbol in sorted(self.dfa.input_symbols, key=str)
                    )
                    groups.setdefault(signature, set()).add(state)

                refined.extend(frozenset(group) for group in groups.values())
                if len(groups) > 1:
                    changed = True

            blocks = refined

        return set(blocks)

    def equivalent(self, state_a, state_b):
        """Return whether two states belong to the same partition class."""
        return any(state_a in block and state_b in block for block in self.classes)

