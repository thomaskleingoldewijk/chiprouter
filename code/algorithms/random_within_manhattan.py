"""
Random Manhattan style router

Random routing algorithm that uses Manhattan-aligned directions when connecting 
two gates on a chip. Movement is prioritized toward the axis-aligned path from 
start (coordA) to end (coordB), by randomly selecting neighbors that follow the correct direction.

Class:
- random_within_manhattan
"""


from typing import List, Tuple
import random
from code.classes.chip import Chip
from code.classes.edge import Edge

class random_within_manhattan:
    """
    Random routing algorithm that prioritizes Manhattan-aligned directions 
    when connecting two gates on a chip.
    At each routing step, this algorithm prefers moves that follow the axis-aligned
    direction toward the end coordinate (coordB). If no such move is available, 
    it falls back to any valid neighboring edge. 

    Attributes
    ----------
    chip : Chip 
        The chip to be routed.
    name : str 
        Name of the algorithm.
    """
    def __init__(self, chip: Chip):
        self.chip = chip
        self.name = "random_manhattan"
    
    def run(self):
        """
        Iterate through all netlist connections and attempt to route each one 
        using a biased-random walk preferring Manhattan directions.
        """
        for coordA, coordB in self.chip.netlist:
            netline = self.make_netline(coordA, coordB)
            gateA_id = self.chip.gatedict_reversed[coordA]
            gateB_id = self.chip.gatedict_reversed[coordB]
            if netline is not None:
                self.chip.networks[(gateA_id, gateB_id)] = netline
        
    def make_netline(self, coordA: Tuple[int, int, int], coordB: Tuple[int, int, int]) -> List[Tuple[int, int, int]]:
        """
        Constructs a netline (path) between coordA and coordB using a random walk 
        that prefers Manhattan directions 90% of the time.

        Arguments
        ---------
        coordA : tuple
            Starting coordinate (x, y, z).
        coordB : tuple
            Target coordinate (x, y, z).

        Returns
        -------
        coords : list of tuples
            List of coordinates forming the netline if successful 
            
        None :
            if no path found.
        """
        coords = [coordA]
        n = 0
        while coords[-1] != coordB and n < 50:
            current = coords[-1]
            preferred_edges, fallback_edges = self.get_neighbours(current, coordB)

            if not preferred_edges and not fallback_edges:
                return None  # No path found

            # 90% chance to pick from preferred direction if it is available
            if random.random() < 0.9 and preferred_edges: 
                e = random.choice(preferred_edges)
            elif fallback_edges: 
                e = random.choice(fallback_edges)

            self.chip.occupied_edges.append(e)
            coords.append(e.end)
            n += 1
        return coords
    
    def get_direction(self, coordA: Tuple[int, int, int], coordB: Tuple[int, int, int]) -> Tuple[int, int, int]:
        """
        Computes the Manhattan direction vector between two coordinates, 
        normalized to -1, 0, or 1 on each axis.

        Arguments
        ---------
        coordA : tuple
            Starting coordinate (x, y, z).
        coordB : tuple
            Target coordinate (x, y, z).  

        Returns
        -------
        direction : tuple
            direction to move on.
        """
        xa, ya, za = coordA
        xb, yb, zb = coordB 
        xdif = xb - xa
        ydif = yb - ya
        zdif = zb - za

        # Normalize each difference to its sign: -1, 0, or 1 (using booleans)
        xdir = (xdif > 0) - (xdif < 0)
        ydir = (ydif > 0) - (ydif < 0)
        zdir = (zdif > 0) - (zdif < 0)

        return xdir, ydir, zdir 

    def get_neighbours(self, coordA: Tuple[int, int, int], coordB: Tuple[int, int, int]) -> Tuple[List[Edge], List[Edge]]:
        """
        Returns two lists of valid neighboring edges:
        - preferred_edges: aligned with direction toward target
        - fallback_edges: all other directions

        Arguments
        ---------
        coordA : tuple
            Current coordinate (x, y, z).
        coordB : tuple
            Target coordinate (x, y, z).

        Returns
        -------
        preferred_edges : list of Edge instances
            List of valid edges in the direction of coordB.
        fallback_edges : list of Edge instances
            List of other valid neighboring edges.
        """
        x, y, z = coordA
        W, H, L = self.chip.dimensions
        xdir, ydir, zdir = self.get_direction(coordA, coordB)

        # Construct preferred movement directions
        preferred_directions = []
        if xdir != 0:
            preferred_directions.append((xdir, 0, 0))
        if ydir != 0:
            preferred_directions.append((0, ydir, 0))
        if zdir != 0:
            preferred_directions.append((0, 0, zdir))

        # Fallback directions: all others
        all_dirs = [(-1,0,0), (1,0,0), (0,-1,0), (0,1,0), (0,0,-1), (0,0,1)]
        fallback_directions = [d for d in all_dirs if d not in preferred_directions]

        # Store direction sets and resulting edges
        deltas = {
            "preferred": preferred_directions,
            "fallback": fallback_directions,
            "preferred_edges": [],
            "fallback_edges": [],
        }

        for label, direction_list in deltas.items():
            if label.endswith("_edges"):
                continue  # Skip edge storage keys
            for dx, dy, dz in direction_list:
                end = (x + dx, y + dy, z + dz)
                edge = Edge(coordA, end)

                # Skip if out of bounds
                if not (0 <= end[0] < W and 0 <= end[1] < H and 0 <= end[2] < L):
                    continue
                # Skip if destination is a gate
                if end in self.chip.gatedict.values():
                    continue
                # Skip if edge already used
                if edge in self.chip.occupied_edges:
                    continue

                # Add edge to corresponding list
                deltas[f"{label}_edges"].append(edge)

        return deltas["preferred_edges"], deltas["fallback_edges"]
