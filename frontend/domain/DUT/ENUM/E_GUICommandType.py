from enum import Enum

"""
Befehlsarten des GUI Managers
"""
class E_GUICommandType(Enum):

    INITIALIZE             = 1   # GUI Manager initialisieren und Dashboard erstellen
    UPDATE_GUI             = 2   # Anzeigeelemente anhand der bereitgestellten Wetterdaten aktualisieren
    SHOW_LOADING           = 3   # Ladeanzeige während der Datenbeschaffung einblenden
    HIDE_LOADING           = 4   # Ladeanzeige ausblenden
    DISPLAY_ERROR          = 5   # Fehlermeldung auf der Benutzeroberfläche anzeigen
