"""
CFG Derivation & Parse Tree Visualizer — Group 6
CSET302 | Automata Theory and Computability | Bennett University

Streamlit front-end: professional dashboard layout for analysis results.
"""
import streamlit as st
from lark.exceptions import LarkError

from cfg_engine import (
    parse_cfg,
    parse_string,
    generate_derivation,
    tree_to_dot,
    count_ambiguities,
)

# ── Page configuration ──────────────────────────────────────────────────────
st.set_page_config(
    page_title="CFG Derivation & Parse Tree Visualizer",
    page_icon="🌳",
    layout="wide",
)

# ── Global CSS — compact, professional, dark-theme-compatible ────────────────
st.markdown(
    """
    <style>
    /* ── Summary cards ── */
    .summary-card {
        background: linear-gradient(135deg, #1e2a3a 0%, #16213e 100%);
        border: 1px solid #2d4a6e;
        border-radius: 10px;
        padding: 14px 18px;
        text-align: center;
        margin-bottom: 4px;
    }
    .summary-card .card-label {
        font-size: 0.72rem;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #8aaac8;
        margin-bottom: 6px;
    }
    .summary-card .card-value {
        font-size: 1.55rem;
        font-weight: 700;
        line-height: 1.1;
    }
    .card-accepted  { color: #4caf83; }
    .card-rejected  { color: #e05c5c; }
    .card-neutral   { color: #7eaee8; }

    /* ── Status badge ── */
    .status-badge {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 7px 18px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.95rem;
        margin-bottom: 2px;
    }
    .badge-accepted { background:#0d3321; border:1px solid #2e7d4f; color:#4caf83; }
    .badge-rejected { background:#3b1010; border:1px solid #8b2222; color:#e05c5c; }

    /* ── Section headings ── */
    .section-heading {
        font-size: 0.95rem;
        font-weight: 600;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        color: #8aaac8;
        border-bottom: 1px solid #2d4a6e;
        padding-bottom: 5px;
        margin: 18px 0 10px 0;
    }

    /* ── Grammar info table ── */
    .grammar-info {
        background: #131c2b;
        border: 1px solid #2d4a6e;
        border-radius: 8px;
        padding: 12px 16px;
        font-size: 0.88rem;
        line-height: 1.8;
    }
    .grammar-info .gi-label { color: #8aaac8; font-weight: 600; min-width: 130px; display: inline-block; }
    .grammar-info .gi-value { color: #ddeeff; font-family: monospace; }
    .prod-rule {
        font-family: 'Courier New', monospace;
        font-size: 0.84rem;
        background: #1a2638;
        border-left: 3px solid #2B5BA8;
        padding: 3px 10px;
        margin: 2px 0;
        border-radius: 0 4px 4px 0;
        color: #c9dcfb;
    }

    /* ── Derivation steps ── */
    .deriv-step {
        display: flex;
        align-items: baseline;
        gap: 8px;
        padding: 4px 10px;
        margin: 2px 0;
        border-radius: 5px;
        font-family: 'Courier New', monospace;
        font-size: 0.85rem;
        background: #131c2b;
        border: 1px solid #1e2f45;
    }
    .deriv-step:last-child {
        background: #0d2318;
        border-color: #2e7d4f;
        font-weight: 700;
    }
    .step-num {
        font-size: 0.72rem;
        color: #5577aa;
        min-width: 20px;
        text-align: right;
    }
    .step-form { color: #c9dcfb; }
    .step-form-final { color: #4caf83; }

    /* ── Parse-tree container ── */
    .tree-container {
        background: #131c2b;
        border: 1px solid #2d4a6e;
        border-radius: 10px;
        padding: 10px;
        overflow: auto;
        max-height: 480px;
    }

    /* ── Results dashboard wrapper ── */
    .results-header {
        background: linear-gradient(90deg, #0f1e30 0%, #16213e 100%);
        border: 1px solid #2d4a6e;
        border-radius: 10px;
        padding: 14px 20px;
        margin-bottom: 16px;
    }
    .results-header h2 {
        margin: 0 0 2px 0;
        font-size: 1.15rem;
        color: #c9dcfb;
        font-weight: 700;
    }
    .results-header p {
        margin: 0;
        font-size: 0.8rem;
        color: #5577aa;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("Project Information")
    st.write("**Group:** 6")
    st.write("**Faculty:** Dr. Vicky Vikrant")
    st.write("**University:** Bennett University")
    st.write("**Course:** CSET302 — Automata Theory and Computability")
    st.divider()
    st.subheader("Grammar Input Guide")
    st.markdown(
        "- One production per line.\n"
        "- Use `->` or `→`.\n"
        "- Separate multi-character symbols with spaces.\n"
        "- Use `ε` or `epsilon` for an empty production.\n"
        "- The first left-hand-side symbol is the start symbol."
    )
    st.code("S -> a S b | ε\nA -> a A | a", language="text")
    st.divider()
    st.caption("Educational simulator. Results depend on the grammar notation and search limits documented in README.md.")

# ── Page header ─────────────────────────────────────────────────────────────
st.title("🌳 CFG Derivation & Parse Tree Visualizer")
st.caption("CSET302 | Automata Theory and Computability | Group 6 | Bennett University")
st.markdown(
    "Enter a context-free grammar and an input string to explore grammar validation, "
    "leftmost and rightmost derivations, and a compact parse tree."
)

st.divider()

# ── Input section ────────────────────────────────────────────────────────────
col_left, col_right = st.columns([3, 2])
with col_left:
    grammar_text = st.text_area(
        "Context-Free Grammar",
        value="S -> a S b | ε",
        height=150,
        help="Example: S -> a S b | ε",
    )
with col_right:
    input_string = st.text_input(
        "Input String",
        value="aabb",
        help="For the example grammar, valid strings include ε (empty), ab, aabb, aaabbb, …",
    )
    st.info("For the example grammar, valid strings: ε, ab, aabb, aaabbb, …")

analyze = st.button(
    "🔍  Analyze Grammar and Generate Results",
    type="primary",
    use_container_width=True,
)

# ═══════════════════════════════════════════════════════════════════════════
#  RESULTS SECTION
# ═══════════════════════════════════════════════════════════════════════════
if analyze:
    # ── Step 1: Parse the grammar ──────────────────────────────────────────
    try:
        cfg = parse_cfg(grammar_text)
    except Exception as exc:
        st.error(f"**Grammar validation failed:** {exc}")
        st.stop()

    # ── Step 2: Try to parse the input string ──────────────────────────────
    display_input = input_string.strip() if input_string.strip() else "ε"
    accepted = False
    parse_tree = None
    parse_error = None

    try:
        parse_tree = parse_string(cfg, input_string)
        accepted = True
    except LarkError:
        accepted = False
    except Exception as exc:
        parse_error = str(exc)

    # ── Results dashboard header ───────────────────────────────────────────
    st.markdown(
        '<div class="results-header">'
        '<h2>📊 Analysis Results</h2>'
        '<p>Grammar parsed · derivations computed · parse tree generated</p>'
        '</div>',
        unsafe_allow_html=True,
    )

    # ═══════════════════════════════════════════════════════════════════════
    # A. SUMMARY CARDS
    # ═══════════════════════════════════════════════════════════════════════
    num_productions = sum(len(v) for v in cfg.productions.values())

    # Build derivation early so we can show step count in the card.
    lm_deriv = None
    rm_deriv = None
    if accepted:
        lm_deriv = generate_derivation(cfg, input_string, strategy="leftmost")
        rm_deriv = generate_derivation(cfg, input_string, strategy="rightmost")
    deriv_steps = (len(lm_deriv) - 1) if lm_deriv else 0

    card1, card2, card3, card4 = st.columns(4)

    with card1:
        status_cls = "card-accepted" if accepted else "card-rejected"
        status_txt = "✓ Accepted" if accepted else "✗ Rejected"
        st.markdown(
            f'<div class="summary-card">'
            f'  <div class="card-label">String Status</div>'
            f'  <div class="card-value {status_cls}">{status_txt}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    with card2:
        st.markdown(
            f'<div class="summary-card">'
            f'  <div class="card-label">Non-Terminals</div>'
            f'  <div class="card-value card-neutral">{len(cfg.nonterminals)}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    with card3:
        st.markdown(
            f'<div class="summary-card">'
            f'  <div class="card-label">Terminals</div>'
            f'  <div class="card-value card-neutral">{len(cfg.terminals)}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    with card4:
        steps_label = str(deriv_steps) if accepted and lm_deriv else "N/A"
        st.markdown(
            f'<div class="summary-card">'
            f'  <div class="card-label">Derivation Steps</div>'
            f'  <div class="card-value card-neutral">{steps_label}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # Acceptance banner
    if accepted:
        st.markdown(
            f'<div class="status-badge badge-accepted">'
            f'✅&nbsp; <code>{display_input}</code> is generated by this grammar.'
            f'</div>',
            unsafe_allow_html=True,
        )
    elif parse_error:
        st.error(f"Parsing error: {parse_error}")
    else:
        st.markdown(
            f'<div class="status-badge badge-rejected">'
            f'❌&nbsp; <code>{display_input}</code> cannot be generated by this grammar.'
            f'</div>',
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # ═══════════════════════════════════════════════════════════════════════
    # B. GRAMMAR INFORMATION
    # ═══════════════════════════════════════════════════════════════════════
    st.markdown('<div class="section-heading">Grammar Information</div>', unsafe_allow_html=True)

    gi_col_a, gi_col_b = st.columns([1, 2])
    with gi_col_a:
        terminals_str = ", ".join(f"`{t}`" for t in sorted(cfg.terminals)) if cfg.terminals else "_none (ε-only)_"
        nonterminals_str = ", ".join(f"`{n}`" for n in sorted(cfg.nonterminals))
        st.markdown(
            f'<div class="grammar-info">'
            f'  <div><span class="gi-label">Start Symbol</span> '
            f'       <span class="gi-value">{cfg.start_symbol}</span></div>'
            f'  <div><span class="gi-label">Non-Terminals</span> '
            f'       <span class="gi-value">{", ".join(sorted(cfg.nonterminals))}</span></div>'
            f'  <div><span class="gi-label">Terminals</span> '
            f'       <span class="gi-value">'
            f'{"(none — ε-only)" if not cfg.terminals else ", ".join(sorted(cfg.terminals))}'
            f'       </span></div>'
            f'  <div><span class="gi-label">Productions</span> '
            f'       <span class="gi-value">{num_productions} alternatives</span></div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    with gi_col_b:
        st.markdown("**Production Rules**")
        for lhs, alternatives in cfg.productions.items():
            rhs_parts = []
            for rhs in alternatives:
                rhs_parts.append(" ".join(rhs) if rhs else "ε")
            rule_str = f"{lhs}  →  " + "  |  ".join(rhs_parts)
            st.markdown(f'<div class="prod-rule">{rule_str}</div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ═══════════════════════════════════════════════════════════════════════
    # C. DERIVATIONS (only shown when accepted)
    # ═══════════════════════════════════════════════════════════════════════
    if accepted:
        st.markdown('<div class="section-heading">Derivations</div>', unsafe_allow_html=True)

        deriv_col_l, deriv_col_r = st.columns(2)

        def render_derivation(steps, label):
            st.markdown(f"**{label}**")
            if not steps:
                st.warning(
                    "A parse was found but the bounded derivation search did not "
                    "find a sequence. Try increasing `max_steps` / `max_states` in `cfg_engine.py`."
                )
                return
            last_idx = len(steps) - 1
            html_parts = []
            for i, form in enumerate(steps):
                shown = "".join(form) if form else "ε"
                is_last = i == last_idx
                form_cls = "step-form-final" if is_last else "step-form"
                html_parts.append(
                    f'<div class="deriv-step">'
                    f'  <span class="step-num">{i}</span>'
                    f'  <span class="{form_cls}">{shown}</span>'
                    f'</div>'
                )
            st.markdown("".join(html_parts), unsafe_allow_html=True)

        with deriv_col_l:
            render_derivation(lm_deriv, "Leftmost Derivation")

        with deriv_col_r:
            render_derivation(rm_deriv, "Rightmost Derivation")

        st.markdown("<br>", unsafe_allow_html=True)

    # ═══════════════════════════════════════════════════════════════════════
    # D. PARSE TREE
    # ═══════════════════════════════════════════════════════════════════════
    if accepted and parse_tree is not None:
        st.markdown('<div class="section-heading">Parse Tree</div>', unsafe_allow_html=True)

        ambiguity_count = count_ambiguities(parse_tree)
        dot_source = tree_to_dot(parse_tree, cfg)

        # Estimate tree depth to pick an appropriate container height.
        # For compact trees we use the graphviz_chart; large trees get a scroll wrapper.
        # Count nodes in the DOT source as a rough size proxy.
        node_count = dot_source.count("-> n")

        st.graphviz_chart(dot_source, use_container_width=False)

        # Caption and metadata
        cap_parts = [
            f"Parse tree for `{display_input}`.",
            f"Earley parser (Lark {__import__('lark').__version__}) with explicit ambiguity.",
        ]
        if ambiguity_count > 0:
            cap_parts.append(f"⚡ Ambiguity markers in tree: {ambiguity_count}.")
        st.caption("  ".join(cap_parts))

        st.markdown("<br>", unsafe_allow_html=True)

    # ═══════════════════════════════════════════════════════════════════════
    # E. DETAILED PARSER OUTPUT (expandable)
    # ═══════════════════════════════════════════════════════════════════════
    if accepted and parse_tree is not None:
        with st.expander("🔍 Detailed Parser Output (Lark tree structure)", expanded=False):
            st.code(parse_tree.pretty(), language="text")
            with st.expander("📄 Raw DOT source for parse tree", expanded=False):
                st.code(dot_source, language="dot")

    # ── Show grammar-valid note even on rejection ──────────────────────────
    if not accepted:
        st.info(
            "The grammar is syntactically valid. "
            "The input string is simply not in the language defined by this grammar."
        )

# ── How-to section (always visible) ─────────────────────────────────────────
st.divider()

with st.expander("📖 How to Use", expanded=False):
    st.markdown(
        "1. Enter production rules in the **Context-Free Grammar** box.\n"
        "2. Enter a string to test in the **Input String** box.\n"
        "3. Click **Analyze Grammar and Generate Results**.\n"
        "4. Review:\n"
        "   - **Summary cards** — acceptance status, grammar size, derivation steps.\n"
        "   - **Grammar information** — start symbol, terminals, non-terminals, production rules.\n"
        "   - **Derivations** — numbered leftmost and rightmost derivation steps.\n"
        "   - **Parse tree** — compact Graphviz visualization (CFG root, not Lark wrapper).\n"
        "   - **Detailed parser output** — raw Lark tree structure (expandable)."
    )

st.caption(
    "Educational simulator · Group 6 · CSET302 · Bennett University · "
    "Results depend on grammar notation and search limits in README.md."
)
