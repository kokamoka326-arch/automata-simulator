"""
Tests for the Automata Simulator.

Each example machine is run on EVERY string over its alphabet up to a
certain length, and the answer is compared with a simple Python function
that says what the correct answer should be.

Run with:   python -m unittest discover tests      (or: python tests/test_simulator.py)
"""

import os
import sys
import unittest
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from loader import load_machine, build_machine          # noqa: E402
from simulator import simulate, format_result           # noqa: E402


def example(name):
    return load_machine(os.path.join(ROOT, "examples", name))[0]


def all_strings(alphabet, max_len):
    for n in range(max_len + 1):
        for t in product(alphabet, repeat=n):
            yield "".join(t)


# ---- the "correct answers" written directly in Python --------------------
def is_a_b_c(w):            # a* b+ c+  (Figure 3 DFA)
    i = 0
    while i < len(w) and w[i] == "a":
        i += 1
    j = i
    while j < len(w) and w[j] == "b":
        j += 1
    k = j
    while k < len(w) and w[k] == "c":
        k += 1
    return k == len(w) and j > i and k > j


def is_anbn(w):
    n = len(w) // 2
    return w == "a" * n + "b" * n


def is_anbncn(w):
    n = len(w) // 3
    return w == "a" * n + "b" * n + "c" * n


def is_even_palindrome(w):
    return len(w) % 2 == 0 and w == w[::-1]


def is_a_star_b_star(w):
    return w == "a" * w.count("a") + "b" * w.count("b") and "ba" not in w


class TestAccepters(unittest.TestCase):

    def check(self, file_name, alphabet, max_len, expected):
        machine = example(file_name)
        for w in all_strings(alphabet, max_len):
            with self.subTest(word=w):
                self.assertEqual(simulate(machine, w).accepted, expected(w))

    def test_dfa_figure3(self):
        self.check("dfa_figure3.json", "abc", 7, is_a_b_c)

    def test_nfa_ends_with_ab(self):
        self.check("nfa_ends_with_ab.json", "ab", 8, lambda w: w.endswith("ab"))

    def test_nfa_with_epsilon(self):
        self.check("nfa_epsilon_a_star_b_star.json", "ab", 8, is_a_star_b_star)

    def test_pda_anbn(self):
        self.check("pda_anbn.json", "ab", 8, is_anbn)

    def test_npda_even_palindrome(self):
        self.check("npda_even_palindrome.json", "ab", 8, is_even_palindrome)

    def test_tm_anbncn(self):
        self.check("tm_anbncn.json", "abc", 7, is_anbncn)


class TestPaperExample(unittest.TestCase):
    """The exact output shown in Figure 6 of the paper."""

    def test_accept_trace(self):
        m = example("dfa_figure3.json")
        text = format_result(m, "aabbcc", simulate(m, "aabbcc"))
        self.assertIn("q0aabbcc ⊢ q0abbcc ⊢ q0bbcc ⊢ q1bcc ⊢ q1cc ⊢ q2c ⊢ q2  (ACCEPT)", text)

    def test_reject_trace(self):
        m = example("dfa_figure3.json")
        text = format_result(m, "aacc", simulate(m, "aacc"))
        self.assertIn("q0aacc ⊢ q0acc ⊢ q0cc  (REJECT)", text)


class TestTransducers(unittest.TestCase):

    def test_mealy_detect_ab(self):
        m = example("mealy_detect_ab.json")
        for w in all_strings("ab", 8):
            expected = "".join("1" if w[max(0, i - 1):i + 1] == "ab" else "0" for i in range(len(w)))
            self.assertEqual(m.run(w)[0], expected)

    def test_moore_parity(self):
        m = example("moore_parity.json")
        for w in all_strings("01", 8):
            expected = "0" + "".join(str(w[:i + 1].count("1") % 2) for i in range(len(w)))
            self.assertEqual(m.run(w)[0], expected)


class TestSafety(unittest.TestCase):

    def test_turing_machine_that_never_halts(self):
        """A TM that moves right forever must stop at the step limit, not hang."""
        tm = build_machine({
            "type": "turing", "states": ["q0", "qa"], "alphabet": ["a"],
            "tape_alphabet": ["a", "_"], "start": "q0", "finals": ["qa"],
            "transitions": [["q0", "a", "q0", "a", "R"], ["q0", "_", "q0", "_", "R"]],
        })
        result = simulate(tm, "a", limit=500)
        self.assertFalse(result.accepted)
        self.assertTrue(result.stopped_by_limit)

    def test_bad_table_gives_clear_error(self):
        from loader import check
        with self.assertRaises(ValueError):
            check({"type": "finite", "states": ["q0"], "alphabet": ["a"], "start": "q9",
                   "finals": [], "transitions": []})


if __name__ == "__main__":
    unittest.main(verbosity=2)
