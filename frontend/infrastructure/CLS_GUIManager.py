from core.CLS_GenericManager                import CLS_GenericManager
from .widgets.CLS_GenericWidgetModule       import CLS_GenericWidgetModule
from domain.DUT.STRUCT.ST_Command           import ST_Command
from infrastructure.CLS_Logger              import CLS_Logger
from nicegui                                import ui
from domain.DUT.ENUM.E_CommandType          import E_CommandType
from domain.DUT.STRUCT.ST_Command           import ST_Command

""" 
Verwaltet Layout und Benutzerinteraktionen 
und enthält per Komposition Instanzen von CLS_GenericWidgetModule 

#######################################################################
#
def mTemplate(self) -> None:
    pass
    
"""
class CLS_GUIManager(CLS_GenericManager):

    def __init__(self, on_event, clsLogger: CLS_Logger):
        super().__init__(on_event, clsLogger)
        self.clsWeatherSummaryModule   = CLS_GenericWidgetModule(self._clsLogger)
        self._mainContainer            = None

#######################################################################
# Führt einen Befehl aus
    def mExecuteCommand(self, stCommand: ST_Command) -> None: # ST_Command : eCommandType and stData
        match stCommand.command_type:
            case E_CommandType.INITIALIZE_DASHBOARD:
                self.mCreateDashboard()
            case _:
                self._clsLogger.mLog("Unbekannter Befehl: {}".format(stCommand.command_type))

#######################################################################
# Aktualisiert den Text eines vorhandenen Anzeigeelements
    def mUpdateText(self, element, value) -> None: 
        element.set_text(value)                 # Behält das bestehende Textelement bei

#######################################################################
# Erstellt das Hauptdashboard und aufruf der untergeordneten Module
def mCreateDashboard(self) -> None:
    self.mCreateMainContainer()
    self.mWeatherSummary()

#######################################################################
# Erstellt den Hauptcontainer für das Dashboard
def mCreateMainContainer(self) -> None:
    if self._mainContainer is None:
            self._mainContainer = ui.grid().classes(
            'w-full grid-cols-1 md:grid-cols-2 lg:grid-cols-3'
        )

#######################################################################
# Modul Wetterzusammenfassung
def mWeatherSummary(self) -> None:
    with self._mainContainer:
        self.clsWeatherSummaryModule.mConfigureLayout("Wetterzusammenfassung", "100%", "auto" )  

        self.clsWeatherSummaryModule.mAddField( field_name       = "temperature", 
                                                element_type     = ui.label,
                                                update_callback  = self.mUpdateText, 
                                                value            = "Temperatur: 20°C"
                                                )

        self.clsWeatherSummaryModule.mUpdateData( field_updates  = { "temperature": "Temperatur: 22°C"})
            