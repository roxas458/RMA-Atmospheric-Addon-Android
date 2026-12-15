import tempfile
import unittest
from pathlib import Path
import struct
import zipfile
from tools.build_upstream_android import inspect_apk, REQUIRED

def elf(machine=183):
    header = bytearray(20)
    header[:6] = b"\x7fELF\x02\x01"
    struct.pack_into("<H", header, 18, machine)
    return header

class ApkTests(unittest.TestCase):
    def test_arm64_fixture(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "fixture.apk"
            with zipfile.ZipFile(p, "w") as z:
                for lib in REQUIRED:
                    z.writestr("lib/arm64-v8a/" + lib, elf())
            self.assertTrue(inspect_apk(p)["passed"])
    def test_wrong_abi_and_missing_libraries(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "fixture.apk"
            with zipfile.ZipFile(p, "w") as z:
                z.writestr("lib/arm64-v8a/libxrCore.so", elf(62))
                z.writestr("lib/x86_64/libxrCore.so", elf(62))
            report = inspect_apk(p)
            self.assertFalse(report["passed"])
            self.assertTrue(report["invalid_elf"])
            self.assertTrue(report["missing_expected"])
            self.assertEqual(report["other_abis"], ["x86_64"])
