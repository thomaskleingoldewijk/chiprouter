from typing import List, Tuple
import random
from code.classes.chip_class import Chip
from code.classes.edge_class import Edge

class random_within_manhattan:
    def __init__(self, chip: Chip):
        self.chip = chip
        self.name = "random_manhattan"
    
    def run(self):
        for coordA, coordB in self.chip.netlist:
            netline = self.make_netline(coordA, coordB)
            gateA_id = self.chip.gatelist_reversed[coordA]
            gateB_id = self.chip.gatelist_reversed[coordB]
            if netline is not None:
                self.chip.networks[(gateA_id, gateB_id)] = netline
        
    def make_netline(self, coordA: Tuple[int, int, int], coordB: Tuple[int, int, int]) -> List[Tuple[int, int, int]]:
        coords = [coordA]
        n = 0
        while coords[-1] != coordB and n < 50:
            neighbours = self.get_neighbours(coords[-1])
            if not neighbours:
                return None
            e = random.choice(neighbours)
            self.chip.occupied_edges.append(e)
            coords.append(e.end)
            n += 1
        return coords
    
    def get_direction(self, coordA: Tuple[int, int, int], coordB: Tuple[int, int, int]) -> Tuple[int, int, int]:
        xa, ya, za = coordA
        xb, yb, zb = coordB 
        xdif = xb - xa
        ydif = yb - ya
        zdif = zb - za

        # Normalize each difference to its sign: -1, 0, or 1
        xdir = (xdif > 0) - (xdif < 0)
        ydir = (ydif > 0) - (ydif < 0)
        zdir = (zdif > 0) - (zdif < 0)

        return xdir, ydir, zdir 

    def get_neighbours(self, coordA: Tuple[int, int, int], coordB: Tuple[int, int, int]) -> List[Edge]:

        x, y, z = coordA
        W, H, L = self.chip.dimensions
        xdir, ydir, zdir = get_direction(coordA, coordB)
        
        preferred_directions = []
        if xdir != 0:
            preferred_directions.append((xdir, 0, 0))
        if ydir != 0:
            preferred_directions.append((0, ydir, 0))
        if zdir != 0:
            preferred_directions.append((0, 0, zdir))

        fallback_directions = [(dx, dy, dz) for dx, dy, dz in [(-1,0,0),(1,0,0),(0,-1,0),(0,1,0),(0,0,-1),(0,0,1)]
                            if (dx, dy, dz) not in preferred_directions]

        deltas = preferred_directions + fallback_directions
        neighbours = []
        
        for dx, dy, dz in deltas:
            end = (x + dx, y + dy, z + dz)
            edge = Edge(coordA, end)
            if not (0 <= end[0] < W and 0 <= end[1] < H and 0 <= end[2] < L):
                continue
            if end in self.chip.gatelist.values():
                continue
            if edge in self.chip.occupied_edges:
                continue
            neighbours.append(edge)
        return neighbours
