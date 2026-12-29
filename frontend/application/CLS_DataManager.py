import json
import time
from datetime                                                               import datetime
from pathlib                                                                import Path
from dataclasses                                                            import fields, MISSING
from infrastructure.CLS_Logger                                              import CLS_Logger
from core.CLS_GenericManager                                                import CLS_GenericManager
from domain.DUT.STRUCT.ST_Command                                           import ST_Command 
from domain.DUT.STRUCT.ST_Event                                             import ST_Event
from domain.DUT.STRUCT.Struct_WeatherData.ST_CurrentWeatherData             import ST_CurrentWeatherData
from domain.DUT.STRUCT.Struct_WeatherData.ST_LocationData                   import ST_LocationData
from domain.DUT.STRUCT.ST_WeatherData                                       import ST_WeatherData
from domain.DUT.STRUCT.ST_Error                                             import ST_Error
from domain.DUT.ENUM.E_Source                                               import E_Source
from domain.DUT.ENUM.E_DataCommandType                                      import E_DataCommandType
from domain.DUT.ENUM.E_DataEventType                                        import E_DataEventType
from domain.DUT.ENUM.E_ErrorSeverity                                        import E_ErrorSeverity
from domain.DUT.ENUM.E_ErrorCode                                            import E_ErrorCode


""" 
Validiert, verarbeitet und speichert Wetterdaten für die GUI
#######################################################################
#
    def mTemplate(self) -> None:
        pass
"""
class CLS_DataManager(CLS_GenericManager):

    def __init__(self, on_event, clsLogger: CLS_Logger):
        super().__init__(on_event, clsLogger)
        self._jsonFilePath              =( Path(__file__).resolve().parents[1] / "tests" / "dataBackendSimulation"
                                            / "weatherData_test.json")

        self._rawData                   = None
        self._stWeatherData             = None
        self._weatherCache              = {}
        self._cacheTTL                  = 15 * 60  # Time To Life 15 min
        
#######################################################################
# Führt einen Befehl aus
    def mExecuteCommand(self, stCommand: ST_Command) -> None: # ST_Command : eCommandType and stData
        match stCommand.eCommandType:
            case E_DataCommandType.INITIALIZE:           #
                self.mReceiveData() ################# Must be change 
                                    ################# only for simulation
            case E_DataCommandType.LOAD_RAW_DATA:
                self.mReceiveData( )

            case E_DataCommandType.PROCESS_DATA: #
                self.mProcessWeatherData()

            case E_DataCommandType.CHECK_CACHE:          #
                self.mCheckCache(stCommand.data)

            case _:
                self._clsLogger.mLog(source  = "CLS_DataManager.mExecuteCommand", level = "ERROR",
                                     message = f"Unbekannter Befehl: {stCommand.eCommandType.name}") 

#######################################################################
# Property um Zugriff auf die verarbeiteten Wetterdaten                               
    @property
    def P_WriteWeatherData(self) -> ST_WeatherData:
        return self._stWeatherData
#######################################################################

#######################################################################
# Liest die Wetterdaten aus der JSON-Datei und speichert sie in _rawData (dictionary)
    def mReceiveData(self) -> None:
        self._rawData                        = None
        try:
            if not self._jsonFilePath.is_file() or self._jsonFilePath.stat().st_size == 0:
                self._clsLogger.mLog(source  = "CLS_DataManager.mReceiveData", level = "ERROR",
                                     message = f"JSON-Datei fehlt oder ist leer: {self._jsonFilePath}")
                return
           
            with open(self._jsonFilePath, "r", encoding="utf-8") as file:
                self._rawData = json.load(file)
                self._clsLogger.mLog(source  = "CLS_DataManager.mReceiveData", level = "INFO",
                                     message = f"JSON-Datei erfolgreich gelesen: {self._jsonFilePath}")
                
                stEvent = ST_Event(eSource = E_Source.DATA_MANAGER, eEventType = E_DataEventType.RAW_DATA_LOADED,
                                   data    = None)
                self.mReportEvent(stEvent)

        except json.JSONDecodeError as error:
            self._clsLogger.mLog(source  = "CLS_DataManager.mReceiveData", level = "ERROR",
                                 message = f"Ungültiges JSON-Format: {error}")
        except OSError as error:
            self._clsLogger.mLog(source  = "CLS_DataManager.mReceiveData", level = "ERROR",
                                 message = f"Fehler beim Lesen der Datei: {error}")
        except UnicodeDecodeError as error:
            self._clsLogger.mLog(source  = "CLS_DataManager.mReceiveData", level = "ERROR",
                                 message = f"Fehler beim Lesen der Datei: {error}")
            
#######################################################################
#
    def mValidateAndBuildDataStructure(self, dataKey: str, dataStructure: type) -> dict:

        validationResult = {"isValid": False, "missingFields": [], "unexpectedFields": [], 
                            "error": None, "data": None}

        # Rohdatenformat prüfen
        if not isinstance(self._rawData, dict):
            validationResult["error"] = "Invalid raw data format"
            return validationResult
        
        # 1 Schlusselwort prüfen
        if dataKey not in self._rawData:
            validationResult["error"] = "Key not found in raw data"
            return validationResult

        #2 Daten abrufen
        data = self._rawData[dataKey]

        #3 Datentyp prüfen
        if not isinstance(data, dict):
            validationResult["error"] = "Invalid data format"
            return validationResult

        #4 Erwartete und erfordeliche Felder ermitteln
        structureFields = fields(dataStructure)
        expectedFields  = {field.name for field in structureFields}
        requiredFields  = {field.name for field in structureFields 
                            if field.default is MISSING and field.default_factory is MISSING}
        receivedFields  = set(data.keys())

        #5 Fehlende und zusätzlihe Fehler ermitteln
        validationResult["missingFields"]    = sorted(requiredFields - receivedFields)
        validationResult["unexpectedFields"] = sorted(receivedFields - expectedFields)

        #6 Validierungsergebnis setzen
        validationResult["isValid"] = not validationResult["missingFields"]

        #7 datastuctur erstellen
        if validationResult["isValid"]:
            filteredData = {key: value for key, value in data.items() if key in expectedFields}
            validationResult["data"] = dataStructure(**filteredData)

        return validationResult
    
#######################################################################
# Verarbeitet die empfangenen Wetterdaten
    def mProcessWeatherData(self) -> None:
              
        locationDataResult = self.mValidateAndBuildDataStructure("LocationData",ST_LocationData)
        stLocationData     = locationDataResult["data"]

        if (stLocationData is None
            or not isinstance(stLocationData.city_name, str)
            or not stLocationData.city_name.strip()):
            stError = ST_Error(eSource      = E_Source.DATA_MANAGER,
                               eErrorCode   = E_ErrorCode.DATA_VALIDATION_ERROR,
                               description  = "Ungültige oder fehlende Standortdaten",
                               eSeverity    = E_ErrorSeverity.LOW,timestamp = datetime.now())

            self.mReportError(stError)
            return
    
        currentWeatherDataResult     = self.mValidateAndBuildDataStructure("CurrentWeather",ST_CurrentWeatherData)
        stCurrentWeatherData         = currentWeatherDataResult["data"]

        ######## YOU CODE HERE ####### YOU CODE HERE ####### YOU CODE HERE ##### YOU CODE HERE ###### 
        ######## YOU CODE HERE ####### YOU CODE HERE ####### YOU CODE HERE ##### YOU CODE HERE ###### 

        self._stWeatherData          = ST_WeatherData(stLocationData       = stLocationData,
                                                      stCurrentWeatherData = stCurrentWeatherData
                                                      )



        ################### Verarbeitete Wetterdaten im Cache speichern ###########################
        if stLocationData is not None:
            self.mStoreWeatherData(cityName           = stLocationData.city_name, 
                                   stStoreWeatherData = self._stWeatherData)
        ###########################################################################################
        
            stEvent = ST_Event(eSource = E_Source.DATA_MANAGER, eEventType = E_DataEventType.WEATHER_DATA_READY, 
                               data    = stLocationData.city_name)
            self.mReportEvent(stEvent) 

        """ Debug
        self._clsLogger.mLog(source  = "CLS_DataManager.mProcessWeatherData",level = "INFO",
                             message = f"Location Data: {self._stWeatherData}")
        """
#######################################################################
# Speichert die Wetterdaten der Stadt mit Zeitstempel im Cache
    def mStoreWeatherData(self,cityName: str, stStoreWeatherData: ST_WeatherData) -> None:
        cacheKey                     = self.mNormalizeCityName(cityName)
        self._weatherCache[cacheKey] = {"weatherData": stStoreWeatherData, "timeStamp": time.monotonic()} 

#######################################################################
# Vereinheitlicht Leerzeichen und Groß- und Kleinschreibung für den Cache-Schlüssel
    def mNormalizeCityName(self, cityName: str) -> str:
        return " ".join(cityName.split()).casefold()
    
#######################################################################
# Übernimmt gültige Wetterdaten, entfernt abgelaufene Einträge und meldet das Ergebnis
    def mCheckCache(self, cityName: str) -> None:
        cacheKey   = self.mNormalizeCityName(cityName)
        cacheEntry = self._weatherCache.get(cacheKey)

        if cacheEntry is not None: # Cache Eintrag vorhanden 
            dataAge = time.monotonic() - cacheEntry["timeStamp"]

            if dataAge <= self._cacheTTL:
                self._stWeatherData = cacheEntry["weatherData"]
                stEvent = ST_Event(eSource = E_Source.DATA_MANAGER, eEventType = E_DataEventType.CACHE_HIT, 
                                   data    = cityName)
            else:
                stEvent = ST_Event(eSource = E_Source.DATA_MANAGER, eEventType = E_DataEventType.CACHE_OLD, 
                                   data    = cityName)
                del self._weatherCache[cacheKey] # Abgelaufenen Cache-Eintrag entfernen
        else:
            stEvent = ST_Event(eSource = E_Source.DATA_MANAGER, eEventType = E_DataEventType.CACHE_MISS, 
                               data    = cityName)
        self.mReportEvent(stEvent) 
  
