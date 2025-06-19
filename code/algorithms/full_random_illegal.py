from typing import List, Tuple
import random
from code.classes.chip_class import Chip
from code.classes.edge_class import Edge
from code.algorithms.full_random_legal import full_random_legal


class full_random_illegal(full_random_legal):
    """Implements a basic random routing that ignores occupied edges entirely."""
    def is_valid(self, edge):
        return True #heuristic
    
    