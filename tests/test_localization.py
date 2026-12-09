import ast
from pathlib import Path
from string import Formatter
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps"))
from i18n import TEXT, tr


class Catalog(unittest.TestCase):
    def test_both_translations_keep_interpolation_fields(self):
        def fields(text):
            return sorted(field for _, field, _, _ in Formatter().parse(text) if field is not None)

        for source, translations in TEXT.items():
            for lang, translated in zip(("uz_UZ", "ru_RU"), translations, strict=True):
                with self.subTest(source=source, lang=lang):
                    self.assertTrue(translated.strip())
                    self.assertEqual(tr(source, lang), translated)
                    self.assertEqual(fields(source), fields(translated))

    def test_all_literal_app_buttons_and_help_have_translations(self):
        for path in (ROOT / "apps").glob("*/*.py"):
            for node in ast.walk(ast.parse(path.read_text(encoding="utf8"))):
                if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
                    continue
                if node.func.attr in ("button", "confirm", "label") and node.args:
                    value = node.args[0]
                    if isinstance(value, ast.Constant) and value.value:
                        self.assertIn(value.value, TEXT, str(path))
