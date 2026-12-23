from abc import ABC, abstractmethod # ABC = Abstract Base Class 


class CLS_GenericManager(ABC):
    """Gemeinsame Basis für Kommunikation, Datenverwaltung und GUI."""

    def __init__(self, on_event):
        self._on_event = on_event

    def mReportEvent(self, eEventType):
        """Meldet ein Ereignis über on_event an den Application Manager."""
        pass

    def mReportError(self):
        """Meldet einen Fehler an den Application Manager."""
        pass

    @abstractmethod
    def mExecuteCommand(self, eCommandType, stData):
        """Führt einen Befehl aus."""
        pass
