from enum import Enum

"""
Befehlsarten des Communication Managers
"""
class E_CommunicationCommandType(Enum):

    INITIALIZE             = 1   # Communication Manager initialisieren
    CHECK_CONNECTION       = 2   # Erreichbarkeit des Backends prüfen
    SEARCH_CITY            = 3   # Stadtanfrage an das Backend senden
    GET_CURRENT_WEATHER    = 4   # Aktuelle Wetterdaten vom Backend anfordern
    GET_HOURLY_FORECAST    = 5   # Stündliche Wettervorhersage vom Backend anfordern
