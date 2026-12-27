"""
Funktionstests für die Dateiprotokollierung des Frontends
"""

import unittest
from datetime                   import datetime
from pathlib                    import Path
from tempfile                   import TemporaryDirectory
from unittest.mock              import patch
from infrastructure.CLS_Logger  import CLS_Logger


class CLS_LoggerTests(unittest.TestCase):
    """
    Prüft jeden Testfall in einem eigenen temporären Verzeichnis
    """

    def setUp(self):
        clsDirectory = TemporaryDirectory()
        self.addCleanup(clsDirectory.cleanup)
        self.clsFrontend = Path(clsDirectory.name).resolve() / "frontend"
        self.clsLogFile = self.clsFrontend / "logs" / "frontend.log"

    def mRegisterCleanup(self, clsLogger: CLS_Logger):
        # Unter Windows müssen die Dateien vor dem Löschen geschlossen sein.
        for clsHandler in clsLogger._clsLogger.handlers:
            self.addCleanup(clsHandler.close)

    def mCreateLogger(self):
        clsLogger = CLS_Logger(str(self.clsLogFile))
        self.mRegisterCleanup(clsLogger)
        return clsLogger

    def mReadLines(self):
        return self.clsLogFile.read_text(encoding="utf-8").splitlines()

    def testCreateLogFile(self):
        self.assertFalse(self.clsFrontend.exists())
        self.mCreateLogger()
        self.assertTrue(self.clsLogFile.parent.is_dir())
        self.assertTrue(self.clsLogFile.is_file())

    def testStandardLevels(self):
        clsLogger = self.mCreateLogger()
        levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        for level in levels:
            clsLogger.mLog("Test", level, "Meldung")
        self.assertEqual([line.split(" | ")[1] for line in self.mReadLines()], levels)

    def testUnknownLevel(self):
        self.mCreateLogger().mLog("Test", "TRACE", "Meldung")
        self.assertEqual(self.mReadLines()[0].split(" | ")[1], "UNKNOWN")

    def testOriginalLevel(self):
        self.mCreateLogger().mLog("Test", "Trace42", "Meldung")
        self.assertIn("Trace42", self.mReadLines()[0])

    def testLogFormat(self):
        clsLogger = self.mCreateLogger()
        clsStart = datetime.now().replace(microsecond=0)
        clsLogger.mLog("GUI", "INFO", "Anzeige aktualisiert")
        clsEnd = datetime.now()
        line, = self.mReadLines()
        self.assertRegex(
            line,
            r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} \| INFO \| GUI \| Anzeige aktualisiert$",
        )
        clsTimestamp = datetime.strptime(line[:19], "%Y-%m-%d %H:%M:%S")
        self.assertLessEqual(clsStart, clsTimestamp)
        self.assertLessEqual(clsTimestamp, clsEnd)

    def testReinitialization(self):
        self.mCreateLogger().mLog("Test", "INFO", "Erster Eintrag")
        original = self.mReadLines()
        self.assertEqual(len(original), 1)
        self.assertIn("Erster Eintrag", original[0])
        self.mCreateLogger().mLog("Test", "INFO", "Zweiter Eintrag")
        lines = self.mReadLines()
        self.assertEqual(lines[:-1], original)
        self.assertIn("Zweiter Eintrag", lines[-1])

    def testApplicationManager(self):
        from application import CLS_ApplicationManager as application

        # Der Manager berechnet den Logpfad relativ zu seiner Moduldatei.
        clsModuleFile = self.clsFrontend / "application" / "CLS_ApplicationManager.py"
        with patch.object(application, "__file__", str(clsModuleFile)):
            clsManager = application.CLS_ApplicationManager()
        self.assertIsInstance(clsManager._clsLogger, CLS_Logger)
        self.mRegisterCleanup(clsManager._clsLogger)
        clsManager._clsLogger.mLog("Application", "INFO", "Start")
        self.assertTrue(self.mReadLines()[-1].endswith(" | INFO | Application | Start"))