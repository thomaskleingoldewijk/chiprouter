"""
A box-class that we later use for density calculations. 

This module creates a box, and can calculate the area of overlap 
with other boxes. We use this in later heuristics, such as to determine
how 'busy' it is on the grid at a certain coordinate.

Classes: 
- Box
"""


from dataclasses import dataclass, field
from typing import List, Tuple
from code.classes.chip import Coordinate

@dataclass
class Box:
    """Axis-aligned rectangle used for density calculations.

    Attributes
    ----------
    start : Coordinate
        Bottom-left coordinate of the box.
    end : Coordinate
        Top-right coordinate of the box.
    z : int
        Layer on which the box exists.
    overlap_count : int
        Number of other boxes that overlap with this one.
    x_min, x_max, y_min, y_max : int
        Boundaries of the box computed in ``__post_init__``.
    """
    start: Coordinate
    end: Coordinate
    z: int = 0
    overlap_count: int = 0

    def __post_init__(self):
        """Compute the integer boundaries of the box."""
        x0, y0, _ = self.start
        x1, y1, _ = self.end
        self.x_min = min(x0, x1)
        self.x_max = max(x0, x1)
        self.y_min = min(y0, y1)
        self.y_max = max(y0, y1)

    def overlaps(self, other: 'Box'):
        """
        Function to determine the area of overlap between two boxes
        
        Arguments
        ----------
        other : Box
            Box object 
        
        Returns
        ----------
        area : list of tuples
        false : boolean
        """
        # Returns area of overlap, else False. 
        if self.z != other.z:
            return False
        
        x_maxmin = max(self.x_min, other.x_min)
        x_minmax = min(self.x_max, other.x_max)
        y_maxmin = max(self.y_min, other.y_min)
        y_minmax = min(self.y_max, other.y_max)
        
        area = [(x,y) for x in range(x_maxmin, x_minmax)
                for y in range(y_maxmin, y_minmax)]
        
        return area