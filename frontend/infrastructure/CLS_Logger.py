import logging
from   pathlib import Path

"""
Verwaltet die Dateiprotokollierung für das Wetterdashboard
"""
class CLS_Logger:

    def __init__(self, log_file_path: str):
        """
        Legt fehlende Verzeichnisse und die Logdatei am vollständigen Pfad an
        Vorhandene Logeinträge bleiben erhalten
        """
        clsLogFile      = Path(log_file_path)
        clsLogFile.parent.mkdir(parents=True, exist_ok=True)

        self._clsLogger = logging.Logger(__name__)
        self._clsLogger.addHandler(
                                    logging.FileHandler(clsLogFile, mode="a", encoding="utf-8")
                                    )
