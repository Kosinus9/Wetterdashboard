from core.CLS_GenericManager            import CLS_GenericManager
from .widgets.CLS_GenericWidgetModule   import CLS_GenericWidgetModule
from domain.DUT.STRUCT.ST_Command       import ST_Command
from infrastructure.CLS_Logger          import CLS_Logger

""" 
Verwaltet Layout und Benutzerinteraktionen 
und enthält per Komposition Instanzen von CLS_GenericWidgetModule 
"""
class CLS_GUIManager(CLS_GenericManager):

    def __init__(self, on_event, clsLogger: CLS_Logger):
        super().__init__(on_event, clsLogger)
        self.clsGenericWidgetModule = CLS_GenericWidgetModule(self._clsLogger)

#######################################################################
# Führt einen Befehl aus
    def mExecuteCommand(self, stCommand: ST_Command): # ST_Command : eCommandType and stData
        pass

#######################################################################
# Aktualisiert den Text eines vorhandenen Anzeigeelements
    def mUpdateText(self, element, value) -> None: 
        element.set_text(value)                 # Behält das bestehende Textelement bei
