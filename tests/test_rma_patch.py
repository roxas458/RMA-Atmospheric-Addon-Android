import unittest
from tools.patch_rma_overlay import EDITS, transform

class PatchTests(unittest.TestCase):
    def test_exact_anchors(self):
        src = "\n".join(old for old, new in EDITS if old != EDITS[5][0])
        src += "\n" + EDITS[5][0]
        patched = transform(src)
        self.assertIn("mergeRmaArchiveAliases", patched)
        self.assertIn("extractRmaMissingAssets", patched)
        self.assertIn("target.createNewFile()", patched)
        self.assertIn("!\"soc\".equals(gameMode)", patched)
        with self.assertRaises(ValueError):
            transform(patched)

    def test_missing_anchor(self):
        with self.assertRaises(ValueError):
            transform("unexpected source")
