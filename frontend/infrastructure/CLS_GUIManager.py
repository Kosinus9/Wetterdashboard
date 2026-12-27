from core.CLS_GenericManager                            import CLS_GenericManager
from .widgets.CLS_GenericWidgetModule                   import CLS_GenericWidgetModule
from infrastructure.CLS_Logger                          import CLS_Logger
from nicegui                                            import app, ui
from pathlib                                            import Path
from domain.DUT.STRUCT.ST_Command                       import ST_Command
from domain.DUT.STRUCT.ST_WeatherData                   import ST_WeatherData
from domain.DUT.STRUCT.ST_Event                         import ST_Event
from domain.DUT.ENUM.E_Source                           import E_Source
from domain.DUT.ENUM.E_WeatherBackground                import E_WeatherBackground
from domain.DUT.ENUM.E_GUICommandType                   import E_GUICommandType
from domain.DUT.ENUM.E_GUIEventType                     import E_GUIEventType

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
        backgroundPath                  = Path(__file__).resolve().parents[1] /"background"
        app.add_static_files('/background', str(backgroundPath))
        self._stWeatherData             = None
        self._mainContainer             = None
        self._headerContainer           = None
        self._leftContainer             = None
        self._centerContainer           = None
        self._rightContainer            = None
        self._userSearchCity            = None

############################### Instanziierung der Module ################################
        self.clsCitySearchModule        = CLS_GenericWidgetModule(self._clsLogger)    
        self.clsHeaderModule            = CLS_GenericWidgetModule(self._clsLogger)
        self.clsLeftModule              = CLS_GenericWidgetModule(self._clsLogger)
        self.clsCenterModule            = CLS_GenericWidgetModule(self._clsLogger)
        self.clsRightModule             = CLS_GenericWidgetModule(self._clsLogger)

#######################################################################
# Property um Zugriff auf die gelesenen Wetterdaten zu ermöglichen
    @property
    def P_ReadWeatherData(self) -> ST_WeatherData:
        return self._stWeatherData

    @P_ReadWeatherData.setter
    def P_ReadWeatherData(self, stData: ST_WeatherData) -> None:
        self._stWeatherData = stData
#######################################################################

#######################################################################
# Führt einen Befehl aus
    def mExecuteCommand(self, stCommand: ST_Command) -> None: # ST_Command : eCommandType and stData
        match stCommand.eCommandType:
            case E_GUICommandType.INITIALIZE:
                self.mCreateDashboard()

            case E_GUICommandType.UPDATE_GUI:
                pass

            case E_GUICommandType.SHOW_LOADING:
                pass

            case E_GUICommandType.HIDE_LOADING:
                pass

            case E_GUICommandType.DISPLAY_ERROR:
                pass
            
            case _:
                self._clsLogger.mLog(source  = "CLS_GUIManager.mExecuteCommand",level = "ERROR",
                                     message = f"Unbekannter Befehl: {stCommand.eCommandType}")

#######################################################################
# Aktualisiert den Text eines vorhandenen Anzeigeelements
    def mUpdateText(self, element, value) -> None: 
        element.set_text(value)                 # Behält das bestehende Textelement bei

#######################################################################
# Erstellt das Hauptdashboard und aufruf der untergeordneten Module
    def mCreateDashboard(self) -> None:
        self.mCreateMainContainer()
        self.mUpdateBackground(E_WeatherBackground.SUNNY)  # Setzt den Hintergrund auf Nacht, bis neue Daten empfangen werden

############################ Module auruf ##############################################   
#       
        self.mCitySearchModule()     
        self.mHeader()
        self.mLeftModule()
        self.mCenter()
        self.mRight()



#######################################################################
# Prüft die Benutzereingabe und meldet eine Stadtsuche an den Application Manager
    def mUserEntry(self, cityName) -> None:

        if not isinstance(cityName, str):
            return
        
        cityName = cityName.strip() # Führende und nachfolgende Leerzeichen entfernen
        if not cityName:
            return
        stEvent = ST_Event(eSource= E_Source.GUI_MANAGER, eEventType= E_GUIEventType.CITY_SEARCH, data= cityName)
        self.mReportEvent(stEvent) 

#######################################################################
######################## Dashboard Module #############################
#######################################################################

#######################################################################
# Erstellt den Hauptcontainer für das Dashboard
    def mCreateMainContainer(self) -> None:
        if self._mainContainer is None:
            self._mainContainer        = ui.column().classes('w-full')

            with self._mainContainer:
                self._headerContainer      = ui.row().classes('w-full')
                with ui.grid().classes('w-full').style('grid-template-columns: 20fr 40fr 40fr;'):
                    self._leftContainer    = ui.column().classes('w-full')
                    self._centerContainer  = ui.column().classes('w-full')
                    self._rightContainer   = ui.column().classes('w-full')

#######################################################################
# Erstellt das Stadtsuchmodul und verarbeitet die Benutzereingabe
    def mCitySearchModule(self) -> None:
        with self._headerContainer:
            self.clsCitySearchModule.mConfigureLayout("Stadtsuchen","100%","auto")
            def mCreateCityInput(value):
                cityInput = ui.input(placeholder = "Stadt suchen", 
                                     value       = value).props("outlined rounded dense").classes("w-full")
                cityInput.on("keydown.enter", lambda: self.mUserEntry(cityInput.value))
                return cityInput

        self.clsCitySearchModule.mAddField(field_name      = "city_search", element_type = mCreateCityInput,
                                           update_callback = lambda element,
                                           value:          element.set_value(value), 
                                           value           = "")

######## MODULE TEST ####### MODULE TEST ####### MODULE TEST ##### MODULE TEST ###### MODULE TEST 
######## MODULE TEST ####### MODULE TEST ####### MODULE TEST ##### MODULE TEST ###### MODULE TEST 
# Modul Wetterzusammenfassung
    def mHeader(self) -> None:
        with self._headerContainer:
            self.clsHeaderModule.mConfigureLayout("Header", "100%", "auto" ) 

            self.clsHeaderModule.mAddField(field_name      = "city_search", element_type = ui.label,
                                           update_callback = self.mUpdateText, value     = "NRW: 20°C")
            
            self.clsHeaderModule.mAddField(field_name      = "Rosenheim",element_type = ui.label,
                                           update_callback = self.mUpdateText,value   = "Bayern: 10 km/h")
            
           # self.clsWeatherSummaryModule.mUpdateData( field_updates  = { "temperature": "Temperatur: 22°C"})

######## MODULE TEST ####### MODULE TEST ####### MODULE TEST ##### MODULE TEST ###### MODULE TEST 
######## MODULE TEST ####### MODULE TEST ####### MODULE TEST ##### MODULE TEST ###### MODULE TEST
# Modul Wetterzusammenfassung
    def mLeftModule(self) -> None:
        with self._leftContainer:
            self.clsLeftModule.mConfigureLayout("Links", "100%", "auto" ) 
             
            self.clsLeftModule.mAddField(field_name       = "Heute", element_type  = ui.label,
                                         update_callback  = self.mUpdateText,value = "Gut: 20°C")

            self.clsLeftModule.mAddField(field_name       = "Prognose", element_type = ui.label,
                                          update_callback = self.mUpdateText,value  = "Stadt: 20°C")

            self.clsLeftModule.mAddField(field_name       = "Karte",element_type    = ui.label,
                                          update_callback = self.mUpdateText,value = "Welt: 20°C")
            
######## MODULE TEST ####### MODULE TEST ####### MODULE TEST ##### MODULE TEST ###### MODULE TEST 
######## MODULE TEST ####### MODULE TEST ####### MODULE TEST ##### MODULE TEST ###### MODULE TEST
# Modul Wetterzusammenfassung
    def mCenter(self) -> None:
        with self._centerContainer:
            self.clsCenterModule.mConfigureLayout("Center", "100%", "auto" ) 
             
            self.clsCenterModule.mAddField(field_name      = "Stündliche Vorhersage",element_type = ui.label,
                                           update_callback = self.mUpdateText,value = "Temperatur: 20°C")

######## MODULE TEST ####### MODULE TEST ####### MODULE TEST ##### MODULE TEST ###### MODULE TEST 
######## MODULE TEST ####### MODULE TEST ####### MODULE TEST ##### MODULE TEST ###### MODULE TEST
# Modul Wetterzusammenfassung
    def mRight(self) -> None:
        with self._rightContainer:
            self.clsRightModule.mConfigureLayout("Right", "100%", "auto" ) 
             
            self.clsRightModule.mAddField(field_name      = "wind_speed",element_type = ui.label,
                                          update_callback = self.mUpdateText, value = "Windgeschwindigkeit: 12 Km/h")

#######################################################################
#                      BACKGROUND 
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
            
        ui.query('body').style( f'background-image:     url("/background/{image}");'
                                'background-size:       cover;''background-position: center;'
                                'background-repeat:     no-repeat;'
                                'background-attachment: fixed;''min-height: 100vh;')        

