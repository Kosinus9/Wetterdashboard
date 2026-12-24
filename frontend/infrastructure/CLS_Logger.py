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
        clsLogFile        = Path(log_file_path)
        clsLogFile.parent.mkdir(parents=True, exist_ok=True)

        self._clsLogger   = logging.Logger(__name__, level=logging.DEBUG)
        clsHandler        = logging.FileHandler(clsLogFile, mode="a", encoding="utf-8")
        clsHandler.setFormatter(logging.Formatter(
                                                "%(asctime)s | %(display_level)s | %(source)s | %(message)s",
                                                datefmt="%Y-%m-%d %H:%M:%S"
                                                ))
        self._clsLogger.addHandler(clsHandler)

#######################################################################
# Protokolliert eine Nachricht mit dem angegebenen Schweregrad und der Quelle
    def mLog(self, source: str, level: str, message: str) -> None:
    
        levels = {
                    "DEBUG":      logging.DEBUG,
                    "INFO":       logging.INFO,
                    "WARNING":    logging.WARNING,
                    "ERROR":      logging.ERROR,
                    "CRITICAL":   logging.CRITICAL,
                }
        
        display_level     = str(level)
        log_level         = levels.get(display_level)

        if log_level is None:
            log_level      = logging.WARNING         # Gibt unbekannte Level als Warnung weiter
            display_level  = "UNKNOWN"
            message        = f"[Level: {level}] {message}"

        self._clsLogger.log(
                             log_level, message, 
                             extra={"display_level": display_level, "source": source}
                            )
