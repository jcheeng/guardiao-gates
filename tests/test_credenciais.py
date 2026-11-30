"""Proteções do armazenamento local; todos os valores usados são fictícios."""
from pathlib import Path
import os
import stat
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from guardiao_gate.credenciais import NAMES, load_credentials, save_credentials


class CredentialsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)/'.env.local'
        self.values = {name: f'ficticio-{name}' for name in NAMES}

    def test_private_roundtrip(self):
        save_credentials(self.path, self.values)
        self.assertEqual(stat.S_IMODE(self.path.stat().st_mode), 0o600)
        self.assertEqual(load_credentials(self.path, {}), self.values)

    def test_environment_precedence(self):
        save_credentials(self.path, self.values)
        self.assertEqual(load_credentials(self.path, {'OPENAI_API_KEY': 'ficticio-ambiente'})['OPENAI_API_KEY'], 'ficticio-ambiente')

    def test_absence_is_not_access(self):
        self.assertEqual(load_credentials(self.path, {}), {})

    def test_never_overwrite_or_follow_symlink(self):
        save_credentials(self.path, self.values)
        before = self.path.read_bytes()
        with self.assertRaises(FileExistsError):
            save_credentials(self.path, self.values)
        link = self.path.with_name('link')
        link.symlink_to(self.path)
        with self.assertRaises(FileExistsError):
            save_credentials(link, self.values)
        with self.assertRaises(ValueError):
            load_credentials(link, {})
        self.assertEqual(self.path.read_bytes(), before)

    def test_reject_open_permissions(self):
        save_credentials(self.path, self.values)
        os.chmod(self.path, 0o644)
        with self.assertRaises(ValueError):
            load_credentials(self.path, {})

    def test_reject_injection_duplicates_unknown_variables(self):
        for text in ['OPENAI_API_KEY=x\nOPENAI_API_KEY=y\n', 'export OPENAI_API_KEY=x',
                     'OTHER_SECRET=x', 'OPENAI_API_KEY=two words', 'OPENAI_API_KEY=']:
            with self.subTest(text=text):
                self.path.write_text(text)
                os.chmod(self.path, 0o600)
                with self.assertRaises(ValueError):
                    load_credentials(self.path, {})

    def test_invalid_save_does_not_create_file(self):
        for value in ['', 'foo\nbar', 'foo bar']:
            with self.assertRaises(ValueError):
                save_credentials(self.path, {**self.values, 'OPENAI_API_KEY': value})
            self.assertFalse(self.path.exists())


if __name__ == '__main__':
    unittest.main()
