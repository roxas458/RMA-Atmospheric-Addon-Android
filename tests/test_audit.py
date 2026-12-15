import tempfile
import unittest
from pathlib import Path
import struct
from tools.audit_rma import audit

class InventoryTests(unittest.TestCase):
    def test_inventory(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            for name in ("gamedata.db0", "gamedata/scripts/test.script", "gamedata/shaders/r2/test.ps", "fsgame.ltx"):
                p = root / name
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(b"fixture")
            exe = root / "bin" / "test.dll"
            exe.parent.mkdir()
            pe = bytearray(70)
            pe[:2] = b"MZ"
            struct.pack_into("<I", pe, 60, 64)
            pe[64:68] = b"PE\0\0"
            struct.pack_into("<H", pe, 68, 0x14c)
            exe.write_bytes(pe)
            r = audit(root)
            self.assertEqual(r["file_count"], 5)
            self.assertEqual(r["archives"], ["gamedata.db0"])
            self.assertEqual(r["windows_binaries"][0]["machine"], "x86")
            self.assertEqual(len(r["lua_scripts"]), 1)
            self.assertEqual(len(r["shaders"]), 1)
    def test_missing_archives(self):
        with tempfile.TemporaryDirectory() as td:
            r = audit(Path(td))
            self.assertEqual(r["archives"], [])
            self.assertTrue(r["warnings"])

if __name__ == "__main__":
    unittest.main()
