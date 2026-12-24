from dataclasses                        import dataclass
from typing                             import Any
from domain.DUT.ENUM.E_CommandType      import E_CommandType

"""
Befehl mit optionalen Daten
"""
@dataclass
class ST_Command:
   
    eCommandType:   E_CommandType  # Art des auszuführenden Befehls
    data:           Any = None     # Optionale Befehlsdaten
