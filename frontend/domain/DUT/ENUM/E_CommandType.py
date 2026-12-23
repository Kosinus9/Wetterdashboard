from enum import Enum


class E_CommandType(Enum):
    """Befehlsarten des Frontends."""

    INITIALIZE             = 1   # Manager initialisieren
    CHECK_CONNECTION       = 2   # Verbindung zum Backend prüfen
    SEARCH_CITY            = 3   # Stadt suchen
    GET_CURRENT_WEATHER    = 4   # Aktuelles Wetter abrufen
    GET_HOURLY_FORECAST    = 5   # Stündliche Vorhersage abrufen
    CHECK_CACHE            = 6   # Cache auf passende Daten prüfen
    PROCESS_WEATHER_DATA   = 7   # Wetterdaten verarbeiten
    UPDATE_GUI             = 8   # Benutzeroberfläche aktualisieren
    SHOW_LOADING           = 9   # Ladeanzeige einblenden
    HIDE_LOADING           = 10  # Ladeanzeige ausblenden
    DISPLAY_ERROR          = 11  # Fehlermeldung anzeigen
