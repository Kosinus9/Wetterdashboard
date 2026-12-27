from enum import Enum

"""
Schweregrad eines Fehlers
"""
class E_ErrorSeverity(Enum):

    LOW  = 1   # Nicht kritischer Fehler, Anwendung kann weiterlaufen
    HIGH = 2  # Kritischer Fehler mit Handlungsbedarf
