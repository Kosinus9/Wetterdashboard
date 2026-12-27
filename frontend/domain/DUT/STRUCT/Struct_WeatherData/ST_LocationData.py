from dataclasses                        import dataclass

"""
Ortsspezifische Wetterdaten
"""
@dataclass
class ST_LocationData:
    city_name:          str              # Name der Stadt
    country:            str              # Land
    region:             str              # Region oder Bundesland
    latitude:           float            # Breitengrad
    longitude:          float            # Längengrad
    timezone:           str              # Zeitzone
