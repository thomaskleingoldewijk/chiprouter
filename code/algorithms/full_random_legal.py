"""
Random legal router

Implements a random routing algorithm. This algorithm makes completely 
random but legal netline from start to goal, without regard for optimality. 
Useful as a naive baseline for testing or comparison.

Classes:
- full_random_legal
"""

from typing import List, Tuple
import random
from code.classes.chip import Chip
from code.classes.edge import Edge


class full_random_legal():
    """
    Implements a truly random routing algorithm over a Chip instance.

    Attributes
    ----------
    chip : Chip 
        The chip to be routed.
    name : str 
        Name of the algorithm.
    """
    def __init__(self, chip: Chip):
        self.chip = chip
        self.name = "RandomLegal"
    
    def preprocessing(self):
        """Hook for optional preprocessing before routing."""
        pass
    
    def run(self):
        """
        Route every net in the chip's netlist.
        For each pair of gate coordinates, attempt to build a path via make_netline.
        Successful paths are appended to chip.networks; failed ones are skipped.
        """
        # optional preprocessing 
        self.preprocessing()

        for coordA, coordB in self.chip.netlist:
            netline = self.make_netline(coordA, coordB)

            gateA_id = self.chip.gatedict_reversed[coordA]
            gateB_id = self.chip.gatedict_reversed[coordB]

            if netline is not None:
                self.chip.networks[(gateA_id, gateB_id)] = netline
        
    def make_netline(self, coordA: Tuple[int, int, int], coordB: Tuple[int, int, int], max_random_steps: int = 50) -> List[Tuple[int, int, int]]:
        """
        Build a random legal path between two gate coordinates.

        Arguments
        ---------
        coordA : tuple
            starting coordinate (x, y, z).
        coordB : tuple
            target coordinate (x, y, z).

        Returns
        -------
        coords : list of tuples
            sequence of coordinates from coordA to coordB, if found.
        None: 
            if no valid path is found within the step limit.
        """
        coords = [coordA]
        n = 0
        while coords[-1] != coordB and n < max_random_steps:
            neighbours = self.get_neighbours(coords[-1])
            if not neighbours:
                return None
            
            e = self.choose_neighbour(neighbours)

            # mark edge as occupied and advance
            self.chip.occupied_edges.append(e)
            coords.append(e.end)
            n += 1
        return coords
    
    def choose_neighbour(self, neighbours):
        """Randomly picks a neighbour."""
        return random.choice(neighbours)
    
    def get_neighbours(self, coordA: Tuple[int, int, int]) -> List[Edge]:
        """
        Compute all legal next edges from a given coordinate.

        Arguments
        ---------
        coordA : tuple
            current coordinate (x, y, z).

        Returns
        -------
        neighbours : list of Edge instances 
            list of Edge objects representing valid moves.
        """
        x, y, z = coordA
        W, H, L = self.chip.dimensions

        deltas = [(-1,0,0),(1,0,0),
                  (0,-1,0),(0,1,0),
                  (0,0,-1),(0,0,1)]

        neighbours = []
        for dx, dy, dz in deltas:
            end = (x + dx, y + dy, z + dz)
            edge = Edge(coordA, end)

            # 1) in bounds?
            if not (0 <= end[0] < W and 0 <= end[1] < H and 0 <= end[2] < L):
                continue
            # 2) not a gate?
            if end in self.chip.gatedict.values():
                continue
            # 3) not already occupied?
            if not self.is_valid(edge):
                continue

            neighbours.append(edge)
        return neighbours

    #def is_valid(self, edge):
        #return edge in self.chip.occupied_edges

    def is_valid(self, edge: Edge) -> bool:
        return edge not in self.chip.occupied_edges