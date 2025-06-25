"""
Random router with landing zones

Random router that applies landing zone preprocessing before routing.
Landing zones are assigned to gates based on edge availability and connectivity,
after which a random path is generated between these landing points.

Class:
- random_with_landingzones
"""

from typing import List, Dict, Tuple
from code.classes.chip import Chip 
from code.classes.landingzonepreprocessor import LandingZonePreprocessor
from code.algorithms.random import Random


class random_with_landingzones(Random):
    """
    Implements a random routing algorithm with landing zone preprocessing.
    Inherits from Random and overrides the preprocessing step to assign landing
    zones using the LandingZonePreprocessor. 

    Attributes
    ----------
    chip : Chip 
        The chip to be routed.
    name : str 
        Name of the algorithm.
    """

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


