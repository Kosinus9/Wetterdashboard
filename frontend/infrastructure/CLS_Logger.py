import logging
import os
from datetime       import datetime
from threading      import Lock
from pathlib        import Path

"""
Verwaltet die Dateiprotokollierung für das Wetterdashboard
"""
class CLS_Logger:

    _MAX_BYTES            = 5 * 1024 * 1024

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
        self._clsHandler   = clsHandler
        self._clsWriteLock = Lock()

#######################################################################
# Protokolliert eine Nachricht mit dem angegebenen Schweregrad und der Quelle
    def mLog(self, source: str, level: str, message: str) -> None:
    
        levels = {
                    "DEBUG":      logging.DEBUG,  "INFO":     logging.INFO,
                    "WARNING":    logging.WARNING,"ERROR":    logging.ERROR, 
                    "CRITICAL":   logging.CRITICAL,
                 }
        
        display_level     = str(level)
        log_level         = levels.get(display_level)

        if log_level is None:
            log_level     = logging.WARNING         # Gibt unbekannte Level als Warnung weiter
            display_level = "UNKNOWN"
            message       = f"[Level: {level}] {message}"

        clsRecord = self._clsLogger.makeRecord(
                                                self._clsLogger.name, log_level, 
                                                __file__, 0, message, (), None,
                                                extra={"display_level": display_level, "source": source}
                                              )

        # Größenprüfung, Archivierung und Schreiben gehören zu einem Vorgang.
        with self._clsWriteLock:
            clsHandler    = self._clsHandler
            clsLogFile    = Path(clsHandler.baseFilename)
            entry         = clsHandler.format(clsRecord) + clsHandler.terminator
            entry_size    = len(entry.replace("\n", os.linesep).encode("utf-8"))
            file_size     = clsLogFile.stat().st_size

            # Ein übergroßer Eintrag darf allein in einer leeren Datei stehen.
            if file_size and file_size + entry_size > self._MAX_BYTES:
                self._mRotateLog(clsLogFile)

            self._clsLogger.handle(clsRecord)

#######################################################################
# Archiviert die aktive Logdatei, ohne bestehende Archive zu überschreiben
    def _mRotateLog(self, clsLogFile: Path) -> None:
        
        timestamp         = datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
        archive_stem      = f"{clsLogFile.stem}_{timestamp}"
        counter           = 0

        # Windows erfordert vor dem Umbenennen einen geschlossenen Dateihandler
        clsHandler        = self._clsHandler
        clsHandler.close()

        while True:
            suffix        = f"_{counter}" if counter else ""
            clsArchive    = clsLogFile.with_name(f"{archive_stem}{suffix}{clsLogFile.suffix}")
            try:
                if os.name == "nt":
                    clsLogFile.rename(clsArchive)
                else:
                    # Unter POSIX könnte rename ein bestehendes Archiv überschreiben    
                    clsArchive.hardlink_to(clsLogFile)
                    clsLogFile.unlink()
                break
            except FileExistsError:
                counter   += 1

        # Im Anhängemodus öffnet der Handler die aktive Datei beim Schreiben neu
