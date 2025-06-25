"""
Random illegal router

Random router that completely ignores collisions and legal constraints.
Useful as a test or baseline to see what happens when no validity 
checks are applied. Collisions in paths may occur and path may cross gates,
breaking the chip rules.

Classes:
- full_random_illegal
"""

from typing import List, Tuple
import random
from code.classes.chip import Chip
from code.classes.edge import Edge
from code.algorithms.full_random_legal import full_random_legal


class full_random_illegal(full_random_legal): 
    """
    Implements a basic random routing that ignores occupied edges entirely.
    Inherits from FullRandomLegal but overrides the validity check to always allow 
    any move.
    """
    def is_valid(self, edge):
        """Arguments
        ---------
        edge : Edge instance 
        
        Returns
        -------
        bool : Always returns True"""
        return True #heuristic
    
    