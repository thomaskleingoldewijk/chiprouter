from typing import List, Dict, Tuple
from code.classes.chip_class import Chip 
from code.classes.landingzonepreprocessor import LandingZonePreprocessor
from code.algorithms.random import Random


class random_with_landingzones(Random):
    "A class implementing a random algorithm on a Chip instance."

    def __init__(self, chip: Chip):
        super().__init__(chip)
        self.name = "Random_Landing"

    def preprocessing(self):
        """Override the default (non-existent) preprocessing before routing."""
        pre = LandingZonePreprocessor(self.chip)
        pre.count_connections()
        pre.count_available_edges()
        pre.choose_landing_zones()
        new_nl = pre.assign_landing_zones()
        self.chip.netlist = new_nl


