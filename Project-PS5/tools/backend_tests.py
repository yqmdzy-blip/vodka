"""Backend tests using only temporary fixtures. Run from the repository root."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, "src")
import vodka as v

class BackendTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        backend = patch.multiple(v, R=self.root, cfg=self.root / "launcher-config.json",
                                 D=self.root / "profile", running=lambda name: False)
        backend.start()
        self.addCleanup(backend.stop)
        config = {"paths": {"dataDir": str(self.root)}, "launch": {"unknown": 7}}
        v.put(v.cfg, json.dumps(config).encode())
        self.ini = self.root / "7952987A/settings.ini"
        v.put(self.ini, b"[picture]\r\ncustom = local\r\n")

    def test_roundtrip(self):
        changes = dict(hdr_brightness="55", hdr_black_level="45", hdr_peak_brightness="1000",
                       hdr_paper_white="203", perf_alerts="always")
        result = v.save(dict(rev=v.state()[3]["rev"], changes=changes))
        self.assertTrue(all(result["v"][k] == x for k,x in changes.items()))
        self.assertIn(b"custom = local", self.ini.read_bytes())
        self.assertEqual(v.read(v.cfg)["launch"]["unknown"], 7)

    def test_conflict(self):
        rev = v.state()[3]["rev"]
        self.ini.write_bytes(b"[picture]\n")
        with self.assertRaises(ValueError):
            v.save(dict(rev=rev, changes={"perf_alerts": "off"}))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            v.save(dict(rev=v.state()[3]["rev"], changes={"hdr_brightness": "200"}))

    def test_schema(self):
        self.assertEqual(len(v.schema),117)
        for key in v.schema:
            self.assertEqual(sum(keys.count(key) for _,keys in v.groups),1)
        for path in (v.A/"Assets/Localization").glob("*.json"):
            self.assertFalse(set(v.labels)-set(v.read(path)), path.name)

if __name__ == "__main__":
    unittest.main()
