"""Größengrenzen, Archivierung und gleichzeitiges Schreiben in temporäre Dateien."""

import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from infrastructure.CLS_Logger import CLS_Logger


class CLS_LoggerRotationTests(unittest.TestCase):
    def setUp(self):
        clsDirectory = tempfile.TemporaryDirectory()
        self.addCleanup(clsDirectory.cleanup)
        self.clsPath = Path(clsDirectory.name) / "frontend.log"
        self.clsLogger = CLS_Logger(str(self.clsPath))
        self.addCleanup(self.clsLogger._clsHandler.close)
        clsClock = self.enterContext(patch("infrastructure.CLS_Logger.datetime"))
        clsClock.now.return_value = datetime(2026, 1, 2, 12, 30, 45)
        self.clsArchive = self.clsPath.with_name("frontend_2026-01-02-12-30-45.log")

    def mWrite(self, message):
        self.clsLogger.mLog("Test", "INFO", message)

    def test_standardgrenze_fuenf_mib(self):
        self.assertEqual(self.clsLogger._MAX_BYTES, 5 * 1024 * 1024)

    def test_exakt_an_grenze_keine_rotation(self):
        self.mWrite("München")
        self.clsLogger._MAX_BYTES = 2 * self.clsPath.stat().st_size
        self.mWrite("München")
        self.assertEqual(self.clsPath.stat().st_size, self.clsLogger._MAX_BYTES)
        self.assertFalse(self.clsArchive.exists())

    def test_ein_byte_ueber_grenze_archiviert_vor_schreiben(self):
        self.mWrite("München")
        original = self.clsPath.read_bytes()
        self.clsLogger._MAX_BYTES = 2 * len(original) - 1
        self.mWrite("München")
        self.assertEqual(self.clsArchive.read_bytes(), original)
        self.assertEqual(len(self.clsPath.read_bytes()), len(original))
        self.assertIn("München", self.clsPath.read_text(encoding="utf-8"))

    def test_uebergrosser_eintrag_bleibt_ungeteilt(self):
        self.clsLogger._MAX_BYTES = 10
        message = "Schnee ☃" * 100
        self.mWrite(message)
        self.assertFalse(self.clsArchive.exists())
        self.assertTrue(self.clsPath.read_text(encoding="utf-8").rstrip().endswith(message))
        self.mWrite("Weiter")
        self.assertIn(message, self.clsArchive.read_text(encoding="utf-8"))
        self.assertIn("Weiter", self.clsPath.read_text(encoding="utf-8"))

    def test_mehrfache_rotation_in_derselben_sekunde(self):
        self.clsLogger._MAX_BYTES = 1
        for message in ("eins", "zwei", "drei", "vier"):
            self.mWrite(message)
        for suffix, message in (("", "eins"), ("_1", "zwei"), ("_2", "drei")):
            clsFile = self.clsArchive.with_stem(self.clsArchive.stem + suffix)
            self.assertTrue(clsFile.read_text(encoding="utf-8").rstrip().endswith(message))
        self.assertTrue(self.clsPath.read_text(encoding="utf-8").rstrip().endswith("vier"))

    def test_parallele_rotation_ohne_verlust_oder_duplikate(self):
        self.clsLogger._MAX_BYTES = 150
        messages = [f"Eintrag {index}" for index in range(32)]
        with ThreadPoolExecutor(max_workers=4) as clsPool:
            list(clsPool.map(self.mWrite, messages))

        files = list(self.clsPath.parent.glob("*.log"))
        self.assertGreater(len(files), 1)
        actual = []
        for clsFile in files:
            self.assertLessEqual(clsFile.stat().st_size, self.clsLogger._MAX_BYTES)
            actual.extend(line.split(" | ")[3] for line in clsFile.read_text(encoding="utf-8").splitlines())
        self.assertCountEqual(actual, messages)
