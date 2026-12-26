from enum import Enum

"""
Befehlsarten des Data Managers
"""
class E_DataCommandType(Enum):

    INITIALIZE             = 1   # Data Manager initialisieren
    LOAD_RAW_DATA          = 2   # Bereitgestellte JSON-Datei lesen und als Python-Dictionary deserialisieren
    PROCESS_DATA           = 3   # Rohdaten validieren, verarbeiten und in die vorgesehenen Datenstrukturen überführen
    CHECK_CACHE            = 4   # Cache auf gültige Wetterdaten für die angefragte Stadt prüfen
