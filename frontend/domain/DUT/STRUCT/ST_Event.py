from dataclasses                        import dataclass

from typing                             import Any

from domain.DUT.ENUM.E_EventSource      import E_EventSource
from domain.DUT.ENUM.E_EventType        import E_EventType


@dataclass
class ST_Event:
    """Ereignis mit Quelle, Ereignisart und optionalen Daten."""

    eSource:           E_EventSource  # Manager, der das Ereignis meldet
    eEventType:        E_EventType    # Art des gemeldeten Ereignisses
    data:              Any = None     # Optionale Ereignisdaten
