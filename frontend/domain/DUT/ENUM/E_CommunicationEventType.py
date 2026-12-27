from enum import Enum

"""
Ereignistypen des Communication Managers
"""
class E_CommunicationEventType(Enum):

    INITIALIZED                 = 1   # Initialisierung des Communication Managers abgeschlossen
    CONNECTION_ESTABLISHED      = 2   # Verbindung zum Backend hergestellt
    CITY_FOUND                  = 3   # Angefragte Stadt gefunden
    CURRENT_WEATHER_AVAILABLE   = 4   # Aktuelle Wetterdaten empfangen und als JSON-Datei gespeichert
    HOURLY_FORECAST_RECEIVED    = 5   # Stündliche Vorhersagedaten empfangen
    ERROR_OCCURRED              = 6   # Fehler erfordert eine Reaktion des Application Managers
