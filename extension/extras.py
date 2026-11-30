from collections import defaultdict, deque
from automate import AutomataExtended
from automata.fa.nfa import NFA
from formal_language_tool import RegexSolver


class Extras():
    # Keep your existing __init__ and other methods.

    @staticmethod
    def _targets(value):
        """Normalize one transition value to a tuple of target states."""
        if value is None:
            return ()
        if isinstance(value, (set, frozenset, list, tuple)):
            return tuple(value)
        return (value,)

    def epsilon_closure(self, states, epsilon_symbols=("ε", "epsilon", "eps", "")):
        """Return the ε-closure of a state or collection of states."""
        if states in self.states:
            pending = [states]
        else:
            pending = list(states)

        closure = set(pending)

        while pending:
            state = pending.pop()
            for symbol, value in self.transitions.get(state, {}).items():
                if symbol in epsilon_symbols:
                    for target in self._targets(value):
                        if target not in closure:
                            closure.add(target)
                            pending.append(target)

        return closure

    def accessible_states(self, initial_state=None):
        """Return states reachable from the initial state."""
        start = self.initial_state if initial_state is None else initial_state
        reached = {start}
        pending = [start]

        while pending:
            state = pending.pop()
            for value in self.transitions.get(state, {}).values():
                for target in self._targets(value):
                    if target not in reached:
                        reached.add(target)
                        pending.append(target)

        return reached

    def coaccessible_states(self):
        """Return states that can reach at least one final state."""
        reverse_edges = defaultdict(set)

        for state, outgoing in self.transitions.items():
            for value in outgoing.values():
                for target in self._targets(value):
                    reverse_edges[target].add(state)

        reached = set(self.final_states)
        pending = list(reached)

        while pending:
            state = pending.pop()
            for previous in reverse_edges[state]:
                if previous not in reached:
                    reached.add(previous)
                    pending.append(previous)

        return reached

    def strongly_connected_components(self):
        """Return the strongly connected components as frozensets."""
        graph = {
            state: {
                target
                for value in self.transitions.get(state, {}).values()
                for target in self._targets(value)
                if target in self.states
            }
            for state in self.states
        }

        index = 0
        indices = {}
        lowlinks = {}
        stack = []
        on_stack = set()
        components = []

        def visit(state):
            nonlocal index
            indices[state] = lowlinks[state] = index
            index += 1
            stack.append(state)
            on_stack.add(state)

            for target in graph[state]:
                if target not in indices:
                    visit(target)
                    lowlinks[state] = min(lowlinks[state], lowlinks[target])
                elif target in on_stack:
                    lowlinks[state] = min(lowlinks[state], indices[target])

            if lowlinks[state] == indices[state]:
                component = set()
                while True:
                    member = stack.pop()
                    on_stack.remove(member)
                    component.add(member)
                    if member == state:
                        break
                components.append(frozenset(component))

        for state in self.states:
            if state not in indices:
                visit(state)

        return components

    def determinize(self, epsilon_symbols=("ε", "epsilon", "eps", "")):
        """Return an equivalent DFA using subset construction."""
        alphabet = set(self.input_symbols) - set(epsilon_symbols)
        start = frozenset(self.epsilon_closure(
            {self.initial_state}, epsilon_symbols
        ))

        states = {start}
        transitions = {}
        final_states = set()
        pending = deque([start])

        while pending:
            subset = pending.popleft()
            transitions[subset] = {}

            if subset & set(self.final_states):
                final_states.add(subset)

            for symbol in alphabet:
                targets = set()
                for state in subset:
                    targets.update(self._targets(
                        self.transitions.get(state, {}).get(symbol)
                    ))

                target_subset = frozenset(
                    self.epsilon_closure(targets, epsilon_symbols)
                )
                if not target_subset:
                    continue

                transitions[subset][symbol] = target_subset
                if target_subset not in states:
                    states.add(target_subset)
                    pending.append(target_subset)

        return AutomataExtended(
            states=states,
            input_symbols=alphabet,
            transitions=transitions,
            initial_state=start,
            final_states=final_states,
            allow_partial=True,
        )

    def minimization_partition(self):
        """Return the Myhill–Nerode partition of accessible states.

        Missing transitions are treated as transitions to an implicit
        non-final sink state during refinement.
        """
        reachable = self.accessible_states()
        alphabet = set(self.input_symbols)
        sink = object()

        has_missing = any(
            symbol not in self.transitions.get(state, {})
            for state in reachable
            for symbol in alphabet
        )

        states = set(reachable)
        if has_missing:
            states.add(sink)

        def step(state, symbol):
            if state is sink:
                return sink
            return self.transitions.get(state, {}).get(symbol, sink)

        final = set(self.final_states) & reachable
        blocks = [block for block in (final, states - final) if block]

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
                groups = defaultdict(set)
                for state in block:
                    signature = tuple(
                        block_of[step(state, symbol)]
                        for symbol in sorted(alphabet, key=str)
                    )
                    groups[signature].add(state)

                refined.extend(groups.values())
                if len(groups) > 1:
                    changed = True

            blocks = refined

        return {
            frozenset(state for state in block if state is not sink)
            for block in blocks
            if any(state is not sink for state in block)
        }

    def minimize(self):
        """Return a DFA whose states are the minimization classes."""
        partition = self.minimization_partition()
        class_of = {
            state: block
            for block in partition
            for state in block
        }

        initial_class = class_of.get(self.initial_state)
        transitions = {}

        for block in partition:
            representative = next(iter(block))
            transitions[block] = {}

            for symbol in self.input_symbols:
                target = self.transitions.get(representative, {}).get(symbol)
                if target in class_of:
                    transitions[block][symbol] = class_of[target]

        final_states = {
            block for block in partition
            if block & set(self.final_states)
        }

        return AutomataExtended(
            states=partition,
            input_symbols=set(self.input_symbols),
            transitions=transitions,
            initial_state=initial_class,
            final_states=final_states,
            allow_partial=True,
        )

    def distinguishing_word(self, other):
        """Return a shortest word accepted by exactly one automaton, or None."""
        from collections import deque
    
        dead = object()
        alphabet = sorted(set(self.input_symbols) | set(other.input_symbols), key=str)
    
        def step(automaton, state, symbol):
            if state is dead or symbol not in automaton.input_symbols:
                return dead
            return automaton.transitions.get(state, {}).get(symbol, dead)
    
        def is_final(automaton, state):
            return state is not dead and state in automaton.final_states
    
        start = (self.initial_state, other.initial_state)
        pending = deque([start])
        previous = {start: None}
    
        while pending:
            pair = pending.popleft()
            left_state, right_state = pair
    
            if is_final(self, left_state) != is_final(other, right_state):
                word = []
                while previous[pair] is not None:
                    parent, symbol = previous[pair]
                    word.append(str(symbol))
                    pair = parent
                return "".join(reversed(word))
    
            for symbol in alphabet:
                next_pair = (
                    step(self, left_state, symbol),
                    step(other, right_state, symbol),
                )
                if next_pair not in previous:
                    previous[next_pair] = (pair, symbol)
                    pending.append(next_pair)
    
        return None
    
    def to_regex(self):
        """Convert this DFA to a regex using RegexSolver."""
        return RegexSolver.from_dfa(self).solve()

    @classmethod
    def regex_to_automaton(cls, regex, input_symbols):
        """Convert a regex to an automata-lib NFA."""
        return NFA.from_regex(regex, input_symbols=set(input_symbols))

    def generate_exercises(self, regexes=(), count=10, seed=None):
        """Generate exercises based on this automaton and supplied regexes."""
        import random

        rng = random.Random(seed)
        exercises = [
            {
                "kind": "automaton_to_regex",
                "prompt": "Convert this automaton to a regular expression.",
                "answer": self.to_regex(),
            },
            {
                "kind": "minimization",
                "prompt": "Find the minimization partition of this automaton.",
                "answer": self.minimization_partition(),
            },
            {
                "kind": "determinization",
                "prompt": "Apply subset construction to this automaton.",
                "answer": self.determinize(),
            },
        ]

        for regex, alphabet in regexes:
            exercises.append({
                "kind": "regex_to_automaton",
                "prompt": f"Convert the regular expression {regex!r} to an automaton.",
                "answer": self.regex_to_automaton(regex, alphabet),
            })

        rng.shuffle(exercises)
        return exercises[:max(0, count)]
