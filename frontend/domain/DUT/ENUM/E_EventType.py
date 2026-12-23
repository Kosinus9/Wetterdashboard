from enum import Enum


class E_EventType(Enum):
    """Ereignisarten des Frontends."""

    INITIALIZED                 = 1   # Initialisierung abgeschlossen
    CONNECTION_ESTABLISHED      = 2   # Verbindung zum Backend hergestellt
    CITY_FOUND                  = 3   # Gesuchte Stadt gefunden
    CURRENT_WEATHER_RECEIVED    = 4   # Aktuelle Wetterdaten empfangen
    HOURLY_FORECAST_RECEIVED    = 5   # Stündliche Vorhersage empfangen
    CACHE_HIT                   = 6   # Passende Daten im Cache gefunden
    CACHE_MISS                  = 7   # Keine passenden Daten im Cache gefunden
    WEATHER_DATA_READY          = 8   # Verarbeitete Wetterdaten stehen bereit
    CITY_SELECTED               = 9   # Stadt ausgewählt
    GUI_UPDATED                 = 10  # Benutzeroberfläche aktualisiert
    ERROR_OCCURRED              = 11  # Fehler aufgetreten
