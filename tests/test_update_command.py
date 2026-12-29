"""Run the update entry point against real temporary Git repositories."""
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'update.sh'


class UpdateCommand(unittest.TestCase):
    def git(self, *args, cwd=None):
        return subprocess.check_output(['git', *args], cwd=cwd or self.author,
                                       stderr=subprocess.PIPE, text=True).strip()

    def setUp(self):
        self.temporary = TemporaryDirectory(prefix='erpnext-update-command-')
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.author = self.root / 'author'
        self.checkout = self.root / 'server checkout'
        self.remote = self.root / 'remote.git'
        self.trace = self.root / 'trace'
        self.git('init', '--bare', '--initial-branch=main', str(self.remote), cwd=self.root)
        self.git('init', '--initial-branch=main', str(self.author), cwd=self.root)
        self.identity(self.author)
        scripts = self.author / 'scripts'
        scripts.mkdir()
        shutil.copy2(SCRIPT, scripts / 'update.sh')
        (self.author / '.gitignore').write_text('deploy/.env\ndata/\n')
        (self.author / 'README').write_text('Original checkout\n')
        (scripts / 'update-runtime.py').write_text(
            'import json, os, pathlib, sys\n'
            'with open(os.environ["UPDATE_COMMAND_TRACE"], "a") as stream:\n'
            ' stream.write(json.dumps(["runtime", str(pathlib.Path.cwd()), *sys.argv[1:]])+"\\n")\n')
        self.builder('old-image')
        self.publish('Initial deployment')
        self.git('clone', str(self.remote), str(self.checkout), cwd=self.root)
        self.identity(self.checkout)
        (self.checkout / 'deploy').mkdir()
        (self.checkout / 'deploy/.env').write_text('PRIVATE_TEST_CONFIGURATION=preserved\n')
        (self.checkout / 'data').mkdir()
        (self.checkout / 'data/sentinel').write_bytes(b'Existing accounting data')

    def identity(self, directory):
        self.git('config', 'user.name', 'ERPNext Norway contributors', cwd=directory)
        self.git('config', 'user.email', 'contributors@example.invalid', cwd=directory)

    def builder(self, image, fail=False):
        (self.author / 'scripts/build-app-image.sh').write_text(
            '#!/usr/bin/env bash\nset -euo pipefail\n'
            'printf \'["build"]\\n\' >> "$UPDATE_COMMAND_TRACE"\n'
            + ('exit 17\n' if fail else 'printf \'%s\\n\' "' + image + '"\n'))

    def publish(self, message):
        self.git('add', '.')
        self.git('commit', '-m', message)
        if not self.git('remote'):
            self.git('remote', 'add', 'origin', str(self.remote))
        self.git('push', 'origin', 'main')

    def run_update(self):
        result = subprocess.run([str(self.checkout / 'scripts/update.sh')], cwd=self.root,
            env={**os.environ, 'UPDATE_COMMAND_TRACE': str(self.trace)},
            capture_output=True, text=True)
        self.assertEqual((self.checkout / 'deploy/.env').read_text(),
                         'PRIVATE_TEST_CONFIGURATION=preserved\n')
        self.assertEqual((self.checkout / 'data/sentinel').read_bytes(), b'Existing accounting data')
        return result

    def test_fetches_current_main_and_uses_updated_builder_from_any_directory(self):
        self.git('switch', '-c', 'staging', cwd=self.checkout)
        self.builder('current-image')
        entry = self.author / 'scripts/update.sh'
        entry.write_text(entry.read_text().replace('# Update the existing deployment',
            '# Updated entry point\n' + '# New header\n' * 1000 + '# Update the existing deployment'))
        self.publish('Current main image')
        result = self.run_update()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.git('branch', '--show-current', cwd=self.checkout), 'main')
        self.assertEqual(self.git('rev-parse', 'HEAD', cwd=self.checkout), self.git('rev-parse', 'main'))
        self.assertEqual([json.loads(line) for line in self.trace.read_text().splitlines()],
            [['build'], ['runtime', str(self.checkout), '--image', 'current-image']])

    def test_local_changes_stop_before_build_or_runtime(self):
        (self.checkout / 'README').write_text('Local work must remain\n')
        result = self.run_update()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Lokale endringer', result.stderr)
        self.assertFalse(self.trace.exists())
        self.assertEqual((self.checkout / 'README').read_text(), 'Local work must remain\n')

    def test_diverged_main_is_not_merged_or_reset(self):
        (self.checkout / 'README').write_text('Local commit\n')
        self.git('add', 'README', cwd=self.checkout)
        self.git('commit', '-m', 'Local commit', cwd=self.checkout)
        previous = self.git('rev-parse', 'HEAD', cwd=self.checkout)
        (self.author / 'README').write_text('Upstream change\n')
        self.publish('Different upstream commit')
        result = self.run_update()
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.trace.exists())
        self.assertEqual(self.git('rev-parse', 'HEAD', cwd=self.checkout), previous)
        self.assertEqual((self.checkout / 'README').read_text(), 'Local commit\n')

    def test_build_failure_does_not_start_runtime_update(self):
        self.builder('unused', fail=True)
        self.publish('Build failure')
        result = self.run_update()
        self.assertEqual(result.returncode, 17)
        self.assertEqual(self.trace.read_text().splitlines(), ['["build"]'])
