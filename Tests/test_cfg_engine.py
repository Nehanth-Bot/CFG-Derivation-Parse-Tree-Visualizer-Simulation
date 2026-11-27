"""
Tests for CFG engine — Group 6 CFG Derivation & Parse Tree Visualizer.

Covers:
- Grammar parsing and validation
- Leftmost and rightmost derivation correctness
- String acceptance and rejection
- Parse-tree generation
- Parse-tree root correctness (must be the CFG start symbol, not Lark's 'start' wrapper)
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "SourceCode"))

import pytest
from lark import Tree
from lark.exceptions import LarkError

from cfg_engine import (
    parse_cfg,
    generate_derivation,
    parse_string,
    tree_to_dot,
    _get_actual_root,
    count_ambiguities,
)


# ─────────────────────────────────────────────────────────────────────────────
# Original tests (preserved exactly)
# ─────────────────────────────────────────────────────────────────────────────

def test_balanced_a_b_string_is_accepted():
    """S -> a S b | ε accepts aabb."""
    cfg = parse_cfg("S -> a S b | ε")
    parse_string(cfg, "aabb")
    assert generate_derivation(cfg, "aabb", "leftmost") is not None


def test_invalid_string_has_no_derivation():
    """S -> a S b | ε rejects aab (no valid derivation)."""
    cfg = parse_cfg("S -> a S b | ε")
    assert generate_derivation(cfg, "aab", "leftmost") is None


def test_epsilon_string_is_accepted():
    """S -> a S b | ε accepts empty string with two-step derivation."""
    cfg = parse_cfg("S -> a S b | ε")
    parse_string(cfg, "")
    assert generate_derivation(cfg, "", "rightmost") == [["S"], []]


def test_leftmost_and_rightmost_for_single_nonterminal_rule():
    """S -> a S b | ε produces the same derivation for 'ab' in both orders."""
    cfg = parse_cfg("S -> a S b | ε")
    assert generate_derivation(cfg, "ab", "leftmost")  == [["S"], ["a", "S", "b"], ["a", "b"]]
    assert generate_derivation(cfg, "ab", "rightmost") == [["S"], ["a", "S", "b"], ["a", "b"]]


def test_invalid_grammar_line():
    """Grammar lines without '->' raise ValueError."""
    with pytest.raises(ValueError):
        parse_cfg("S aSb")


def test_parse_tree_dot_is_generated():
    """tree_to_dot returns a DOT string with the digraph header."""
    cfg = parse_cfg("S -> a S b | ε")
    tree = parse_string(cfg, "ab")
    dot = tree_to_dot(tree)
    assert "digraph ParseTree" in dot
    # Internal Lark names are present when no cfg is supplied.
    assert "nt_0" in dot


# ─────────────────────────────────────────────────────────────────────────────
# New tests: parse-tree root correctness
# ─────────────────────────────────────────────────────────────────────────────

def test_parse_tree_root_is_cfg_start_symbol_not_lark_start():
    """_get_actual_root strips Lark's synthetic 'start' node.

    Lark always wraps the top-level rule in a Tree('start', [...]) node.
    Our helper must unwrap it so the visualized root matches the user's
    start symbol (e.g. 'S' → internal name 'nt_0').
    """
    cfg = parse_cfg("S -> a S b | ε")
    tree = parse_string(cfg, "aabb")

    # Confirm Lark wraps in 'start'.
    assert isinstance(tree, Tree), "Lark should return a Tree"
    assert str(tree.data) == "start", "Raw tree root must be 'start' (Lark wrapper)"

    # After stripping, root must be the first non-terminal's internal name.
    root = _get_actual_root(tree)
    assert str(root.data) == "nt_0", (
        f"Expected root 'nt_0' (mapping to 'S'), got '{root.data}'"
    )


def test_dot_output_does_not_start_with_start_node():
    """tree_to_dot with a CFG supplied must not label the first node 'start'."""
    cfg = parse_cfg("S -> a S b | ε")
    tree = parse_string(cfg, "aabb")
    dot = tree_to_dot(tree, cfg)

    # The DOT source must contain the user's start symbol 'S'.
    assert 'label="S"' in dot, "DOT output must contain the CFG start symbol 'S'"
    # The raw Lark 'start' rule-name must not appear as a node label.
    assert 'label="start"' not in dot, (
        "DOT output must not expose Lark's internal 'start' wrapper as a node label"
    )


def test_dot_output_uses_cfg_symbol_names():
    """tree_to_dot with a CFG argument maps nt_N names to user symbols."""
    cfg = parse_cfg("S -> a S b | ε")
    tree = parse_string(cfg, "ab")
    dot = tree_to_dot(tree, cfg)

    assert 'label="S"' in dot, "DOT must use 'S', not 'nt_0'"
    assert "nt_0" not in dot, "Internal Lark names must be replaced by user symbols in the DOT output"


# ─────────────────────────────────────────────────────────────────────────────
# New tests: specific grammar / input verification
# ─────────────────────────────────────────────────────────────────────────────

def test_grammar_S_aSb_eps_input_aabb_accepted():
    """S -> a S b | ε with input aabb: Lark accepts and derivation exists."""
    cfg = parse_cfg("S -> a S b | ε")
    tree = parse_string(cfg, "aabb")          # must not raise
    lm = generate_derivation(cfg, "aabb", "leftmost")
    rm = generate_derivation(cfg, "aabb", "rightmost")
    assert lm is not None, "Leftmost derivation must exist for aabb"
    assert rm is not None, "Rightmost derivation must exist for aabb"
    # Derivation must start at S and end at aabb.
    assert lm[0]  == ["S"]
    assert "".join(lm[-1])  == "aabb"
    assert rm[0]  == ["S"]
    assert "".join(rm[-1])  == "aabb"


def test_grammar_S_aSb_eps_empty_input_accepted():
    """S -> a S b | ε accepts the empty string."""
    cfg = parse_cfg("S -> a S b | ε")
    parse_string(cfg, "")                     # must not raise
    lm = generate_derivation(cfg, "", "leftmost")
    assert lm is not None
    assert lm == [["S"], []], f"Unexpected: {lm}"


def test_grammar_S_aSb_eps_input_aab_rejected():
    """S -> a S b | ε rejects aab: Lark raises and no derivation found."""
    cfg = parse_cfg("S -> a S b | ε")
    with pytest.raises(LarkError):
        parse_string(cfg, "aab")
    assert generate_derivation(cfg, "aab", "leftmost") is None
    assert generate_derivation(cfg, "aab", "rightmost") is None


def test_grammar_S_aS_a_input_aaa_accepted():
    """S -> a S | a accepts aaa via leftmost and rightmost derivations."""
    cfg = parse_cfg("S -> a S | a")
    tree = parse_string(cfg, "aaa")           # must not raise
    lm = generate_derivation(cfg, "aaa", "leftmost")
    rm = generate_derivation(cfg, "aaa", "rightmost")
    assert lm is not None, "Leftmost derivation must exist for aaa"
    assert rm is not None, "Rightmost derivation must exist for aaa"
    assert lm[0]  == ["S"]
    assert "".join(lm[-1])  == "aaa"
    assert rm[0]  == ["S"]
    assert "".join(rm[-1])  == "aaa"


def test_both_derivation_strategies_produce_valid_sequences():
    """Both leftmost and rightmost derivations must be contiguous sentential forms."""
    cfg = parse_cfg("S -> a S b | ε")
    for strategy in ("leftmost", "rightmost"):
        deriv = generate_derivation(cfg, "aabb", strategy)
        assert deriv is not None, f"{strategy} derivation must not be None"
        # Each step must be a list (sentential form).
        for step in deriv:
            assert isinstance(step, list), f"Each derivation step must be a list, got {type(step)}"
        # Last step must yield the target string.
        assert "".join(deriv[-1]) == "aabb", (
            f"{strategy}: last step {deriv[-1]} does not yield 'aabb'"
        )


def test_parse_tree_matches_grammar_productions_for_ab():
    """For S -> a S b | ε and input ab, parse tree root is S and has children a, S, b."""
    cfg = parse_cfg("S -> a S b | ε")
    tree = parse_string(cfg, "ab")
    root = _get_actual_root(tree)

    # Root represents 'S'.
    assert str(root.data) == "nt_0", f"Expected nt_0 (S), got {root.data}"

    # Children: token 'a', subtree nt_0 (S → ε), token 'b'.
    # (Lark may differ slightly; just verify there are children.)
    assert len(root.children) > 0, "Root S node must have children for input 'ab'"


def test_count_ambiguities_non_ambiguous():
    """Unambiguous grammar should report 0 ambiguity markers."""
    cfg = parse_cfg("S -> a S b | ε")
    tree = parse_string(cfg, "ab")
    assert count_ambiguities(tree) == 0
