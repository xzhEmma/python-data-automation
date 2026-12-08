"""CLI entry point: python -m math_qa_auditor examples/equations.csv -o output"""
import argparse
from pathlib import Path

from .core import audit_csv, write_reports


def main() -> None:
    parser = argparse.ArgumentParser(description='Audit mathematical expressions in a CSV file')
    parser.add_argument('input', type=Path, help='CSV containing id, expression, expected')
    parser.add_argument('-o', '--output', type=Path, default=Path('output'))
    args = parser.parse_args()
    try:
        summary = write_reports(audit_csv(args.input), args.output)
    except (OSError, ValueError) as exc:
        parser.exit(2, f'Error: {exc}\n')
    print('Audit complete:', ', '.join(f'{k}={v}' for k, v in summary.items()))
    print(f'Reports saved to {args.output.resolve()}')


if __name__ == '__main__':
    main()
