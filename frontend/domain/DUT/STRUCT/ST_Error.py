from dataclasses                        import dataclass
from datetime                           import datetime

from domain.DUT.ENUM.E_ErrorCode        import E_ErrorCode
from domain.DUT.ENUM.E_ErrorSeverity    import E_ErrorSeverity
from domain.DUT.ENUM.E_EventSource      import E_EventSource


@dataclass
class ST_Error:
    """Fehlermeldung mit Quelle, Fehlercode, Beschreibung, Schweregrad und Zeitstempel."""

    eSource:           E_EventSource    # Manager, der den Fehler meldet
    eErrorCode:        E_ErrorCode      # Code zur Einordnung des Fehlers
    description:       str              # Beschreibung des Fehlers
    eSeverity:         E_ErrorSeverity  # Schweregrad des Fehlers
    timestamp:         datetime         # Zeitpunkt des Fehlers
