# CFG Derivation & Parse Tree Visualizer — Group 6

**Course:** CSET302 – Automata Theory and Computability  
**University:** Bennett University  
**Faculty:** Dr. Vicky Vikrant  
**Technology:** Python 3.12, Streamlit ≥ 1.37, Lark ≥ 1.1.9 (Earley parser), Graphviz (via Streamlit)

---

## Overview

An educational simulator that accepts a context-free grammar (CFG), validates an input string, generates leftmost and rightmost derivations, and displays a compact parse tree inside a professional dashboard UI.

---

## Supported Features

- CFG production-rule input using `->` or `→`
- Epsilon productions (`ε`, `epsilon`, `λ`)
- Grammar summary (non-terminals, terminals, start symbol and production alternatives)
- String recognition using Lark's Earley parser
- Leftmost and rightmost derivation search (bounded BFS)
- Compact parse-tree visualization (Graphviz, via `st.graphviz_chart`)
  - Lark's synthetic `start` wrapper is stripped; the CFG start symbol is the displayed root
  - Compact node size, font, and spacing attributes
  - Non-terminals styled in blue; terminals styled in green
- Professional dashboard results layout:
  - Summary cards (acceptance status, non-terminal count, terminal count, derivation steps)
  - Grammar information section (start symbol, terminals, non-terminals, production rules)
  - Side-by-side leftmost and rightmost derivations with numbered steps
  - Parse tree visualization
  - Expandable detailed parser output (Lark tree structure + raw DOT source)
- Basic invalid grammar and rejected-string feedback

---

## Requirements

- Python 3.10 or later
- pip
- Internet access for the first dependency installation

---

## Installation

Open a terminal in the `SourceCode` directory and run:

```bash
python -m venv .venv

# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Windows CMD:
.venv\Scripts\activate.bat
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

---

## Run

```bash
cd SourceCode
streamlit run app.py
```

Streamlit prints a local URL (usually http://localhost:8501). Open it in a browser.

---

## Example

**Grammar:**
```text
S -> a S b | ε
```

**Input:** `aabb`  
**Expected:** Accepted. A valid derivation is:
```text
S ⇒ aSb ⇒ aaSbb ⇒ aabb
```

---

## Grammar Notation

- One production per line.
- The first left-hand-side symbol is the start symbol.
- Non-terminals are the symbols appearing on the left-hand side.
- Separate multi-character symbols with spaces, e.g. `Expr -> Expr + Term | Term`.
- If a right-hand side has no spaces, it is split into individual characters (`aSb` → `a`, `S`, `b`).
- Quote multi-character terminals, e.g. `ID -> "id"`.
- Enter whitespace-separated input for multi-character terminals; the application removes whitespace before parsing.
- Use `ε`, `epsilon`, or `λ` as a complete empty alternative.

---

## Project Structure

```text
Group6_CFG_Visualizer/
├── SourceCode/
│   ├── app.py              ← Streamlit UI (redesigned dashboard)
│   ├── cfg_engine.py       ← CFG parsing, derivation, and tree-to-DOT engine
│   └── requirements.txt
├── Tests/
│   └── test_cfg_engine.py  ← pytest suite (6 original + 10 new tests)
├── Report/
│   ├── CFG_Project_Report.docx
│   └── CFG_Project_Report.pdf
└── README.md
```

---

## Algorithms

- **Recognition and parse-tree generation:** Earley parsing through Lark (`ambiguity="explicit"`).
- **Derivation generation:** Breadth-first search over sentential forms. At each step, the leftmost or rightmost non-terminal is expanded according to the selected strategy.
- **Search bounds:** `max_steps=40` production steps and `max_states=100 000` explored sentential forms (configurable in `cfg_engine.py`).
- **DOT generation:** `tree_to_dot()` strips Lark's synthetic `start` wrapper via `_get_actual_root()` before building the DOT source, so the visualized root is always the user's CFG start symbol.

---

## UI Changes (v2 — November 2026)

| Area | Before | After |
|---|---|---|
| Results layout | Flat, unstyled output | Professional dashboard with cards, sections, and consistent spacing |
| Summary | Three plain `st.metric` widgets | Four summary cards (status, non-terminals, terminals, steps) with colour coding |
| Acceptance status | Plain `st.success` / `st.error` | Styled green/red badge |
| Grammar info | Bullet-point text | Structured panel + formatted production rules |
| Derivations | Tabs with plain `st.write` per step | Side-by-side columns, numbered steps, final step highlighted |
| Parse tree | Full-width, oversized Graphviz chart | Compact chart with `nodesep`, `ranksep`, `fontsize`, `pad` attributes; not full-width |
| Parse tree root | Lark `start` wrapper shown as root | `_get_actual_root()` strips wrapper; CFG start symbol is root |
| Node colours | Single flat blue for all nodes | Blue for non-terminals, green for terminals, orange for `_ambig` |
| Detailed output | Always-visible code block | Collapsible expander (Lark tree + DOT source) |

---

## Tests

From the project root (with the venv active):

```bash
python -m pytest Tests -v
```

**Expected output (16 tests, all pass):**

```
Tests/test_cfg_engine.py::test_balanced_a_b_string_is_accepted            PASSED
Tests/test_cfg_engine.py::test_invalid_string_has_no_derivation           PASSED
Tests/test_cfg_engine.py::test_epsilon_string_is_accepted                 PASSED
Tests/test_cfg_engine.py::test_leftmost_and_rightmost_for_single_nonterminal_rule PASSED
Tests/test_cfg_engine.py::test_invalid_grammar_line                       PASSED
Tests/test_cfg_engine.py::test_parse_tree_dot_is_generated                PASSED
Tests/test_cfg_engine.py::test_parse_tree_root_is_cfg_start_symbol_not_lark_start PASSED
Tests/test_cfg_engine.py::test_dot_output_does_not_start_with_start_node PASSED
Tests/test_cfg_engine.py::test_dot_output_uses_cfg_symbol_names           PASSED
Tests/test_cfg_engine.py::test_grammar_S_aSb_eps_input_aabb_accepted      PASSED
Tests/test_cfg_engine.py::test_grammar_S_aSb_eps_empty_input_accepted     PASSED
Tests/test_cfg_engine.py::test_grammar_S_aSb_eps_input_aab_rejected       PASSED
Tests/test_cfg_engine.py::test_grammar_S_aS_a_input_aaa_accepted          PASSED
Tests/test_cfg_engine.py::test_both_derivation_strategies_produce_valid_sequences PASSED
Tests/test_cfg_engine.py::test_parse_tree_matches_grammar_productions_for_ab PASSED
Tests/test_cfg_engine.py::test_count_ambiguities_non_ambiguous            PASSED
```

---

## Known Limitations

- The simulator uses a compact notation. For multi-character grammar symbols, separate symbols with spaces; quote multi-character terminals.
- The derivation search is bounded (40 production steps and 100 000 explored sentential forms by default).
- The parser's returned tree may contain an `_ambig` node for ambiguous grammars. The UI displays ambiguity markers distinctly (orange nodes) but does not yet provide a separate selectable tree viewer for every alternative.
- Input whitespace is removed before parsing. Do not use meaningful whitespace as a terminal.
- This is an educational prototype; verify all test cases and capture screenshots on the actual machine before submitting.

---

## Team Contributions and Acknowledgements

Complete this section only after confirming actual member-wise work. Do not claim a task was completed by a member unless that member performed it.
