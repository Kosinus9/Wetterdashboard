from core.CLS_GenericManager    import CLS_GenericManager
from domain.DUT.STRUCT          import ST_Command

""" 
Validiert, verarbeitet und speichert Wetterdaten für die GUI
 """
class CLS_DataManager(CLS_GenericManager):

    def __init__(self, on_event):
        super().__init__(on_event)

#######################################################################
# Führt einen Befehl aus
    def mExecuteCommand(self, stCommand): # ST_Command : eCommandType and stData
        pass
