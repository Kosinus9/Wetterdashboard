import json
from pathlib                                                                import Path
from dataclasses                                                            import fields, MISSING
from infrastructure.CLS_Logger                                              import CLS_Logger
from core.CLS_GenericManager                                                import CLS_GenericManager
from domain.DUT.ENUM.E_EventType                                            import E_EventType
from domain.DUT.ENUM.E_Source                                               import E_Source
from domain.DUT.ENUM.E_CommandType                                          import E_CommandType
from domain.DUT.STRUCT.ST_Command                                           import ST_Command 
from domain.DUT.STRUCT.ST_Event                                             import ST_Event
from domain.DUT.STRUCT.Struct_WeatherData.ST_CurrentWeatherData             import ST_CurrentWeatherData
from domain.DUT.STRUCT.Struct_WeatherData.ST_LocationData                   import ST_LocationData
from domain.DUT.STRUCT.ST_WeatherData                                       import ST_WeatherData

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
        

#######################################################################
# Führt einen Befehl aus
    def mExecuteCommand(self, stCommand: ST_Command) -> None: # ST_Command : eCommandType and stData
        match stCommand.eCommandType:
            case E_CommandType.INITIALIZE:
                self.mReceiveData()

            case E_CommandType.PROCESS_WEATHER_DATA:
                self.mProcessWeatherData()

            case _:
                self._clsLogger.mLog(source      = "CLS_DataManager.mExecuteCommand", level = "ERROR",
                                     message     = f"Unbekannter Befehl: {self._jsonFilePath}") 

#######################################################################
# Property um Zugriff auf die verarbeiteten Wetterdaten                               
    @property
    def P_WriteWeatherData(self) -> ST_WeatherData:
        return self._stWeatherData
#######################################################################


#######################################################################
# Liest die Wetterdaten aus der JSON-Datei und speichert sie in _rawData (dictionary)
    def mReceiveData(self) -> None:
        self._rawData                           = None
        try:
            if not self._jsonFilePath.is_file() or self._jsonFilePath.stat().st_size == 0:
                self._clsLogger.mLog(source  = "CLS_DataManager.mReceiveData", level = "ERROR",
                                     message = f"JSON-Datei fehlt oder ist leer: {self._jsonFilePath}")
                return
           
            with open(self._jsonFilePath, "r", encoding="utf-8") as file:
                self._rawData = json.load(file)
                self._clsLogger.mLog(source  = "CLS_DataManager.mReceiveData", level = "INFO",
                                     message = f"JSON-Datei erfolgreich gelesen: {self._jsonFilePath}")
                
                stEvent = ST_Event(eSource = E_Source.DATA_MANAGER, eEventType = E_EventType.CURRENT_WEATHER_RECEIVED,
                                   data    = None)
                self.mReportEvent(stEvent)

        except json.JSONDecodeError as error:
            self._clsLogger.mLog(source  = "CLS_DataManager.mReceiveData", level = "ERROR",
                                 message = f"Ungültiges JSON-Format: {error}")
        except OSError as error:
            self._clsLogger.mLog(source  = "CLS_DataManager.mReceiveData", level = "ERROR",
                                 message = f"Fehler beim Lesen der Datei: {error}")

#######################################################################
#
    def mValidateAndBuildDataStructure(self, dataKey: str, dataStructure: type) -> dict:

        validationResult = {"isValid": False, "missingFields": [], "unexpectedFields": [], 
                            "error": None, "data": None}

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
            filteredData = {key: value for key, value in data.items()
                            if key in expectedFields}
            validationResult["data"] = dataStructure(**filteredData)

        return validationResult

#######################################################################
# Verarbeitet die empfangenen Wetterdaten
    def mProcessWeatherData(self) -> None:
        locationData           = self._rawData["LocationData"]
        stLocationData         = ST_LocationData(**locationData)

        currentWeatherData     = self._rawData["CurrentWeather"]
        stCurrentWeatherData   = ST_CurrentWeatherData(**currentWeatherData)

        self._stWeatherData    = ST_WeatherData(stLocationData       = stLocationData,
                                                stCurrentWeatherData = stCurrentWeatherData
                                                )
""" Debug
        self._clsLogger.mLog(source   = "CLS_DataManager.mProcessWeatherData",level = "INFO",
                             message = f"Location Data: {self._stLocationData}")
        
        self._clsLogger.mLog(source   = "CLS_DataManager.mProcessWeatherData", level = "INFO",
                             message = f"Current Weather Data: {self._stCurrentWeatherData}")
""" 

