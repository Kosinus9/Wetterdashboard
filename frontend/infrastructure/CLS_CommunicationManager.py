from core.CLS_GenericManager                            import CLS_GenericManager
from infrastructure.CLS_Logger                          import CLS_Logger
from domain.DUT.STRUCT.ST_Command                       import ST_Command
from domain.DUT.ENUM.E_CommunicationCommandType         import E_CommunicationCommandType
from domain.DUT.ENUM.E_GUIEventType                     import E_GUIEventType


""" 
Prüft den HTTP-Status und gibt Rohdaten unverändert an den Data Manager weiter 
"""
class CLS_CommunicationManager(CLS_GenericManager):

    def __init__(self, on_event, clsLogger: CLS_Logger):
        super().__init__(on_event, clsLogger)

#######################################################################
# Führt einen Befehl aus
    def mExecuteCommand(self, stCommand: ST_Command) -> None: # ST_Command : eCommandType and stData
        match stCommand.eCommandType:
            case E_CommunicationCommandType.INITIALIZE:
                pass #self.mCreateDashboard()
            
            case _:
                self._clsLogger.mLog(source  = "CLS_CommunicationManager.mExecuteCommand",level = "ERROR",
                                     message = f"Unbekannter Befehl: {stCommand.eCommandType}")
