"""I file copiati dal sito non sono stati toccati a mano: la loro impronta e' quella scritta in SOURCE.

Se questo test fallisce, qualcuno ha cambiato un file copiato. Le correzioni si fanno nel sito e
si riportano qui con tools/importa_dal_sito.sh. Uso: python3 -m unittest tests/test_source.py
"""
import hashlib
import os
import re
import unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')


class SourceTest(unittest.TestCase):
    def test_copied_files_match_source(self):
        with open(os.path.join(ROOT, 'SOURCE'), encoding='utf-8') as fh:
            text = fh.read()
        self.assertRegex(text, r'(?m)^commit [0-9a-f]{40}$')
        entries = re.findall(r'(?m)^([0-9a-f]{64})  (\S+) <- (\S+)$', text)
        self.assertGreaterEqual(len(entries), 10)
        for digest, here, _ in entries:
            with self.subTest(file=here):
                with open(os.path.join(ROOT, here), 'rb') as fh:
                    self.assertEqual(hashlib.sha256(fh.read()).hexdigest(), digest)


if __name__ == '__main__':
    unittest.main()
