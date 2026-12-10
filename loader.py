"""
loader.py
=========

The app in the paper is TABLE-BASED (Section 2.1 and Figure 3): the user
fills in a form with the states and a table of transitions. This file
offers the same two ways to define a machine:

    load_machine(path)        read the table from a JSON file
    enter_machine(kind)       type the table in the terminal, row by row

and diagram helpers:
    to_dot(machine)           GraphViz DOT text of the transition diagram
"""

import json

from machines import (FiniteAccepter, PushdownAccepter, TuringMachine,
                      MealyMachine, MooreMachine, EPSILON)

TYPES = ["finite", "pushdown", "turing", "mealy", "moore"]


# ---------------------------------------------------------------------------
# build a machine from a dictionary (shared by JSON and keyboard input)
# ---------------------------------------------------------------------------
def build_machine(data):
    kind = data["type"].lower()
    if kind == "finite":
        return FiniteAccepter(data["states"], data["alphabet"], data["transitions"],
                              data["start"], data["finals"])
    if kind == "pushdown":
        return PushdownAccepter(data["states"], data["alphabet"], data["stack_alphabet"],
                                data["transitions"], data["start"], data["start_stack"],
                                data.get("finals", []), data.get("accept_by", "final_state"))
    if kind == "turing":
        return TuringMachine(data["states"], data["alphabet"], data["tape_alphabet"],
                             data["transitions"], data["start"], data["finals"])
    if kind == "mealy":
        return MealyMachine(data["states"], data["alphabet"], data["output_alphabet"],
                            data["transitions"], data["start"])
    if kind == "moore":
        return MooreMachine(data["states"], data["alphabet"], data["output_alphabet"],
                            data["transitions"], data["start"], data["outputs"])
    raise ValueError(f"unknown machine type {data['type']!r} (use one of {TYPES})")


def check(data):
    """Basic checks so a typo in the table gives a clear message."""
    states = set(data["states"])
    if data["start"] not in states:
        raise ValueError(f"start state {data['start']!r} is not in the list of states")
    for q in data.get("finals", []):
        if q not in states:
            raise ValueError(f"final state {q!r} is not in the list of states")
    kind = data["type"].lower()
    for row in data["transitions"]:
        targets = [row[0], row[3]] if kind == "pushdown" else [row[0], row[2]]
        for q in targets:
            if q not in states:
                raise ValueError(f"transition {row} uses unknown state {q!r}")
        symbol = row[1]
        allowed = data["alphabet"] + [EPSILON]
        if kind == "turing":
            allowed = data["tape_alphabet"]
        if symbol not in allowed:
            raise ValueError(f"transition {row} uses symbol {symbol!r} that is not in the alphabet")


def load_machine(path):
    """Read a machine from a JSON file."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    check(data)
    return build_machine(data), data


# ---------------------------------------------------------------------------
# typing the table in the terminal (like the form in Figure 3)
# ---------------------------------------------------------------------------
ROW_HELP = {
    "finite": "current_state  symbol  new_state            (use ε for an ε-move)",
    "pushdown": "current_state  input  pop  new_state  push  (use ε for nothing)",
    "turing": "current_state  read  new_state  write  move   (move = L, R or S, blank = _)",
    "mealy": "current_state  symbol  new_state  output",
    "moore": "current_state  symbol  new_state",
}


def ask_list(prompt):
    return input(prompt).replace(",", " ").split()


def enter_machine(kind):
    """Ask the user for every part of the machine, then build it."""
    data = {"type": kind}
    data["states"] = ask_list("The states (e.g. q0 q1 q2): ")
    data["alphabet"] = ask_list("Input alphabet (e.g. a b c): ")
    if kind == "pushdown":
        data["stack_alphabet"] = ask_list("Stack alphabet (e.g. Z A): ")
        data["start_stack"] = input("Initial stack symbol (e.g. Z): ").strip()
    if kind == "turing":
        data["tape_alphabet"] = ask_list("Tape alphabet including _ (e.g. a b X _): ")
    if kind in ("mealy", "moore"):
        data["output_alphabet"] = ask_list("Output alphabet (e.g. 0 1): ")
    data["start"] = input("Initial state: ").strip()
    if kind in ("finite", "pushdown", "turing"):
        data["finals"] = ask_list("Final states: ")
    if kind == "moore":
        data["outputs"] = {q: input(f"Output of state {q}: ").strip() for q in data["states"]}

    n = int(input("Number of transitions: "))
    print("Enter each transition on one line:  " + ROW_HELP[kind])
    data["transitions"] = []
    for i in range(n):
        row = input(f"  transition {i + 1}: ").split()
        data["transitions"].append(row)
    check(data)
    return build_machine(data), data


# ---------------------------------------------------------------------------
# transition diagram (GraphViz DOT)
# ---------------------------------------------------------------------------
def to_dot(machine, data):
    """Return the transition diagram as GraphViz DOT text."""
    finals = set(data.get("finals", []))
    lines = ["digraph machine {", "  rankdir=LR;", "  __start [shape=point];"]
    for q in data["states"]:
        shape = "doublecircle" if q in finals else "circle"
        label = f"{q}/{data['outputs'][q]}" if data["type"] == "moore" else q
        lines.append(f'  "{q}" [shape={shape}, label="{label}"];')
    lines.append(f'  __start -> "{data["start"]}";')
    edges = {}
    for row in data["transitions"]:
        kind = data["type"]
        if kind == "pushdown":
            q, a, pop, r, push = row
            label = f"{a},{pop}/{push}"
        elif kind == "turing":
            q, read, r, write, move = row
            label = f"{read}/{write},{move}"
        elif kind == "mealy":
            q, a, r, out = row
            label = f"{a}/{out}"
        else:
            q, a, r = row[:3]
            label = a
        edges.setdefault((q, r), []).append(label)
    for (q, r), labels in edges.items():
        text = "; ".join(labels)
        lines.append(f'  "{q}" -> "{r}" [label="{text}"];')
    lines.append("}")
    return "\n".join(lines)
