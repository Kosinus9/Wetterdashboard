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
        self._weatherIconPath           = "/background/icons"
        # Zuordnung der Wetterbedingungen zu den Wettersymbolen
        self._weatherIconMapping = { "sunny": "sunny.png", "partly_cloudy": "partly_cloudy.png", "cloudy": "cloudy.png",
                                     "overcast": "overcast.png", "light_rain": "light_rain.png", "rain": "rain.png",
                                     "heavy_rain": "heavy_rain.png", "thunderstorm": "thunderstorm.png", "fog": "fog.png",
                                     "snow": "snow.png", "sleet": "sleet.png", "windy": "windy.png"}
        
        self._stWeatherData             = None
        self._mainContainer             = None
        self._headerContainer           = None
        self._leftContainer             = None
        self._centerContainer           = None
        self._rightContainer            = None
        self._userSearchCity            = None

############################### Instanziierung der Module ################################
        self.clsCitySearchModule        = CLS_GenericWidgetModule(self._clsLogger)    
        self.clsCurrentWeatherModule    = CLS_GenericWidgetModule(self._clsLogger)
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
                self.mCentralUpdateData()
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
        self.mUpdateBackground(E_WeatherBackground.NIGHT)  # Setzt den Hintergrund auf Nacht, bis neue Daten empfangen werden
############################ Module auruf ##############################################   
#       
        self.mCitySearchModule()
        self.mCurrentWeatherModule()
        self.mCentralUpdateData()    
        self.mLeftModule()
        self.mCenter()
        self.mRight()
        self.mCentralUpdateData()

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
            self._mainContainer            = ui.column().classes('w-full text-white gap-2 items-center')

            with self._mainContainer:
                self._headerContainer      = ui.row().classes('w-full')
                clsDashboardGrid           = ui.grid().classes('w-full').style('grid-template-columns: 15fr 45fr 40fr;')
                with clsDashboardGrid:
                    self._leftContainer    = ui.column().classes('w-full')
                    self._centerContainer  = ui.column().classes('w-full')
                    self._rightContainer   = ui.column().classes('w-full')

#######################################################################
# Erstellt das Stadtsuchmodul und verarbeitet die Benutzereingabe
    def mCitySearchModule(self) -> None:
        with self._headerContainer: #border-0 bg-transparent shadow-none backdrop-blur-none
            self.clsCitySearchModule.mConfigureLayout("", "100%", "auto" )
            self.clsCitySearchModule._container.classes('border-0 bg-transparent shadow-none backdrop-blur-none')
            with self.clsCitySearchModule._container:
                clsHeaderRow = ui.row().classes('w-full items-center no-wrap')
                with clsHeaderRow:
                    clsLogoContainer = ui.row().classes('w-1/5 items-center justify-start no-wrap gap-2')
                    clsSearchContainer = ui.row().classes('w-4/5 items-center no-wrap gap-2')
                    with clsLogoContainer:
                        self._logo = ui.image('/background/icons/partly_cloudy.png').classes('w-16')
                        ui.label('Wetter').classes('text-3xl font-bold text-white')
                with clsSearchContainer:
                     def mCreateCityInput(value):
                        cityInput = ui.input(placeholder = "Stadt suchen", 
                                     value = value).props("outlined rounded dense dark").classes("w-full")
                        cityInput.on("keydown.enter", lambda: self.mUserEntry(cityInput.value))
                        ui.button( icon = "search", on_click = lambda: self.mUserEntry(cityInput.value)).props("round flat color=white")
                        ui.button(icon = "my_location").props("round flat color=white")
                        return cityInput

        self.clsCitySearchModule.mAddField(field_name      = "city_search", element_type = mCreateCityInput,
                                           update_callback = lambda element,value: element.set_value(value),
                                           value = "", parent_container = clsSearchContainer)

######## MODULE TEST ####### MODULE TEST ####### MODULE TEST ##### MODULE TEST ###### MODULE TEST 
######## MODULE TEST ####### MODULE TEST ####### MODULE TEST ##### MODULE TEST ###### MODULE TEST 
# Modul Wetterzusammenfassung
    def mCurrentWeatherModule(self) -> None:
        clsModule = self.clsCurrentWeatherModule
        with self._centerContainer:
            clsModule.mConfigureLayout("", "100%", "auto")
            clsCard = clsModule._container
        with clsCard:
            clsCard.classes('border-0 bg-transparent shadow-none backdrop-blur-none')
            headingClasses = 'text-3xl leading-tight'
            detailClasses  = 'text-2xl leading-tight'

            # Standort und Zeit
            clsLocationRow = ui.row().classes('w-full no-wrap gap-2 px-2')
            with clsLocationRow:
                ui.icon('my_location', color='white').classes('mt-1 text-2xl')
                clsLocationColumn = ui.column().classes('min-w-0 gap-2')

            clsModule.mAddField(
                field_name       = "location", element_type = lambda value: ui.label(value).classes(headingClasses + ' font-bold'),
                update_callback  = self.mUpdateText, value  = "Wuppertal, Deutschland", parent_container = clsLocationColumn)
            clsModule.mAddField(
                field_name       = "timestamp", element_type = lambda value: ui.label(value).classes(detailClasses),
                update_callback  = self.mUpdateText, value   = "Mardi, 29. Dez 2026 . 09:45", parent_container = clsLocationColumn)

            # Wetterbild, Temperatur und Beschreibung
            clsWeatherRow     = ui.row().classes('w-full no-wrap gap-5 px-1 pt-1 pb-4')
            with clsWeatherRow:
                clsIconColumn = ui.column().classes('w-1/4')
                with clsIconColumn:
                    self._currentWeatherIcon = ui.image(f"{self._weatherIconPath}/partly_cloudy.png").props('fit=contain :ratio=1.1')
                clsWeatherColumn = ui.column().classes('min-w-0 gap-1 pt-1')

            temperatureClasses = 'text-6xl font-bold leading-tight'
            clsModule.mAddField(
                field_name       = "temperature", element_type = lambda value: ui.label(value).classes(temperatureClasses),
                update_callback  = self.mUpdateText, value     = "20°C", parent_container = clsWeatherColumn)
            clsModule.mAddField(
                field_name       = "description", element_type = lambda value: ui.label(value).classes(headingClasses),
                update_callback  = self.mUpdateText, value     = "Teilweise bewölkt", parent_container = clsWeatherColumn)

            # Drei gleich breite Messwertspalten mit gemeinsamen Trennlinien
            valueClasses   = 'text-3xl font-bold leading-tight'
            clsMetricsGrid = ui.grid(columns=3).classes(
                'w-full gap-0 border-t border-white/30 divide-x divide-white/30 pt-6 pb-1')
            with clsMetricsGrid:
                # Gefühlt
                clsFeelsLikeRow = ui.row().classes('items-center justify-center gap-3')
                with clsFeelsLikeRow:
                    ui.icon('thermostat', color='white').classes('text-3xl')
                    clsFeelsLikeColumn = ui.column().classes('gap-2')
                    with clsFeelsLikeColumn:
                        ui.label("Gefühlt").classes(detailClasses)
                    clsModule.mAddField(
                        field_name       = "feels_like", element_type = lambda value: ui.label(value).classes(valueClasses),
                        update_callback  = self.mUpdateText, value    = "10°C", parent_container = clsFeelsLikeColumn)

                # Luftfeuchte
                clsHumidityRow = ui.row().classes('items-center justify-center gap-3')
                with clsHumidityRow:
                    ui.icon('water_drop', color='white').classes('text-3xl')
                    clsHumidityColumn = ui.column().classes('gap-2')
                    with clsHumidityColumn:
                        ui.label("Luftfeuchte").classes(detailClasses)
                    clsModule.mAddField(
                        field_name       = "humidity", element_type = lambda value: ui.label(value).classes(valueClasses),
                        update_callback  = self.mUpdateText, value  = "75%", parent_container = clsHumidityColumn)

                # Luftdruck
                clsPressureRow = ui.row().classes('items-center justify-center gap-3')
                with clsPressureRow:
                    ui.icon('speed', color='white').classes('text-3xl')
                    clsPressureColumn = ui.column().classes('gap-2')
                    with clsPressureColumn:
                        ui.label("Luftdruck").classes(detailClasses)
                    clsModule.mAddField(
                        field_name       = "pressure", element_type = lambda value: ui.label(value).classes(valueClasses),
                        update_callback  = self.mUpdateText, value  = "1015 hPa", parent_container = clsPressureColumn)
            
######## MODULE TEST ####### MODULE TEST ####### MODULE TEST ##### MODULE TEST ###### MODULE TEST 
######## MODULE TEST ####### MODULE TEST ####### MODULE TEST ##### MODULE TEST ###### MODULE TEST
# Modul Wetterzusammenfassung
    def mLeftModule(self) -> None:
        with self._leftContainer:
            self.clsLeftModule.mConfigureLayout("Suchverlauf", "100%", "auto" ) 
            self.clsLeftModule._container.classes('border-0 bg-transparent shadow-none backdrop-blur-none')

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
            self.clsCenterModule._container.classes('border-0 bg-transparent shadow-none backdrop-blur-none')

            self.clsCenterModule.mAddField(field_name      = "Stündliche Vorhersage",element_type = ui.label,
                                           update_callback = self.mUpdateText,value = "Temperatur: 20°C")

######## MODULE TEST ####### MODULE TEST ####### MODULE TEST ##### MODULE TEST ###### MODULE TEST 
######## MODULE TEST ####### MODULE TEST ####### MODULE TEST ##### MODULE TEST ###### MODULE TEST
# Modul Wetterzusammenfassung
    def mRight(self) -> None:
        with self._rightContainer:
            self.clsRightModule.mConfigureLayout("Right", "100%", "auto" ) 
            self.clsRightModule._container.classes('border-0 bg-transparent shadow-none backdrop-blur-none')
            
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
            
        ui.query('body').style(f'background-image:     url("/background/{image}");'
                               'background-size:       cover;''background-position: center;'
                               'background-repeat:     no-repeat;'
                               'background-attachment: fixed;'
                               'min-height:            100vh;')        

#######################################################################
#
    def mUpdateWeatherIcons(self,iconPath: str) -> None:
        self._logo.set_source(iconPath)
        self._currentWeatherIcon.set_source(iconPath)

#######################################################################
# 
    def mUpdateCurrentWeatherData(self) -> None:
        if self._stWeatherData is None:
           return 
        stCurrentWeatherData = self._stWeatherData.stCurrentWeatherData
        stLocationData       = self._stWeatherData.stLocationData
        fieldUpdates         = {"location":    f"{stLocationData.city_name}, {stLocationData.country}",
                                "timestamp":   f"{stCurrentWeatherData.timestamp}",
                                "temperature": f"{stCurrentWeatherData.temperature}°C",
                                "description": f"{stCurrentWeatherData.description}",
                                "humidity":    f"{stCurrentWeatherData.humidity}%",
                                "feels_like":  f"{stCurrentWeatherData.feels_like}°C",
                                "pressure":    f"{stCurrentWeatherData.pressure/100} hPa"}
 
        self.clsCurrentWeatherModule.mUpdateData(fieldUpdates)
        
#######################################################################
#
    def mCentralUpdateData(self) -> None:
        if self._stWeatherData is None:
            return
        
        weatherCondition = self._stWeatherData.stCurrentWeatherData.weather_code
        #weatherCondition = "snow"
        iconName = self._weatherIconMapping[weatherCondition]
        iconPath = f"{self._weatherIconPath}/{iconName}"
        self.mUpdateWeatherIcons(iconPath)

        self.mUpdateCurrentWeatherData()
