from dataclasses                        import dataclass
from typing                             import Any
from domain.DUT.ENUM.E_Source           import E_Source
from domain.DUT.ENUM.E_EventType        import E_EventType

"""
Ereignis mit Quelle, Ereignisart und optionalen Daten
"""
@dataclass
class ST_Event:
    
    eSource:           E_Source       # Manager, der das Ereignis meldet
    eEventType:        E_EventType    # Art des gemeldeten Ereignisses
    data:              Any = None     # Optionale Ereignisdaten
