from abc                                                    import ABC, abstractmethod # ABC = Abstract Base Class 
from domain.DUT.STRUCT.ST_Command                           import ST_Command
from domain.DUT.STRUCT.ST_Error                             import ST_Error
from domain.DUT.STRUCT.ST_Event                             import ST_Event
from infrastructure.CLS_Logger                              import CLS_Logger
from domain.DUT.ENUM.E_GUIEventType                         import E_GUIEventType
from domain.DUT.ENUM.E_DataEventType                        import E_DataEventType
from domain.DUT.ENUM.E_CommunicationEventType               import E_CommunicationEventType
from domain.DUT.ENUM.E_Source                               import E_Source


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
        match stError.eSource:
            case E_Source.DATA_MANAGER:
                eEventType = E_DataEventType.ERROR_OCCURRED

            case E_Source.GUI_MANAGER:
                eEventType = E_GUIEventType.ERROR_OCCURRED

            case E_Source.COMMUNICATION_MANAGER:
                eEventType = E_CommunicationEventType.ERROR_OCCURRED

            case _:
                self._clsLogger.mLog(source  = "CLS_GenericManager.mReportError", level = "ERROR",
                                     message = f"Unbekannte Fehlerquelle: {stError.eSource}")
                return
            
        stEvent = ST_Event(eSource = stError.eSource, eEventType = eEventType, data = stError)
        self.mReportEvent(stEvent)
        

#######################################################################
# Führt einen Befehl aus
    @abstractmethod
    def mExecuteCommand(self, stCommand: ST_Command) -> None:
        pass
