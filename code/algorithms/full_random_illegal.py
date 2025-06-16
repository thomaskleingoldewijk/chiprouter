from typing import List, Tuple
import random
from code.classes.chip_class import Chip
from code.classes.edge_class import Edge


class full_random_illegal():
    """Implements a basic random routing that ignores occupied edges entirely."""
    def __init__(self, chip: Chip):
        """
        Initialize with a Chip to route on.

        Args:
            chip (Chip): Contains dimensions, gates, and netlist.
        """
        self.chip = chip
        self.name = "RandomIllegal"
    
    def run(self):
        """
        Route each net in the chip's netlist without collision checks.

        For every gate pair, build a path and append it to chip.networks.
        """
        for coordA, coordB in self.chip.netlist:
            netline = self.make_netline(coordA, coordB)
            gateA_id = self.chip.gatelist_reversed[coordA]
            gateB_id = self.chip.gatelist_reversed[coordB]
            self.chip.networks[tuple(gateA_id, gateB_id)] = netline

    def make_netline(self, coordA: Tuple[int, int, int], coordB: Tuple[int, int, int]) -> List[Tuple[int, int, int]]:
        """
        Build a random path between two gate coordinates, ignoring existing edges.

        Args:
            coordA (tuple): Starting coordinate (x, y, z).
            coordB (tuple): Target coordinate (x, y, z).

        Returns:
            List[tuple]: Sequence of coordinates from coordA to coordB if found.
            None: If no valid step is found before step limit.
        """
        coords = [coordA]
        n = 0
        while coords[-1] != coordB and n < 100:
            neighbours = self.get_neighbours(coords[-1])
            if not neighbours:
                return None
            e = random.choice(neighbours)
            coords.append(e.end)
            n += 1
        return coords
   
    def get_neighbours(self, coordA: Tuple[int, int, int]) -> List[Edge]:
        """
        Compute all possible moves from a given coordinate, ignoring occupancy.

        Args:
            coordA (tuple): Current coordinate (x, y, z).

        Returns:
            List[Edge]: Edge objects representing every in-bound, non-gate move.
        """
        x, y, z = coordA
        W, H, L = self.chip.dimensions

        deltas = [(-1, 0, 0), (1, 0, 0),
                  (0, -1, 0), (0, 1, 0),
                  (0, 0, -1), (0, 0, 1)]

        neighbours = []
        for dx, dy, dz in deltas:
            end = (x + dx, y + dy, z + dz)
            edge = Edge(coordA, end)

            # in bounds
            if not (0 <= end[0] < W and 0 <= end[1] < H and 0 <= end[2] < L):
                continue
            # not a gate location
            if end in self.chip.gatelist.values():
                continue

            neighbours.append(edge)
        return neighbours
