# Math QA Auditor

**Offline symbolic mathematics verification with transparent CSV + HTML reports.**

A compact Python portfolio project for reviewing supplied expressions against reference answers. It checks algebraic equivalence using SymPy and flags concrete numerical counterexamples when expressions disagree. When equality is not proven, it reports **inconclusive** rather than claiming the expressions match.

## Features

- Safe, explicitly restricted expression parser (no `eval` or arbitrary Python calls)
- Symbolic verification for algebra, identities, and elementary functions
- Conservative numerical mismatch checks with reproducible counterexamples
- Exportable CSV results, JSON summary, and responsive standalone HTML report
- Unit tests and GitHub Actions continuous integration
- Completely offline workflow; generated example data is fictional

## Quick start

From the repository root, run these commands with Python 3.10 or later.

```bash
cd portfolio/math-qa-auditor
python -m pip install -e '.[dev]'
python -m math_qa_auditor examples/equations.csv --output demo-output
python -m pytest -q
```

Open `demo-output/report.html` in your browser. The generated CSV and JSON are in the same directory. The `output/` directory contains bundled example reports.

## Input CSV

| id | expression | expected |
| --- | --- | --- |
| 001 | `sin(x)**2 + cos(x)**2` | `1` |
| 003 | `x**2` | `x` |

Supported variables: `x`, `y`, `z`, `t`. Constants: `pi`, `E`. Functions: `sin`, `cos`, `tan`, `exp`, `log`, `sqrt`, `Abs`. Use Python notation (`**` for exponentiation).

## Status meanings

| Status | Meaning |
| --- | --- |
| `equivalent` | SymPy proved the difference simplifies to zero. |
| `mismatch` | A numerical counterexample or unequal constant was found. |
| `inconclusive` | Equivalence could not be proved, but no counterexample was found in the limited checks. |
| `invalid` | Unsupported syntax, malformed expression, or evaluation failure. |

**Limitations:** This is an automated first-pass QA utility, **not a mathematical proof assistant**. Simplification and numerical checks may not resolve all domain/branch cases. A symbolic identity may have domain restrictions; reviewers must evaluate those separately. For client work, always follow the client's rules on whether automated/AI-assisted verification is allowed.

## Portfolio summary

- **Role:** Python algorithm & QA developer
- **Stack:** Python, SymPy, AST, CSV, pytest, GitHub Actions, HTML
- **Deliverables:** auditable validation pipeline, human-readable reports, automated tests
- **Use cases:** mathematics QA, formula auditing, training-data checks, numeric validation

The project is independently constructed for demonstration; it contains no employer or client information.
