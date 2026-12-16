import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, "src")
import vodka_update as u

class Updates(unittest.TestCase):
    def test_numeric(self):
        self.assertGreater(u.number("0.10.0"),u.number("0.9.9"))
        with self.assertRaises(ValueError):
            u.number("0.10.0-beta")

    def test_bad_download(self):
        sums = ("a"*64 + "  vodka-win64.zip\n").encode()
        with patch.object(u,"fetch",side_effect=[sums,b"bad"]):
            with self.assertRaises(ValueError):
                u.download(("0.7.6","a"*64,3),lambda _x:None)

    def test_not_downgrade(self):
        with self.assertRaises(ValueError):
            u.apply(Path("."),b"",("0.7.5","",0),"0.7.6")
