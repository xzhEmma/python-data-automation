"""Safe, offline mathematical-expression auditing with SymPy."""
from __future__ import annotations

import ast
import csv
import html
import json
from pathlib import Path
from typing import Any

import sympy as sp

SYMBOLS = {name: sp.Symbol(name, real=True) for name in ('x', 'y', 'z', 't')}
CONSTANTS = {'pi': sp.pi, 'E': sp.E}
FUNCTIONS = {'sin': sp.sin, 'cos': sp.cos, 'tan': sp.tan, 'exp': sp.exp,
             'log': sp.log, 'sqrt': sp.sqrt, 'Abs': sp.Abs}
OPERATORS = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b,
             ast.Mult: lambda a, b: a * b, ast.Div: lambda a, b: a / b,
             ast.Pow: lambda a, b: a ** b}
MAX_INPUT = 250
MAX_NODES = 70
MAX_POWER = 30


def parse_math(text: str) -> sp.Expr:
    """Convert a small, explicit expression grammar to SymPy, without eval().

    Input is restricted to arithmetic, x/y/z/t, pi/E, and listed functions.
    """
    if not text or len(text) > MAX_INPUT:
        raise ValueError('Expression is empty or too long')
    try:
        tree = ast.parse(text, mode='eval')
    except SyntaxError as exc:
        raise ValueError('Invalid expression syntax') from exc
    if sum(1 for _ in ast.walk(tree)) > MAX_NODES:
        raise ValueError('Expression is too complex')

    def convert(node: ast.AST) -> sp.Expr:
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            if abs(node.value) > 1e12:
                raise ValueError('Number is too large')
            return sp.Rational(str(node.value))
        if isinstance(node, ast.Name):
            if node.id in SYMBOLS:
                return SYMBOLS[node.id]
            if node.id in CONSTANTS:
                return CONSTANTS[node.id]
            raise ValueError(f'Unsupported identifier: {node.id}')
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            val = convert(node.operand)
            return val if isinstance(node.op, ast.UAdd) else -val
        if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
            left, right = convert(node.left), convert(node.right)
            if isinstance(node.op, ast.Pow):
                if not right.is_number or right.is_real is not True:
                    raise ValueError('Powers must be real numeric constants')
                if abs(float(right)) > MAX_POWER:
                    raise ValueError('Exponent is too large')
            return OPERATORS[type(node.op)](left, right)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            func = FUNCTIONS.get(node.func.id)
            if func is None or len(node.args) != 1 or node.keywords:
                raise ValueError('Unsupported function call')
            return func(convert(node.args[0]))
        raise ValueError('Only arithmetic and approved functions are supported')

    return convert(tree.body)


def audit(expression: str, expected: str) -> dict[str, str]:
    """Return equivalent, mismatch, inconclusive, or invalid.

    Numerical checks provide *counterexamples only*; they never prove equality.
    """
    try:
        lhs, rhs = parse_math(expression), parse_math(expected)
        delta = sp.simplify(lhs - rhs)
        if delta == 0:
            return {'status': 'equivalent', 'details': 'Symbolically verified'}
        variables = sorted(lhs.free_symbols | rhs.free_symbols, key=str)
        if not variables:
            value = sp.N(delta, 30)
            if value.is_finite and abs(complex(value)) > 1e-9:
                return {'status': 'mismatch', 'details': 'Different constant values'}
            return {'status': 'inconclusive', 'details': 'Could not prove equality'}
        trials = [(-2, -1, 0.5, 1.5), (1, 2, -0.5, 3), (0.2, 0.7, 1.3, 2.1),
                  (-0.7, 2.5, 0.4, -1.5), (3, -2, 1.1, 0.6)]
        checked = 0
        for row in trials:
            substitutions = dict(zip(variables, row))
            try:
                left_num = complex(sp.N(lhs.subs(substitutions), 20))
                right_num = complex(sp.N(rhs.subs(substitutions), 20))
                if not all(abs(z) < float('inf') for z in (left_num.real, left_num.imag,
                                                          right_num.real, right_num.imag)):
                    continue
                checked += 1
                if abs(left_num - right_num) > 1e-8 * max(1, abs(left_num), abs(right_num)):
                    assignment = ', '.join(f'{v}={substitutions[v]}' for v in variables)
                    return {'status': 'mismatch', 'details': f'Counterexample: {assignment}'}
            except (TypeError, ValueError, ZeroDivisionError, OverflowError):
                continue
        return {'status': 'inconclusive', 'details': f'No symbolic proof; {checked} valid samples'}
    except (ValueError, TypeError, ZeroDivisionError, OverflowError, RecursionError) as exc:
        return {'status': 'invalid', 'details': str(exc)[:140]}


def audit_csv(input_path: Path) -> list[dict[str, str]]:
    with input_path.open('r', encoding='utf-8-sig', newline='') as handle:
        reader = csv.DictReader(handle)
        required = {'id', 'expression', 'expected'}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError('CSV must contain id, expression, expected columns')
        output = []
        for row in reader:
            record = {k: str(row.get(k) or '') for k in ('id', 'expression', 'expected')}
            output.append({**record, **audit(record['expression'], record['expected'])})
        return output


def write_reports(records: list[dict[str, str]], output_dir: Path) -> dict[str, int]:
    output_dir.mkdir(parents=True, exist_ok=True)
    columns = ('id', 'expression', 'expected', 'status', 'details')
    with (output_dir / 'audit_results.csv').open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        writer.writerows(records)
    summary = {status: sum(r['status'] == status for r in records)
               for status in ('equivalent', 'mismatch', 'inconclusive', 'invalid')}
    summary['total'] = len(records)
    (output_dir / 'summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    rows_html = '\n'.join('<tr>' + ''.join(f'<td>{html.escape(row[key])}</td>' for key in columns) + '</tr>'
                          for row in records)
    cards = ''.join(f'<div class="stat"><strong>{count}</strong><span>{html.escape(status.title())}</span></div>'
                    for status, count in summary.items())
    page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>Math QA Audit Report</title><meta name="viewport" content="width=device-width,initial-scale=1">
<style>body{{font-family:system-ui,sans-serif;max-width:1100px;margin:48px auto;padding:0 20px;color:#172235;background:#f6f8fc}}
h1{{font-size:2.2rem;margin-bottom:6px}}p{{color:#536176}}.stats{{display:flex;gap:12px;flex-wrap:wrap;margin:30px 0}}.stat{{background:white;border:1px solid #e0e5ee;border-radius:12px;padding:18px 25px;min-width:120px;display:flex;flex-direction:column}}.stat strong{{font-size:2rem}}.stat span{{color:#637084}}table{{width:100%;border-collapse:collapse;background:white}}th,td{{padding:13px;text-align:left;border-bottom:1px solid #e8edf3;vertical-align:top;overflow-wrap:anywhere}}th{{background:#edf2f9}}.tablewrap{{overflow-x:auto;border-radius:12px;border:1px solid #e0e5ee}}</style></head>
<body><h1>Mathematical QA Audit</h1><p>Symbolic checks with conservative numerical counterexamples. Inconclusive does not mean correct.</p>
<section class="stats">{cards}</section><div class="tablewrap"><table><thead><tr>{''.join('<th>'+c.title()+'</th>' for c in columns)}</tr></thead>
<tbody>{rows_html}</tbody></table></div></body></html>'''
    (output_dir / 'report.html').write_text(page, encoding='utf-8')
    return summary
