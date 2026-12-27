from enum import Enum

"""
Ereignistypen des GUI Managers
"""
class E_GUIEventType(Enum):

    INITIALIZED                 = 1   # Initialisierung des GUI Managers abgeschlossen
    CITY_SEARCH                 = 2   # Benutzer hat eine Stadtsuche ausgelöst
    GUI_UPDATED                 = 3   # Grafische Benutzeroberfläche aktualisiert
    ERROR_OCCURRED              = 4   # Fehler erfordert eine Reaktion des Application Managers
