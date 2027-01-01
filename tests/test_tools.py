import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "analyzer"))
from ctscan import inspect
from ctdiff import compare

class ToolTests(unittest.TestCase):
    def test_scan_macho_magic_and_keyword(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "CoreTrust"
            p.write_bytes(bytes.fromhex("cffaedfe") + b" CoreTrust CMS certificate ")
            result = inspect(p)
            self.assertEqual(result["format_guess"], "Mach-O 64-bit little-endian")
            self.assertTrue(result["sha256"])
            self.assertTrue(result["keyword_hits"])

    def test_diff_strings(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / "a", Path(d) / "b"
            a.write_bytes(b"alpha-string")
            b.write_bytes(b"beta-string")
            result = compare(a, b)
            self.assertFalse(result["identical"])
            self.assertIn("beta-string", result["strings_added"])
            self.assertIn("alpha-string", result["strings_removed"])

if __name__ == "__main__":
    unittest.main()
