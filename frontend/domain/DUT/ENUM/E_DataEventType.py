from enum import Enum

"""
Ereignistypen des Data Managers
"""
class E_DataEventType(Enum):

    INITIALIZED                 = 1   # Initialisierung des Data Managers abgeschlossen
    CACHE_HIT                   = 2   # Gültige Wetterdaten für die angefragte Stadt im Cache vorhanden
    CACHE_MISS                  = 3   # Kein Cache-Eintrag für die angefragte Stadt vorhanden
    CACHE_OLD                   = 4   # Gültigkeitsdauer des Cache-Eintrags abgelaufen
    RAW_DATA_LOADED             = 5   # JSON-Datei eingelesen und deserialisiert
    WEATHER_DATA_READY          = 6   # Wetterdaten verarbeitet und in ST_WeatherData bereitgestellt
    ERROR_OCCURRED              = 7   # Fehler erfordert eine Reaktion des Application Managers
