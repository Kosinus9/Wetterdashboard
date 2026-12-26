from enum import Enum

"""
Ereignisarten des Frontends
"""
class E_EventType(Enum):

    INITIALIZED                 = 1   # Initialisierung abgeschlossen
    CONNECTION_ESTABLISHED      = 2   # Verbindung zum Backend hergestellt
    CITY_FOUND                  = 3   # Gesuchte Stadt gefunden
    CURRENT_WEATHER_RECEIVED    = 4   # Aktuelle Wetterdaten empfangen
    HOURLY_FORECAST_RECEIVED    = 5   # Stündliche Vorhersage empfangen
    CACHE_HIT                   = 6   # Passende Daten im Cache gefunden
    CACHE_MISS                  = 7   # Keine passenden Daten im Cache gefunden
    CACHE_OLD                   = 8   # Cache Data zu alte
    WEATHER_DATA_READY          = 9   # Verarbeitete Wetterdaten stehen bereit
    CITY_SELECTED               = 10  # Stadt ausgewählt
    GUI_UPDATED                 = 11  # Benutzeroberfläche aktualisiert
    ERROR_OCCURRED              = 12  # Fehler aufgetreten
    CITY_SEARCH                 = 13  #  