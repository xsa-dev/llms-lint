"""Run with python3 tests/integration.py after blood build -o llms-lint."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

TESTS = Path(__file__).resolve().parent
BINARY = TESTS.parent / 'llms-lint'


class Integration(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / 'repo'
        self.root.mkdir()

    def fixture(self, name):
        for template in (TESTS / name).glob('*.in'):
            (self.root / template.stem).write_bytes(template.read_bytes())

    def invoke(self, status, *args, **env):
        result = subprocess.run([BINARY, *args], cwd=self.root, timeout=15,
                                env={**os.environ, **env}, capture_output=True)
        self.assertEqual(result.returncode, status, result)
        if status == 2:
            self.assertTrue(result.stderr.strip(), result)
        self.assertNotIn(b'\x1b', result.stdout)
        return result.stdout.decode()

    def report(self, status, *args, **env):
        data = json.loads(self.invoke(status, '--json', *args, **env))
        self.assertTrue({'version', 'root', 'docs_checked', 'files_indexed',
                         'elapsed_ms', 'summary', 'findings'} <= data.keys())
        findings = data['findings']
        for item in findings:
            self.assertTrue({'file', 'line', 'rule', 'severity', 'target', 'message'} <= item.keys())
            self.assertIn(item['severity'], ('error', 'warn'))
        for key, severity in [('errors', 'error'), ('warnings', 'warn')]:
            self.assertEqual(data['summary'][key], sum(f['severity'] == severity for f in findings))
        return data

    def test_clean(self):
        self.fixture('good')
        data = self.report(0, '--strict')
        self.assertEqual(data['findings'], [])
        self.assertEqual(data['docs_checked'], 1)
        self.assertEqual(data['files_indexed'], 3)

    def test_broken(self):
        self.fixture('broken')
        items = self.report(1, self.root)['findings']
        self.assertEqual([(i['file'], i['line'], i['rule'], i['severity']) for i in items], [
            ('AGENTS.md', 3, 'bloat', 'warn'), ('AGENTS.md', 5, 'dup', 'warn'),
            ('README.md', 5, 'dead-path', 'error'), ('README.md', 8, 'dead-flag', 'error'),
            ('README.md', 10, 'dead-symbol', 'error')])
        self.assertEqual(items[2]['target'], 'old.md')
        self.assertEqual(items[3]['target'], '--old')
        for text in (self.invoke(1, '--no-color'), self.invoke(1, NO_COLOR='1')):
            self.assertIn('est. tokens', text)
            for item in items:
                self.assertIn(item['rule'], text)

    def test_templates_and_dedup(self):
        self.fixture('good')
        (self.root / 'README.md').write_text(
            '[a](#here) [b](https://example.org/a) [c](mailto:a@example.org)\n'
            '`atlas --help` `.md` `~/tmp/file.md` `$HOME/a.md` `src/…/a.md` `<path>/a`\n'
            '[a](gone.md) `gone.md` `other.md`\n')
        items = self.report(1)['findings']
        self.assertEqual([(i['line'], i['target']) for i in items],
                         [(3, 'gone.md'), (3, 'other.md')])

    def test_budget(self):
        (self.root / 'README.md').write_bytes(b'x' * 203)
        args = ('--max-tokens',)
        (self.root / 'llms.txt').write_bytes(b'y' * 203)
        self.assertEqual(self.report(0, *args, '100')['findings'], [])
        for status, extra in [(0, []), (1, ['--strict'])]:
            data = self.report(status, *args, '99', *extra)
            self.assertEqual(data['summary']['est_tokens_total'], 100)
            item, = data['findings']
            self.assertEqual((item['file'], item['line'], item['rule'], item['severity']),
                             ('.', None, 'bloat', 'warn'))

    def test_input_errors(self):
        for args in [('--max-tokens', '-1'), ('--dup-threshold', 'bad'),
                     ('--dup-threshold', '1.1'), ('--bin', 'bad'), ('missing',)]:
            with self.subTest(args=args):
                self.invoke(2, *args)

    def test_docs_validation(self):
        (self.root / 'README.md').write_text('[missing](gone.md)')
        for value in ('--strict', '-x', ',', ' , ', 'README.md,', ',README.md',
                      'README.md, ,notes.md', 'README.md, --strict'):
            with self.subTest(value=value):
                self.assertEqual(self.invoke(2, '--json', '--docs', value), '')
        self.assertEqual(self.report(1, '--docs', ' README.md , notes.md ')['docs_checked'], 1)
        self.assertEqual(self.report(0, '--docs', 'notes/*.md')['docs_checked'], 0)

    def test_selection(self):
        self.fixture('good')
        for folder in ('.git', 'node_modules', 'target', 'dist', 'build', '.venv', 'notes'):
            path = self.root / folder
            path.mkdir()
            (path / 'AGENTS.md').write_text('[bad](gone.md)')
        path = self.root / 'notes'
        (path / '.gitignore').write_text('AGENTS.md\n')
        (path / 'guide.md').write_text('Guide')
        (self.root / 'AGENTS.md').write_text('Root')
        self.assertEqual(self.report(0)['docs_checked'], 2)
        self.assertEqual(self.report(0, '--docs', 'notes/*.md,notes/guide.md')['docs_checked'], 1)

    def test_json_damage(self):
        (self.root / 'AGENTS.md').write_bytes(b'\xff `open')
        (self.root / 'README.md').write_text('[bad](a"b.md)')
        item, = self.report(1)['findings']
        self.assertEqual(item['target'], 'a"b.md')

    def test_help_is_opt_in_and_scoped(self):
        self.fixture('good')
        (self.root / 'README.md').write_text('```sh\nalpha sync --extra --fast\nbeta --extra --fast\n```\n')
        marker = self.root.parent / 'calls'
        env = dict(PATH=f'{marker.parent}:{os.environ["PATH"]}', CALLS=str(marker))
        for name, help_text in [('alpha', 'sync --extra'), ('beta', 'fetch')]:
            exe = marker.parent / name
            exe.write_text('#!/bin/sh\n' + f'echo "{name} $*" >> "$CALLS"\n' +
                           '[ "$#" = 1 ] && [ "$1" = --help ] || exit 3\n' +
                           f'echo "{help_text}"\n')
            exe.chmod(0o755)
        self.assertEqual(self.report(0, **env)['findings'], [])
        self.assertFalse(marker.exists())
        args = ('--bin', f'alpha={marker.parent}/alpha', '--bin', f'beta={exe}')
        item, = self.report(1, *args, **env)['findings']
        self.assertEqual((item['line'], item['target']), (3, '--extra'))
        self.assertCountEqual(marker.read_text().splitlines(), ['alpha --help', 'beta --help'])
        exe.write_text('#!/bin/sh\nexit 7\n')
        self.invoke(2, '--bin', f'beta={exe}')
        self.invoke(2, '--bin', f'beta={exe}.absent')


if __name__ == '__main__':
    unittest.main()
