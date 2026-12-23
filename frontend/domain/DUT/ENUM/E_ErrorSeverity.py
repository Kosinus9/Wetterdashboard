from enum import Enum


class E_ErrorSeverity(Enum):
    """Schweregrad eines Fehlers."""

    # Die Anwendung kann weiterlaufen und bei Bedarf eine Warnung anzeigen.
    LOW = 1
    # Ein kritischer Fehler erfordert eine gezielte Reaktion oder einen Eingriff.
    HIGH = 2
