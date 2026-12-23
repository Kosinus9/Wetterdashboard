from enum import Enum


class E_ErrorSeverity(Enum):
    """Schweregrad eines Fehlers."""

    LOW  = 1   # Nicht kritischer Fehler, Anwendung kann weiterlaufen
    HIGH = 2  # Kritischer Fehler mit Handlungsbedarf
