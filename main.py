"""
main.py
=======

Command-line version of the Automata Simulator app (Singh et al., 2019).

    python main.py                         run the demo (every machine type)
    python main.py menu                    interactive menu, like Figure 1 of the paper
    python main.py run <file.json> <strings...> [--dot]
                                           simulate a saved machine on some strings

Use "ε" or "eps" to type the empty string.
"""

import os
import sys

from loader import load_machine, enter_machine, to_dot, TYPES
from simulator import simulate, format_result

HERE = os.path.dirname(os.path.abspath(__file__))
EXAMPLES = os.path.join(HERE, "examples")


def clean_word(w):
    """Turn 'ε' / 'eps' into the empty string."""
    return "" if w in ("ε", "eps", "epsilon") else w


def run_machine(machine, data, words, show_dot=False, show_header=True):
    """Print the formal definition, then the simulation of every word."""
    if show_header:
        print(f"Machine type: {machine.kind}")
        if hasattr(machine, "is_deterministic"):
            print("Deterministic" if machine.is_deterministic() else "Nondeterministic")
        print("Formal definition:")
        print(machine.formal_definition())
        print()
    for w in words:
        w = clean_word(w)
        if data["type"] in ("mealy", "moore"):
            output, steps = machine.run(w)
            print(f"Input string: {w or 'ε (empty string)'}")
            for s in steps:
                print("  " + s)
        else:
            print(format_result(machine, w, simulate(machine, w)))
        print()
    if show_dot:
        print("Transition diagram (GraphViz DOT):")
        print(to_dot(machine, data))


def demo():
    """Run every example file with a few accepted and rejected strings."""
    cases = [
        ("dfa_figure3.json", ["aabbcc", "aacc", "bc", "abcab"]),
        ("nfa_ends_with_ab.json", ["aab", "abba", "babab"]),
        ("nfa_epsilon_a_star_b_star.json", ["aabb", "ε", "aba"]),
        ("pda_anbn.json", ["aabb", "ε", "aab"]),
        ("npda_even_palindrome.json", ["abba", "abab"]),
        ("tm_anbncn.json", ["aabbcc", "aabbc"]),
        ("mealy_detect_ab.json", ["aabab"]),
        ("moore_parity.json", ["1101"]),
    ]
    for file_name, words in cases:
        path = os.path.join(EXAMPLES, file_name)
        print("=" * 70)
        print("Example:", os.path.relpath(path, HERE))
        print("=" * 70)
        machine, data = load_machine(path)
        run_machine(machine, data, words)


def menu():
    """Interactive menu: choose the machine type, enter the table, test strings."""
    print("Automata Simulator - choose the type of machine:")
    for i, t in enumerate(TYPES, 1):
        print(f"  {i}. {t}")
    print("  6. load a machine from a JSON file")
    choice = input("Your choice: ").strip()
    if choice == "6":
        machine, data = load_machine(input("Path of the JSON file: ").strip())
    else:
        machine, data = enter_machine(TYPES[int(choice) - 1])
    print()
    print(f"Machine type: {machine.kind}")
    print(machine.formal_definition())
    while True:
        w = input("\nInput string (empty line to quit, ε for the empty string): ").strip()
        if not w:
            break
        run_machine(machine, data, [w], show_header=False)


def main(argv):
    if not argv:
        demo()
    elif argv[0] == "menu":
        menu()
    elif argv[0] == "run" and len(argv) >= 3:
        show_dot = "--dot" in argv
        args = [a for a in argv[1:] if a != "--dot"]
        machine, data = load_machine(args[0])
        run_machine(machine, data, args[1:], show_dot)
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
