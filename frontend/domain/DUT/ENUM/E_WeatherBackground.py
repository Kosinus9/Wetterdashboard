from enum import Enum

"""
Informationsquellen des Frontends
"""
class E_WeatherBackground(Enum):

    SUNNY                   = 1  # Sonnig
    CLOUDY                  = 2  # Bewölkt
    RAINY                   = 3  # Regnerisch
    SNOWY                   = 4  # Schneefall
    NIGHT                   = 5  # Nacht