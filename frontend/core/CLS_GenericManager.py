from abc                            import ABC, abstractmethod # ABC = Abstract Base Class 
from domain.DUT.ENUM.E_EventType    import E_EventType
from domain.DUT.STRUCT.ST_Command   import ST_Command
from domain.DUT.STRUCT.ST_Error     import ST_Error
from domain.DUT.STRUCT.ST_Event     import ST_Event


class CLS_GenericManager(ABC):
    """Gemeinsame Basis für Kommunikation, Datenverwaltung und GUI."""

    def __init__(self, on_event):
        self._on_event = on_event

    def mReportEvent(self, stEvent: ST_Event) -> None:
        """Leitet das Ereignis unverändert an den Application Manager weiter."""
        self._on_event(stEvent)

    def mReportError(self, stError: ST_Error) -> None:
        """Meldet den Fehler als Ereignis mit seiner ursprünglichen Quelle."""
        stEvent = ST_Event(
                            eSource     = stError.eSource,
                            eEventType  = E_EventType.ERROR_OCCURRED,
                            data        = stError
                            )

        self.mReportEvent(stEvent)

    @abstractmethod
    def mExecuteCommand(self, stCommand: ST_Command) -> None:
        """Führt einen Befehl aus."""
        pass
