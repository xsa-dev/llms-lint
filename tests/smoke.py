"""Check a real repository without assuming its documentation is clean."""
import argparse
import json
from pathlib import Path
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo', type=Path)
    root = parser.parse_args().repo.resolve()
    if not root.is_dir():
        parser.error(f'not a directory: {root}')
    binary = Path(__file__).resolve().parents[1] / 'llms-lint'
    result = subprocess.run([binary, '--json', root], stdout=subprocess.PIPE, timeout=180)
    if result.returncode not in (0, 1):
        raise SystemExit(f'llms-lint failed: {result.returncode}')
    report = json.loads(result.stdout.decode())
    summary = report['summary']
    items = report['findings']
    errors = sum(item['severity'] == 'error' for item in items)
    warnings = sum(item['severity'] == 'warn' for item in items)
    if (errors, warnings, errors + warnings, int(errors > 0)) != (
            summary['errors'], summary['warnings'], len(items), result.returncode):
        raise SystemExit('inconsistent counts or exit status')
    print(f"{root}: {report['docs_checked']} docs, {report['files_indexed']} files, "
          f"{report['elapsed_ms']} ms, {summary['est_tokens_total']} est. tokens, "
          f"{errors} errors, {warnings} warnings (exit {result.returncode})")
    for item in items[:10]:
        print(f"{item['file']}:{item['line']} {item['rule']} {item['target']} {item['message']}")


if __name__ == '__main__':
    main()
