from core.CLS_GenericManager                    import CLS_GenericManager
from domain.DUT.ENUM.E_CommandType              import E_CommandType
from domain.DUT.STRUCT                          import ST_Command
from infrastructure.CLS_Logger                  import CLS_Logger

""" 
Validiert, verarbeitet und speichert Wetterdaten für die GUI
 """
class CLS_DataManager(CLS_GenericManager):

    def __init__(self, on_event, clsLogger: CLS_Logger):
        super().__init__(on_event, clsLogger)

#######################################################################
# Führt einen Befehl aus
    def mExecuteCommand(self, stCommand: ST_Command) -> None: # ST_Command : eCommandType and stData
        match stCommand.eCommandType:
            case E_CommandType.INITIALIZE:
                pass #self.mCreateDashboard()
            case _:
                self._clsLogger.mLog("Unbekannter Befehl: {}".format(stCommand.command_type))
