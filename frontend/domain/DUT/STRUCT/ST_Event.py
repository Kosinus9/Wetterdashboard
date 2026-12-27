from dataclasses                                            import dataclass
from typing                                                 import Any
from domain.DUT.ENUM.E_Source                               import E_Source
from domain.DUT.ENUM.E_DataEventType                        import E_DataEventType
from domain.DUT.ENUM.E_GUIEventType                         import E_GUIEventType
from domain.DUT.ENUM.E_CommunicationEventType               import E_CommunicationEventType


"""
Ereignis mit Quelle, Ereignisart und optionalen Daten
"""
@dataclass
class ST_Event:
    
    eSource:             E_Source                    # Manager, der das Ereignis meldet
    eEventType:          E_DataEventType | E_GUIEventType | E_CommunicationEventType
    data:                Any = None                  # Optionale Ereignisdaten
