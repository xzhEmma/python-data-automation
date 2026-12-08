import csv
from pathlib import Path

import pytest

from math_qa_auditor import audit, audit_csv, parse_math, write_reports


def test_trig_identity():
    assert audit('sin(x)**2+cos(x)**2', '1')['status'] == 'equivalent'


def test_polynomial_identity():
    assert audit('(x+1)**2', 'x**2+2*x+1')['status'] == 'equivalent'


def test_wrong_formula_has_counterexample():
    result = audit('x**2', 'x')
    assert result['status'] == 'mismatch'
    assert 'x=' in result['details']


def test_absolute_value_not_equal_to_variable():
    assert audit('sqrt(x**2)', 'x')['status'] == 'mismatch'


@pytest.mark.parametrize('expression', ['__import__("os")', 'x.__class__', '[x]',
                                         'x**x', '2**999', 'foo(x)', 'sin(x,y)', ''])
def test_unsafe_or_unsupported_rejected(expression):
    assert audit(expression, '1')['status'] == 'invalid'


def test_csv_to_reports(tmp_path):
    source = tmp_path / 'source.csv'
    with source.open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['id', 'expression', 'expected'])
        w.writerow(['1', 'x+1', '1+x'])
        w.writerow(['2', 'x', 'x+1'])
    records = audit_csv(source)
    summary = write_reports(records, tmp_path / 'out')
    assert summary['equivalent'] == 1
    assert summary['mismatch'] == 1
    assert (tmp_path / 'out/report.html').exists()
    assert (tmp_path / 'out/summary.json').exists()
    assert (tmp_path / 'out/audit_results.csv').exists()


def test_csv_missing_columns(tmp_path):
    source = tmp_path / 'bad.csv'
    source.write_text('a,b\n1,2\n', encoding='utf-8')
    with pytest.raises(ValueError):
        audit_csv(source)


def test_xss_escaped(tmp_path):
    write_reports([{'id':'<script>alert(1)</script>', 'expression':'x',
                    'expected':'x','status':'equivalent','details':'ok'}], tmp_path)
    report = (tmp_path/'report.html').read_text()
    assert '&lt;script&gt;' in report
    assert '<script>' not in report
