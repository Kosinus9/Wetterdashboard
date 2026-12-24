from core.CLS_GenericManager        import CLS_GenericManager
from domain.DUT.STRUCT.ST_Command   import ST_Command
from infrastructure.CLS_Logger      import CLS_Logger

""" 
Prüft den HTTP-Status und gibt Rohdaten unverändert an den Data Manager weiter 
"""
class CLS_CommunicationManager(CLS_GenericManager):

    def __init__(self, on_event, clsLogger: CLS_Logger):
        super().__init__(on_event, clsLogger)

#######################################################################
# Führt einen Befehl aus
    def mExecuteCommand(self, stCommand: ST_Command): # ST_Command : eCommandType and stData  
        pass
