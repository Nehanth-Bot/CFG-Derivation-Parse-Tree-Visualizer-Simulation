"""
CFG engine for the CFG Derivation & Parse Tree Visualizer.

Grammar convention:
- One production per line: S -> a S b | epsilon
- Non-terminals are symbols appearing on a left-hand side.
- Separate symbols with spaces for multi-character symbols.
- If no spaces are present, the RHS is split into individual characters.
- Terminals containing spaces or multiple characters should be quoted.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import json
import re
import shlex
from typing import Dict, List, Tuple, Iterable, Optional

from lark import Lark, Tree, Token


@dataclass
class CFG:
    start_symbol: str
    nonterminals: set[str]
    productions: Dict[str, List[List[str]]]
    terminals: set[str]


def _tokenize_rhs(text: str) -> List[str]:
    text = text.strip()
    if not text or text in {"ε", "epsilon", "EPSILON", "λ", "lambda", "Λ"}:
        return []
    # shlex handles quoted multi-character terminals such as "id".
    if any(ch.isspace() for ch in text) or '"' in text or "'" in text:
        return shlex.split(text)
    # Compact notation: aSb becomes ["a", "S", "b"].
    return list(text)


def parse_cfg(grammar_text: str) -> CFG:
    productions: Dict[str, List[List[str]]] = {}
    for line_no, raw_line in enumerate(grammar_text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if "->" in line:
            lhs, rhs = line.split("->", 1)
        elif "→" in line:
            lhs, rhs = line.split("→", 1)
        else:
            raise ValueError(f"Line {line_no}: expected '->' or '→'.")
        lhs = lhs.strip()
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", lhs):
            raise ValueError(f"Line {line_no}: invalid non-terminal name '{lhs}'.")
        alternatives = productions.setdefault(lhs, [])
        for alternative in rhs.split("|"):
            alternatives.append(_tokenize_rhs(alternative))

    if not productions:
        raise ValueError("Enter at least one production rule.")
    nonterminals = set(productions)
    start_symbol = next(iter(productions))
    for lhs, alternatives in productions.items():
        if not alternatives:
            raise ValueError(f"Non-terminal {lhs} has no production.")
        for rhs in alternatives:
            if not rhs and len(rhs) == 0:
                continue
            for symbol in rhs:
                if symbol in {"ε", "epsilon", "λ"}:
                    raise ValueError("Use ε as the complete alternative, not as a RHS symbol.")
    terminals = {
        symbol
        for alternatives in productions.values()
        for rhs in alternatives
        for symbol in rhs
        if symbol not in nonterminals
    }
    return CFG(start_symbol, nonterminals, productions, terminals)


def _lark_grammar(cfg: CFG) -> str:
    names = {nt: f"nt_{i}" for i, nt in enumerate(cfg.productions)}
    lines = [f"start: {names[cfg.start_symbol]}"]
    for nt, alternatives in cfg.productions.items():
        rendered = []
        for rhs in alternatives:
            parts = []
            for sym in rhs:
                if sym in cfg.nonterminals:
                    parts.append(names[sym])
                else:
                    parts.append(json.dumps(sym, ensure_ascii=False))
            rendered.append(" ".join(parts))
        lines.append(f"{names[nt]}: " + "\n    | ".join(rendered))
    return "\n".join(lines)


def parse_string(cfg: CFG, input_string: str):
    grammar = _lark_grammar(cfg)
    parser = Lark(
        grammar,
        parser="earley",
        start="start",
        ambiguity="explicit",
        keep_all_tokens=True,
    )
    normalized = input_string.strip()
    # Whitespace-separated input is convenient for multi-character terminals.
    if any(ch.isspace() for ch in normalized):
        normalized = "".join(normalized.split())
    return parser.parse(normalized)


def _is_nonterminal(symbol: str, cfg: CFG) -> bool:
    return symbol in cfg.nonterminals


def _form_key(form: Tuple[str, ...]) -> Tuple[str, ...]:
    return tuple(form)


def generate_derivation(
    cfg: CFG,
    target: str,
    strategy: str = "leftmost",
    max_steps: int = 40,
    max_states: int = 100000,
) -> Optional[List[List[str]]]:
    """Breadth-first search for one valid derivation of target.

    The queue guarantees the first returned derivation uses the fewest
    production applications among explored paths. Search is bounded.
    """
    if strategy not in {"leftmost", "rightmost"}:
        raise ValueError("strategy must be 'leftmost' or 'rightmost'")
    target = "".join(target.split())
    initial = (cfg.start_symbol,)
    queue = deque([(initial, [list(initial)])])
    visited = {_form_key(initial)}
    explored = 0

    while queue and explored < max_states:
        form, path = queue.popleft()
        explored += 1
        if all(not _is_nonterminal(s, cfg) for s in form):
            if "".join(form) == target:
                return path
            continue
        if len(path) - 1 >= max_steps:
            continue

        positions = [i for i, sym in enumerate(form) if _is_nonterminal(sym, cfg)]
        position = positions[0] if strategy == "leftmost" else positions[-1]
        nt = form[position]
        for rhs in cfg.productions.get(nt, []):
            next_form = form[:position] + tuple(rhs) + form[position + 1:]
            key = _form_key(next_form)
            if key in visited:
                continue
            visited.add(key)
            queue.append((next_form, path + [list(next_form)]))
    return None


def _get_actual_root(tree: Tree) -> Tree:
    """Strip the Lark 'start' wrapper so the CFG start symbol is the root.

    Lark wraps every grammar's top-level rule in an implicit 'start' node.
    When the user's grammar first rule is 'S', the returned tree is::

        Tree('start', [Tree('nt_0', ...)])

    This helper skips that wrapper so the visualized root is 'nt_0' (which
    maps to the user's start symbol, e.g. 'S').
    """
    if isinstance(tree, Tree) and str(tree.data) == "start" and len(tree.children) == 1:
        child = tree.children[0]
        if isinstance(child, Tree):
            return child
    return tree


def tree_to_dot(tree: Tree, cfg: Optional[CFG] = None) -> str:
    """Convert a Lark parse tree to a compact Graphviz DOT string.

    - Strips the Lark 'start' wrapper so the CFG start symbol is the root.
    - Uses compact layout attributes to keep the tree small.
    - Non-terminal nodes are rendered in blue; terminal (leaf) nodes in green.
    """
    # Build a mapping from internal Lark names (nt_0, nt_1, …) → user symbols.
    display_names: Dict[str, str] = {}
    if cfg is not None:
        display_names = {f"nt_{i}": nt for i, nt in enumerate(cfg.productions)}

    # Strip the synthetic 'start' wrapper added by Lark.
    root = _get_actual_root(tree)

    lines = [
        "digraph ParseTree {",
        # Compact graph-level attributes.
        '  graph [ordering="out", nodesep=0.25, ranksep=0.35, pad=0.15,'
        ' fontsize=11, bgcolor="transparent"];',
        # Non-terminal node style (blue-ish).
        '  node [shape=box, style="rounded,filled", fillcolor="#C9DCFB",'
        ' color="#2B5BA8", fontcolor="#1a1a2e", fontsize=11, margin="0.08,0.04"];',
        # Edge style.
        '  edge [color="#5577AA", arrowsize=0.6];',
    ]

    counter = [0]

    def walk(node, parent: Optional[str] = None) -> None:
        node_id = f"n{counter[0]}"
        counter[0] += 1
        if isinstance(node, Tree):
            raw_name = str(node.data)
            if raw_name == "_ambig":
                # Ambiguity marker: show it distinctly.
                label = "⚡ ambig"
                lines.append(
                    f'  {node_id} [label="{_dot_escape(label)}",'
                    ' fillcolor="#FFE0B2", color="#E65100", fontcolor="#BF360C"];'
                )
            else:
                label = display_names.get(raw_name, raw_name)
                lines.append(
                    f'  {node_id} [label="{_dot_escape(label)}",'
                    ' fillcolor="#C9DCFB", color="#2B5BA8"];'
                )
            if parent is not None:
                lines.append(f"  {parent} -> {node_id};")
            for child in node.children:
                walk(child, node_id)
        else:
            # Leaf / terminal token — render with ε when empty.
            token_str = str(node)
            label = token_str if token_str else "ε"
            lines.append(
                f'  {node_id} [label="{_dot_escape(label)}",'
                ' fillcolor="#C8EDCC", color="#2E7D32", fontcolor="#1B5E20"];'
            )
            if parent is not None:
                lines.append(f"  {parent} -> {node_id};")

    walk(root)
    lines.append("}")
    return "\n".join(lines)


def _dot_escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def count_ambiguities(tree: Tree) -> int:
    """Count parse alternatives represented by Lark's explicit _ambig nodes."""
    def count(node):
        if isinstance(node, Tree):
            if str(node.data) == "_ambig":
                return sum(count(child) for child in node.children)
            return sum(count(child) for child in node.children)
        return 0
    return count(tree)
