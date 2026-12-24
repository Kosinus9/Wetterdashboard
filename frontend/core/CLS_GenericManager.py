from abc                            import ABC, abstractmethod # ABC = Abstract Base Class 
from domain.DUT.ENUM.E_EventType    import E_EventType
from domain.DUT.STRUCT.ST_Command   import ST_Command
from domain.DUT.STRUCT.ST_Error     import ST_Error
from domain.DUT.STRUCT.ST_Event     import ST_Event
from infrastructure.CLS_Logger      import CLS_Logger

""" 
Gemeinsame Basis für Kommunikation, Datenverwaltung und GUI 
"""
class CLS_GenericManager(ABC): 

    def __init__(self, on_event, clsLogger: CLS_Logger):
        self._on_event  = on_event
        self._clsLogger = clsLogger

#######################################################################
# Leitet das Ereignis unverändert an den Application Manager weiter
    def mReportEvent(self, stEvent: ST_Event) -> None:
        self._on_event(stEvent)

#######################################################################
# Meldet den Fehler als Ereignis mit seiner ursprünglichen Quelle

    def mReportError(self, stError: ST_Error) -> None:
        stEvent = ST_Event(
                            eSource     = stError.eSource,
                            eEventType  = E_EventType.ERROR_OCCURRED,
                            data        = stError
                            )
        
        self.mReportEvent(stEvent)

#######################################################################
# Führt einen Befehl aus
    @abstractmethod
    def mExecuteCommand(self, stCommand: ST_Command) -> None:
        pass
