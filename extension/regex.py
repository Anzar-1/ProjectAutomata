from automata.fa.dfa import DFA
from automata.fa.nfa import NFA
from automata.fa.gnfa import GNFA
from language import Language
from dataclasses import dataclass

class Regex():

    REGEX_OPERATORS = {"|", "*", "(", ")", "ε", "∅", "?"}

    #-------------------------------------------
    #Constructeur
    #-------------------------------------------

    def __init__(self, alphabet, regex):
        self.regex =  regex
        self.alphabet = alphabet
        self._validate_regex()

    def _validate_regex(self):
            for char in self.regex:
                if char not in self.alphabet and char not in self.REGEX_OPERATORS:
                    raise ValueError(
                        f"Symbol '{char}' is not in the alphabet"
                    )

    @classmethod
    def from_dfa(cls, alphabet: set, automate: DFA):
        regex = GNFA.from_dfa(automate).to_regex()
        return cls(alphabet, regex)

    @classmethod
    def from_set(cls, alphabet: set, language_set: set):
        regex = "|".join(
            word if word else "ε"
            for word in language_set
        )
        return cls(alphabet, regex)

    @classmethod
    def from_regex(cls, alphabet: set, regex):
        return cls(alphabet, regex)

    @classmethod
    def from_language(cls, language: Language):
         regex = language.regex
         alphabet = language.alphabet
         return cls(alphabet, regex)

    #-------------------------------------------
    #Autre fonctions
    #-------------------------------------------

    def simplify(self) -> None:
        nfa = NFA().from_regex(self.regex, input_symbols= self.alphabet)
        dfa = DFA().from_nfa(nfa).minify()
        self.regex = GNFA.from_dfa(dfa).to_regex()

    def to_dfa(self) -> DFA:
        nfa = NFA().from_regex(self.regex, input_symbols= self.alphabet)
        return DFA().from_nfa(nfa)

    def nullable(self) ->bool:
        nfa = NFA().from_regex(self.regex, input_symbols= self.alphabet)
        return nfa.initial_state in nfa.final_states  #! je pense hein


    #L'ia me l'a pondu

    def derivative(self, symbol):
        tree = self.AST()

        def nullable(node):
            if isinstance(node, (Epsilon, Star)):
                return True
            if isinstance(node, (Symbol, EmptySet)):
                return False
            if isinstance(node, Union):
                return nullable(node.left) or nullable(node.right)
            if isinstance(node, Concat):
                return nullable(node.left) and nullable(node.right)
            raise TypeError(f"Unknown AST node: {node!r}")

        def make_union(left, right):
            # ∅ | r = r
            if isinstance(left, EmptySet):
                return right
            if isinstance(right, EmptySet):
                return left
            return Union(left, right)

        def make_concat(left, right):
            # ∅r = r∅ = ∅
            if isinstance(left, EmptySet) or isinstance(right, EmptySet):
                return EmptySet()
            # εr = r and rε = r
            if isinstance(left, Epsilon):
                return right
            if isinstance(right, Epsilon):
                return left
            return Concat(left, right)

        def derive(node, char):
            if isinstance(node, (Epsilon, EmptySet)):
                return EmptySet()

            if isinstance(node, Symbol):
                return Epsilon() if node.value == char else EmptySet()

            if isinstance(node, Union):
                return make_union(
                    derive(node.left, char),
                    derive(node.right, char),
                )

            if isinstance(node, Concat):
                first = make_concat(derive(node.left, char), node.right)

                if nullable(node.left):
                    return make_union(first, derive(node.right, char))

                return first

            if isinstance(node, Star):
                return make_concat(derive(node.child, char), node)

            raise TypeError(f"Unknown AST node: {node!r}")

        result = tree

        for char in symbol:
            result = derive(result, char)

        return self._ast_to_regex(result)



    def _ast_to_regex(self, node):
        if isinstance(node, Symbol):
            return node.value
        if isinstance(node, Epsilon):
            return "()"
        if isinstance(node, EmptySet):
            return "∅"
        if isinstance(node, Star):
            child = self._ast_to_regex(node.child)
            if isinstance(node.child, (Union, Concat)):
                child = f"({child})"
            return child + "*"
        if isinstance(node, Concat):
            return (
                self._ast_to_regex(node.left)
                + self._ast_to_regex(node.right)
            )
        if isinstance(node, Union):
            return (
                f"({self._ast_to_regex(node.left)}"
                f"|{self._ast_to_regex(node.right)})"
            )

        raise TypeError(f"Unknown AST node: {node!r}")


    #L'ai me l'a pondu
    def firstpos(self, symbol):
            tree = self.AST()
    
            def nullable(node):
                if isinstance(node, (Epsilon, Star)):
                    return True
    
                if isinstance(node, (Symbol, EmptySet)):
                    return False
    
                if isinstance(node, Union):
                    return nullable(node.left) or nullable(node.right)
    
                if isinstance(node, Concat):
                    return nullable(node.left) and nullable(node.right)
        
                raise TypeError(f"Unknown AST node: {node!r}")
    
            def find_firstpos(node):
                if isinstance(node, (Epsilon, EmptySet)):
                    return set()
    
                if isinstance(node, Symbol):
                    return {node.position} if node.value == symbol else set()
    
                if isinstance(node, Union):
                    return find_firstpos(node.left) | find_firstpos(node.right)
    
                if isinstance(node, Concat):
                    result = find_firstpos(node.left)
                    if nullable(node.left):
                        result |= find_firstpos(node.right)
                    return result
    
                if isinstance(node, Star):
                    return find_firstpos(node.child)
    
            return find_firstpos(tree)

    #L'ai me l'a aussi pondu

    def followpos(self, symbol): 

        follow = {}
        tree = self.AST()

        def initialize(node):
            if isinstance(node, Symbol):
                follow[node.position] = set()
            elif isinstance(node, Union):
                initialize(node.left)
                initialize(node.right)
            elif isinstance(node, Concat):
                initialize(node.left)
                initialize(node.right)
            elif isinstance(node, Star):
                initialize(node.child)
            elif isinstance(node, (Epsilon, EmptySet)):
                pass
            else:
                raise TypeError(f"Unknown AST node: {node!r}")

        def firstpos(node):
            if isinstance(node, Symbol):
                return {node.position}
            if isinstance(node, (Epsilon, EmptySet)):
                return set()
            if isinstance(node, Union):
                return firstpos(node.left) | firstpos(node.right)
            if isinstance(node, Concat):
                result = firstpos(node.left)
                if nullable(node.left):
                    result |= firstpos(node.right)
                return result
            if isinstance(node, Star):
                return firstpos(node.child)
            raise TypeError(f"Unknown AST node: {node!r}")

        def lastpos(node):
            if isinstance(node, Symbol):
                return {node.position}
            if isinstance(node, (Epsilon, EmptySet)):
                return set()
            if isinstance(node, Union):
                return lastpos(node.left) | lastpos(node.right)
            if isinstance(node, Concat):
                result = lastpos(node.right)
                if nullable(node.right):
                    result |= lastpos(node.left)
                return result
            if isinstance(node, Star):
                return lastpos(node.child)
            raise TypeError(f"Unknown AST node: {node!r}")

        def nullable(node):
            if isinstance(node, (Epsilon, Star)):
                return True
            if isinstance(node, (Symbol, EmptySet)):
                return False
            if isinstance(node, Union):
                return nullable(node.left) or nullable(node.right)
            if isinstance(node, Concat):
                return nullable(node.left) and nullable(node.right)
            raise TypeError(f"Unknown AST node: {node!r}")

        def visit(node):
            if isinstance(node, Union):
                visit(node.left)
                visit(node.right)

            elif isinstance(node, Concat):
                # For every position in the left part, add the right
                # part's first positions to its follow set.
                for position in lastpos(node.left):
                    follow[position] |= firstpos(node.right)

                visit(node.left)
                visit(node.right)

            elif isinstance(node, Star):
                # A repetition can loop from the child's last positions
                # back to its first positions.
                child_first = firstpos(node.child)
                for position in lastpos(node.child):
                    follow[position] |= child_first

                visit(node.child)

            elif isinstance(node, (Symbol, Epsilon, EmptySet)):
                pass

            else:
                raise TypeError(f"Unknown AST node: {node!r}")

        initialize(tree)
        visit(tree)
        return set( position
                    for position in follow
                    if self._symbol_at_position(tree, position) == symbol)

    def _symbol_at_position(self, node, position):
        if isinstance(node, Symbol):
            return node.value if node.position == position else None

        if isinstance(node, (Union, Concat)):
            return (
                self._symbol_at_position(node.left, position)
                or self._symbol_at_position(node.right, position)
            )

        if isinstance(node, Star):
            return self._symbol_at_position(node.child, position)

        return None

    #là c'est AST, l'ia me l'a pondu

    def AST(self):
        self.pos = 0
        self.position = 0

        tree = self._parse_union()

        if self.pos != len(self.regex):
            raise ValueError(
                f"Unexpected character: {self.regex[self.pos]}"
            )

        return tree


    #là c'est les truc pour l'ast
    def _parse_union(self):
        """Parse alternations: a|b"""
        left = self._parse_concat()

        while self._peek() == '|':
            self.pos += 1
            right = self._parse_concat()
            left = Union(left, right)

        return left

    def _parse_concat(self):
        """Parse concatenations: ab"""
        left = self._parse_repeat()

        while self._peek() is not None and self._peek() not in '|)':
            right = self._parse_repeat()
            left = Concat(left, right)

        return left

    def _parse_repeat(self):
        """Parse Kleene stars: a*"""
        node = self._parse_atom()

        while self._peek() == '*' or self._peek() == '?':
            self.pos += 1
            node = Star(node)

        return node

    def _parse_atom(self):
        """Parse symbols and parenthesized expressions."""
        char = self._peek()

        if char is None:
            raise ValueError("Unexpected end of expression")

        if char == '(':
            self.pos += 1

            # Empty parentheses represent epsilon
            if self._peek() == ')':
                self.pos += 1
                return Epsilon()

            node = self._parse_union()

            if self._peek() != ')':
                raise ValueError("Missing closing parenthesis")

            self.pos += 1
            return node

        if char in '|)*':
            raise ValueError(f"Unexpected character: {char}")

        self.pos += 1
        self.position += 1

        return Symbol(char, self.position)

    def _peek(self):
        if self.pos >= len(self.regex):
            return None

        return self.regex[self.pos]




#C'est pour l'AST

@dataclass(frozen=True)
class Symbol:
    value: str
    position: int


@dataclass(frozen=True)
class Epsilon:
    pass


@dataclass(frozen=True)
class EmptySet:
    pass


@dataclass(frozen=True)
class Union:
    left: object
    right: object


@dataclass(frozen=True)
class Concat:
    left: object
    right: object


@dataclass(frozen=True)
class Star:
    child: object

        
    