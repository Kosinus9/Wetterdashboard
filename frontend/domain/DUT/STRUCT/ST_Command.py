from dataclasses                                            import dataclass
from typing                                                 import Any
from domain.DUT.ENUM.E_CommunicationCommandType             import E_CommunicationCommandType
from domain.DUT.ENUM.E_DataCommandType                      import E_DataCommandType
from domain.DUT.ENUM.E_GUICommandType                       import E_GUICommandType


"""
Befehl mit optionalen Daten
"""
@dataclass
class ST_Command:
   
    eCommandType:   E_GUICommandType | E_DataCommandType | E_CommunicationCommandType  # Art des auszuführenden Befehls
    data:           Any = None     # Optionale Befehlsdaten
