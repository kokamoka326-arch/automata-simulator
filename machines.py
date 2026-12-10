"""
machines.py
===========

The machine types that the Automata Simulator app supports (Section 3.1 of
the paper): finite accepters, finite transducers, pushdown accepters and
Turing machines - in deterministic and nondeterministic form.

Every ACCEPTER class gives the simulator four things:
    initial_config(word)     the configuration before the first step
    next_configs(config)     all configurations reachable in ONE step
                             (one for deterministic, possibly many otherwise)
    is_accepting(config)     does this configuration accept the input?
    show(config)             text like "q0aabbcc" used in the step list

Transducers (Mealy and Moore machines) produce an output string instead of
accepting or rejecting, so they have their own run() function.
"""

EPSILON = "ε"
BLANK = "_"


def set_text(items):
    return "{" + ", ".join(str(i) for i in items) + "}"


# ---------------------------------------------------------------------------
# 1. Finite accepter (DFA or NFA)
# ---------------------------------------------------------------------------
class FiniteAccepter:
    """M = (Q, Σ, δ, q0, F)

    transitions: list of (state, symbol, next_state). The symbol "ε" means a
    move without reading input. If some (state, symbol) has more than one
    next state, or there are ε-moves, the accepter is nondeterministic.
    A configuration is (state, position_in_input).
    """

    kind = "Finite accepter"

    def __init__(self, states, alphabet, transitions, start, finals):
        self.states = list(states)
        self.alphabet = list(alphabet)
        self.start = start
        self.finals = set(finals)
        self.delta = {}
        for q, a, r in transitions:
            self.delta.setdefault((q, a), []).append(r)
        self.word = ""

    def is_deterministic(self):
        no_eps = all(a != EPSILON for (_, a) in self.delta)
        single = all(len(v) == 1 for v in self.delta.values())
        return no_eps and single

    def initial_config(self, word):
        self.word = word
        return (self.start, 0)

    def next_configs(self, config):
        state, pos = config
        result = []
        if pos < len(self.word):
            for r in self.delta.get((state, self.word[pos]), []):
                result.append((r, pos + 1))
        for r in self.delta.get((state, EPSILON), []):
            result.append((r, pos))
        return result

    def is_accepting(self, config):
        state, pos = config
        return pos == len(self.word) and state in self.finals

    def show(self, config):
        state, pos = config
        return f"{state}{self.word[pos:]}"          # e.g. q0aabbcc (Figure 6)

    def formal_definition(self):
        lines = [f"({set_text(self.states)}, {set_text(self.alphabet)}, δ, {self.start}, {set_text(sorted(self.finals))})"]
        for (q, a), targets in self.delta.items():
            lines.append(f"δ({q}, {a}) = {set_text(targets)}")
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# 2. Pushdown accepter (PDA, nondeterministic in general)
# ---------------------------------------------------------------------------
class PushdownAccepter:
    """M = (Q, Σ, Γ, δ, q0, z, F)

    transitions: list of (state, input_symbol, pop_symbol, next_state, push)
        input_symbol  a symbol, or "ε" to not read input
        pop_symbol    the symbol that must be on top of the stack (it is
                      removed), or "ε" to not look at the stack
        push          string pushed in its place; its FIRST character
                      becomes the new top. "ε" pushes nothing.
    accept_by: "final_state" (default) or "empty_stack".
    A configuration is (state, position_in_input, stack) where the stack is
    a string whose first character is the top.
    """

    kind = "Pushdown accepter"

    def __init__(self, states, alphabet, stack_alphabet, transitions, start,
                 start_stack, finals, accept_by="final_state"):
        self.states = list(states)
        self.alphabet = list(alphabet)
        self.stack_alphabet = list(stack_alphabet)
        self.transitions = [tuple(t) for t in transitions]
        self.start = start
        self.start_stack = start_stack
        self.finals = set(finals)
        self.accept_by = accept_by
        self.word = ""

    def initial_config(self, word):
        self.word = word
        return (self.start, 0, self.start_stack)

    def next_configs(self, config):
        state, pos, stack = config
        result = []
        for q, a, pop, r, push in self.transitions:
            if q != state:
                continue
            if a != EPSILON and (pos >= len(self.word) or self.word[pos] != a):
                continue
            if pop != EPSILON and (not stack or stack[0] != pop):
                continue
            new_pos = pos + (0 if a == EPSILON else 1)
            rest = stack if pop == EPSILON else stack[1:]
            new_stack = ("" if push == EPSILON else push) + rest
            result.append((r, new_pos, new_stack))
        return result

    def is_accepting(self, config):
        state, pos, stack = config
        if pos != len(self.word):
            return False
        if self.accept_by == "empty_stack":
            return stack == ""
        return state in self.finals

    def show(self, config):
        state, pos, stack = config
        rest = self.word[pos:] or EPSILON
        return f"({state}, {rest}, {stack or EPSILON})"

    def formal_definition(self):
        lines = [f"({set_text(self.states)}, {set_text(self.alphabet)}, {set_text(self.stack_alphabet)}, "
                 f"δ, {self.start}, {self.start_stack}, {set_text(sorted(self.finals))})"]
        for q, a, pop, r, push in self.transitions:
            lines.append(f"δ({q}, {a}, {pop}) ∋ ({r}, {push})")
        lines.append(f"Accepts by: {self.accept_by.replace('_', ' ')}")
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# 3. Turing machine (deterministic or nondeterministic)
# ---------------------------------------------------------------------------
class TuringMachine:
    """M = (Q, Σ, Γ, δ, q0, □, F)

    transitions: list of (state, read, next_state, write, move)
        move is "L" (left), "R" (right) or "S" (stay).
    The blank symbol is "_". The machine ACCEPTS when it enters a final
    state. It REJECTS when it stops in a non-final state (no move possible).
    A configuration is (state, head_position, tape) where tape is a tuple.
    """

    kind = "Turing machine"

    def __init__(self, states, alphabet, tape_alphabet, transitions, start, finals):
        self.states = list(states)
        self.alphabet = list(alphabet)
        self.tape_alphabet = list(tape_alphabet)
        self.delta = {}
        for q, read, r, write, move in transitions:
            if move not in ("L", "R", "S"):
                raise ValueError(f"move must be L, R or S, not {move!r}")
            self.delta.setdefault((q, read), []).append((r, write, move))
        self.start = start
        self.finals = set(finals)

    def initial_config(self, word):
        return (self.start, 0, tuple(word) if word else (BLANK,))

    def next_configs(self, config):
        state, head, tape = config
        if state in self.finals:
            return []                                 # the machine halts
        symbol = tape[head]
        result = []
        for r, write, move in self.delta.get((state, symbol), []):
            new_tape = list(tape)
            new_tape[head] = write
            new_head = head + {"L": -1, "R": 1, "S": 0}[move]
            if new_head < 0:                          # grow the tape on the left
                new_tape.insert(0, BLANK)
                new_head = 0
            if new_head >= len(new_tape):             # grow the tape on the right
                new_tape.append(BLANK)
            result.append((r, new_head, tuple(new_tape)))
        return result

    def is_accepting(self, config):
        return config[0] in self.finals

    def show(self, config):
        state, head, tape = config
        left = "".join(tape[:head]).lstrip(BLANK)
        right = "".join(tape[head:]).rstrip(BLANK) or BLANK
        return f"{left}{state}{right}"               # textbook notation: x q y

    def formal_definition(self):
        lines = [f"({set_text(self.states)}, {set_text(self.alphabet)}, {set_text(self.tape_alphabet)}, "
                 f"δ, {self.start}, {BLANK}, {set_text(sorted(self.finals))})"]
        for (q, read), moves in self.delta.items():
            for r, write, move in moves:
                lines.append(f"δ({q}, {read}) = ({r}, {write}, {move})")
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# 4. Finite transducers (Mealy and Moore machines)
# ---------------------------------------------------------------------------
class MealyMachine:
    """Output depends on the state AND the input symbol.
    transitions: list of (state, symbol, next_state, output)."""

    kind = "Mealy machine"

    def __init__(self, states, alphabet, output_alphabet, transitions, start):
        self.states = list(states)
        self.alphabet = list(alphabet)
        self.output_alphabet = list(output_alphabet)
        self.delta = {(q, a): (r, out) for q, a, r, out in transitions}
        self.start = start

    def run(self, word):
        """Return (output_string, steps). Stops if a transition is missing."""
        state, output = self.start, ""
        steps = [f"Start in {state}"]
        for i, a in enumerate(word):
            if (state, a) not in self.delta:
                steps.append(f"Step {i + 1}: no transition from {state} on '{a}' - machine stops")
                return output, steps
            nxt, out = self.delta[(state, a)]
            output += out
            steps.append(f"Step {i + 1}: {state} --{a}/{out}--> {nxt}    output so far: {output}")
            state = nxt
        steps.append(f"Final output: {output or EPSILON}")
        return output, steps

    def formal_definition(self):
        lines = [f"({set_text(self.states)}, {set_text(self.alphabet)}, {set_text(self.output_alphabet)}, δ, λ, {self.start})"]
        for (q, a), (r, out) in self.delta.items():
            lines.append(f"δ({q}, {a}) = {r},  λ({q}, {a}) = {out}")
        return "\n".join(lines)


class MooreMachine:
    """Output depends only on the state.
    transitions: list of (state, symbol, next_state); outputs: {state: output}.
    As usual for Moore machines, the output of the start state is printed first."""

    kind = "Moore machine"

    def __init__(self, states, alphabet, output_alphabet, transitions, start, outputs):
        self.states = list(states)
        self.alphabet = list(alphabet)
        self.output_alphabet = list(output_alphabet)
        self.delta = {(q, a): r for q, a, r in transitions}
        self.start = start
        self.outputs = dict(outputs)

    def run(self, word):
        state = self.start
        output = self.outputs[state]
        steps = [f"Start in {state}, output {self.outputs[state]}"]
        for i, a in enumerate(word):
            if (state, a) not in self.delta:
                steps.append(f"Step {i + 1}: no transition from {state} on '{a}' - machine stops")
                return output, steps
            state = self.delta[(state, a)]
            output += self.outputs[state]
            steps.append(f"Step {i + 1}: read '{a}' -> {state}, output {self.outputs[state]}    output so far: {output}")
        steps.append(f"Final output: {output}")
        return output, steps

    def formal_definition(self):
        lines = [f"({set_text(self.states)}, {set_text(self.alphabet)}, {set_text(self.output_alphabet)}, δ, λ, {self.start})"]
        for (q, a), r in self.delta.items():
            lines.append(f"δ({q}, {a}) = {r}")
        for q, out in self.outputs.items():
            lines.append(f"λ({q}) = {out}")
        return "\n".join(lines)
