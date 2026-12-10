"""
simulator.py
============

One simulation engine for every accepter (finite, pushdown, Turing).

It follows the flowchart in Figure 2 of the paper:
    * simulate the machine on the input string
    * if it ACCEPTS  -> display the steps leading to acceptance
    * if it REJECTS  -> display the steps in the last path that was tested
                        before declaring rejection

A deterministic machine has only one path, so the search just follows it.
A nondeterministic machine may have several possible moves; the engine then
tries the paths one by one (depth-first search with backtracking) until one
of them accepts or all of them fail.

To avoid running forever (for example a Turing machine that never halts, or
an ε-loop that keeps pushing on a stack) there is a limit on the number of
configurations explored.
"""

DEFAULT_LIMIT = 10_000


class Result:
    """What a simulation returns."""

    def __init__(self, accepted, path, explored, stopped_by_limit=False):
        self.accepted = accepted          # True / False
        self.path = path                  # list of configurations
        self.explored = explored          # how many configurations were looked at
        self.stopped_by_limit = stopped_by_limit


def simulate(machine, word, limit=DEFAULT_LIMIT):
    """Run `machine` on `word` and return a Result."""
    start = machine.initial_config(word)
    stack = [[start]]               # every item is a whole path: [c0, c1, ..., ck]
    seen = set()                    # configurations already explored
    last_path = [start]
    explored = 0

    while stack:
        path = stack.pop()
        config = path[-1]
        last_path = path

        if machine.is_accepting(config):
            return Result(True, path, explored)

        if config in seen:           # same configuration reached before: skip it
            continue
        seen.add(config)

        explored += 1
        if explored > limit:
            return Result(False, last_path, explored, stopped_by_limit=True)

        # push the possible next moves; reversed() makes the FIRST transition
        # in the table the first one to be tried
        for nxt in reversed(machine.next_configs(config)):
            stack.append(path + [nxt])

    return Result(False, last_path, explored)


def format_result(machine, word, result):
    """Text output in the style of Figure 6:  q0aabbcc ⊢ q0abbcc ⊢ ... (ACCEPT)"""
    lines = [f"Input string: {word or 'ε (empty string)'}"]
    configs = [machine.show(c) for c in result.path]
    if result.accepted:
        lines.append(" ⊢ ".join(configs) + "  (ACCEPT)")
        lines.append(f"Steps leading to acceptance: {len(configs) - 1}")
    else:
        lines.append(" ⊢ ".join(configs) + "  (REJECT)")
        if result.stopped_by_limit:
            lines.append(f"Stopped after exploring {result.explored} configurations "
                         f"(the machine may run forever on this input).")
        else:
            lines.append("These are the steps of the last path tested before declaring rejection.")
    return "\n".join(lines)
