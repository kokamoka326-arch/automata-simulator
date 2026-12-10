# Automata Simulator in Python

CS311 – Introduction to Theoretical Computer Science, individual project (Phase 2).
Student: **[Your Name]**

This project is a Python implementation of the method described in this paper:

> A. Singh, N. Afreen, P. Chakraborty, G. Raj, S. Yadav, D. Jain,
> **"Automata Simulator: A mobile app to teach theory of computation,"**
> *Computer Applications in Engineering Education*, vol. 27, no. 5, pp. 1064–1072, Wiley, 2019.
> DOI: [10.1002/cae.22135](https://doi.org/10.1002/cae.22135)

## What the paper does

The paper presents an Android app that helps students learn theory of computation.
The user picks a machine type, fills in a **table** of states and transitions, and types an
input string. The app simulates the machine and:

* if the string is **accepted**, it shows the steps that lead to acceptance;
* if it is **rejected**, it shows the steps of the **last path tested** before rejecting.

It supports finite accepters, finite transducers, pushdown accepters and Turing machines,
each in deterministic and nondeterministic form.

## What this program does

The same thing, from the command line:

| Machine type | File | Example included |
|---|---|---|
| Finite accepter (DFA / NFA, with ε-moves) | `machines.py` → `FiniteAccepter` | Figure 3 DFA from the paper, NFA "ends with ab", ε-NFA for a\*b\* |
| Pushdown accepter (deterministic / nondeterministic) | `machines.py` → `PushdownAccepter` | aⁿbⁿ, even-length palindromes |
| Turing machine | `machines.py` → `TuringMachine` | aⁿbⁿcⁿ |
| Finite transducers | `machines.py` → `MealyMachine`, `MooreMachine` | "ab" detector, parity of 1s |

### Files

| File | What it contains |
|---|---|
| `machines.py` | One class per machine type. Each one knows its start configuration, its possible next moves, when it accepts, and how to print a configuration. |
| `simulator.py` | One search engine for all accepters (depth-first search with backtracking). Returns ACCEPT with the accepting path, or REJECT with the last path tested. Has a step limit so a looping machine cannot hang the program. |
| `loader.py` | Reads a machine from a JSON table, lets the user type the table in the terminal, checks the table for mistakes, and exports a GraphViz DOT diagram. |
| `main.py` | The program: demo, interactive menu, and `run` command. |
| `examples/` | Machine tables in JSON. |
| `tests/test_simulator.py` | 12 automatic tests. |
| `samples/` | Saved outputs of the program and the tests. |

## How to run

Python 3.8 or newer. No external libraries are needed.

```bash
python main.py                                       # demo of every machine type
python main.py menu                                  # interactive menu (like Figure 1 of the paper)
python main.py run examples/dfa_figure3.json aabbcc aacc
python main.py run examples/pda_anbn.json aabb --dot # also print the diagram in DOT format
python -m unittest discover tests -v                 # run the tests
```

Type `ε` or `eps` for the empty string.

## Sample output (Figure 6 of the paper)

```
Input string: aabbcc
q0aabbcc ⊢ q0abbcc ⊢ q0bbcc ⊢ q1bcc ⊢ q1cc ⊢ q2c ⊢ q2  (ACCEPT)

Input string: aacc
q0aacc ⊢ q0acc ⊢ q0cc  (REJECT)
```

The output matches the figure in the paper exactly. More outputs are in `samples/`.

## Machine table format (JSON)

```json
{
  "type": "finite",
  "states": ["q0", "q1", "q2"],
  "alphabet": ["a", "b", "c"],
  "start": "q0",
  "finals": ["q2"],
  "transitions": [["q0", "a", "q0"], ["q0", "b", "q1"]]
}
```

Transition rows for each type:

| Type | Row |
|---|---|
| finite | `[state, symbol or ε, next_state]` |
| pushdown | `[state, input or ε, pop or ε, next_state, push or ε]` (first character of push = new top) |
| turing | `[state, read, next_state, write, L / R / S]` (blank = `_`) |
| mealy | `[state, symbol, next_state, output]` |
| moore | `[state, symbol, next_state]` plus `"outputs": {state: output}` |

## Testing

The tests run each accepter on **every** string over its alphabet up to length 7–8 and compare
the answer with a plain Python function (for example `w == "a"*n + "b"*n`). They also check the
exact Figure 6 output, the Mealy and Moore outputs, that a Turing machine that never halts is
stopped by the step limit, and that a wrong table gives a clear error.
Result: all 12 tests pass (`samples/09_test_results.txt`).

## Simplifications compared with the paper

* Command-line program instead of an Android app.
* Tables are entered in a JSON file or typed in the terminal, not in a graphical form.
* The transition diagram is exported as GraphViz DOT text instead of being drawn on screen.
* The PDA accepts by final state by default (accept by empty stack is also available).
* A step limit (10,000 configurations) is used, because a Turing machine or an ε-loop may never stop.
* Nondeterminism is handled by trying the paths one by one (depth-first search) and skipping
  configurations already seen.
* The classroom study and survey from the paper are not part of the program.

## Reference

Singh, A., Afreen, N., Chakraborty, P., Raj, G., Yadav, S., & Jain, D. (2019).
Automata Simulator: A mobile app to teach theory of computation.
*Computer Applications in Engineering Education, 27*(5), 1064–1072.
https://doi.org/10.1002/cae.22135
