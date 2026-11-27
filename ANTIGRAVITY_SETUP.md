# Running Group 6 CFG Visualizer in Antigravity

## 1. Extract and open
1. Download and extract `Group6_CFG_Visualizer_MilestoneII.zip`.
2. Open Antigravity.
3. Select **Open Folder** and choose the extracted `Group6_CFG_Visualizer` folder (the folder containing `README.md`, `SourceCode`, `Tests`, and `Report`).
4. Open the integrated terminal.

## 2. Create the Python environment
In the terminal, run:

```powershell
cd SourceCode
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run this for the current terminal only, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

If `py` is not recognized, use `python` instead.

## 3. Select the interpreter
1. Open the command palette in Antigravity.
2. Search for **Python: Select Interpreter**.
3. Select the interpreter inside `SourceCode/.venv`.
4. If Antigravity does not show that command, open its Python extension/interpreter settings and select the `.venv` interpreter.

## 4. Run the automated tests
From the project root:

```powershell
python -m pytest Tests -v
```

Or, while the terminal is inside `SourceCode`, run:

```powershell
python -m pytest ../Tests -v
```

The test suite currently contains six engine tests. Record the result from your own machine.

## 5. Launch the simulator
Make sure the terminal is inside `SourceCode` and the virtual environment is active:

```powershell
streamlit run app.py
```

Open the local address printed in the terminal, usually `http://localhost:8501`.

## 6. Test these examples in the browser

### Example A — balanced a/b strings
Grammar:
```text
S -> a S b | ε
```
Input: `aabb`  
Expected: Accepted.

Try also `ab`, empty input, and `aab` (expected rejected).

### Example B — one or more a's
Grammar:
```text
S -> a S | a
```
Input: `aaa`  
Expected: Accepted.

Try `b` (expected rejected).

### Example C — grammar with multiple non-terminals
Grammar:
```text
S -> A B
A -> a
B -> b
```
Input: `ab`  
Expected: Accepted.

## 7. Capture genuine screenshots
Capture:
- Main application with grammar and input.
- Accepted string with leftmost and rightmost derivations.
- Parse tree.
- Rejected string.
- Invalid grammar message.
- Terminal showing the test results.

Save them under a new `Screenshots` folder in the project root. Only include screenshots from your actual run.

## 8. Antigravity agent prompt
Paste this into Antigravity's agent/chat panel after opening the project folder:

> Review this existing Group 6 CFG Derivation & Parse Tree Visualizer project. First inspect README.md, SourceCode/app.py, SourceCode/cfg_engine.py, requirements.txt and Tests/test_cfg_engine.py. Do not replace the project with a different framework. Run the test suite and identify any failures. Then run or help me run the Streamlit application. Check CFG parsing, epsilon input, accepted and rejected strings, leftmost derivations, rightmost derivations, parse-tree labels and ambiguous grammars. Fix bugs in small, explainable changes, add regression tests for each fix, and update README.md to match the actual behavior. Do not claim a feature works unless you have run a test for it. Do not invent screenshots, test results, team contributions, enrolment numbers or report observations. Keep the app in Python + Streamlit.

## Troubleshooting
- `streamlit` not recognized: activate `.venv` and run `python -m pip install -r requirements.txt`; alternatively run `python -m streamlit run app.py`.
- `No module named lark`: install dependencies in the selected `.venv` interpreter.
- Browser page not opening: use the exact `Local URL` printed by Streamlit.
- Port already in use: stop the earlier Streamlit terminal with Ctrl+C, then run again.
