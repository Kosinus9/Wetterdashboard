from dataclasses                        import dataclass
from typing                             import Any

from domain.DUT.ENUM.E_CommandType      import E_CommandType


@dataclass
class ST_Command:
    """Befehl mit optionalen Daten."""

    eCommandType:   E_CommandType  # Art des auszuführenden Befehls
    data:           Any = None     # Optionale Befehlsdaten
