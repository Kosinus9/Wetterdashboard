from core.CLS_GenericManager                import CLS_GenericManager
from .widgets.CLS_GenericWidgetModule       import CLS_GenericWidgetModule
from infrastructure.CLS_Logger              import CLS_Logger
from nicegui                                import ui
from nicegui                                import app
from pathlib                                import Path
from domain.DUT.STRUCT.ST_Command           import ST_Command
from domain.DUT.ENUM.E_WeatherBackground    import E_WeatherBackground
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
        backgroundPath                  = Path(__file__).resolve().parents[1] / "background"
        app.add_static_files('/background', str(backgroundPath))
        self._mainContainer             = None
        self._headerContainer           = None
        self._leftContainer             = None
        self._centerContainer           = None
        self._rightContainer            = None

        self.clsWeatherSummaryModule    = CLS_GenericWidgetModule(self._clsLogger)
        self.clsTestModule              = CLS_GenericWidgetModule(self._clsLogger)
        
#######################################################################
# Führt einen Befehl aus
    def mExecuteCommand(self, stCommand: ST_Command) -> None: # ST_Command : eCommandType and stData
        match stCommand.eCommandType:
            case E_CommandType.INITIALIZE:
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
        self.mUpdateBackground(E_WeatherBackground.CLOUDY)  # Setzt den Hintergrund auf Nacht, bis neue Daten empfangen werden
        self.mWeatherSummary()
        self.mWeatherSummary_()

#######################################################################
# Erstellt den Hauptcontainer für das Dashboard
    def mCreateMainContainer(self) -> None:
        if self._mainContainer is None:
            self._mainContainer = ui.grid().classes('w-full grid-cols-1 md:grid-cols-2 lg:grid-cols-3')

#######################################################################
# Modul Wetterzusammenfassung
    def mWeatherSummary(self) -> None:
        with self._mainContainer:
            self.clsWeatherSummaryModule.mConfigureLayout("Wetterzusammenfassung", "100%", "auto" ) 

            self.clsWeatherSummaryModule.mAddField( field_name         = "temperature", 
                                                    element_type       = ui.label,
                                                    update_callback    = self.mUpdateText, 
                                                    value              = "Temperatur: 20°C"
                                                    )
            
            self.clsWeatherSummaryModule.mAddField( field_name         = "wind_speed", 
                                                    element_type       = ui.label,
                                                    update_callback    = self.mUpdateText, 
                                                    value              = "Windgeschwindigkeit: 10 km/h"
                                                    )
            
           # self.clsWeatherSummaryModule.mUpdateData( field_updates  = { "temperature": "Temperatur: 22°C"})

#######################################################################
# Modul Wetterzusammenfassung
    def mWeatherSummary_(self) -> None:
        with self._mainContainer:
            self.clsTestModule.mConfigureLayout("Test", "100%", "auto" ) 
             
            self.clsTestModule.mAddField( field_name         = "temp", 
                                          element_type       = ui.label,
                                          update_callback    = self.mUpdateText, 
                                          value              = "Temperatur: 20°C"
                                                    )

            self.clsTestModule.mUpdateData( field_updates    = { "temp": "Temperatur: 22°C"})

#######################################################################
# Hintergrund aktualisieren
    def mUpdateBackground(self,eWeatherBackground: E_WeatherBackground) -> None:
        match eWeatherBackground:
            case E_WeatherBackground.SUNNY:
                image = "Sunny.png"
            case E_WeatherBackground.CLOUDY:    
                image = "Cloudy.png"
            case E_WeatherBackground.RAINY:
                image = "Rainy.png"
            case E_WeatherBackground.SNOWY:
                image = "Snowy.png"
            case E_WeatherBackground.NIGHT:
                image = "Night.png"
            case _:
                return
            
        ui.query('body').style( f'background-image:      url("/background/{image}");'
                                'background-size:        cover;'
                                'background-position:    center;'
                                'background-repeat:      no-repeat;'
                                'background-attachment:  fixed;'
                                'min-height:             100vh;'
                                )













    