''' 
File includes:
- AStarSet: encodes A* algorithm, using sets to speed up.
- StarSetDirectional(AStarSet): penalties for non-layer specific moves
- AStarOccupation(AStarSet): penalties for busy global areas
Note: penalties are used to steer the algorithm; This is not the same as cost.
'''

import heapq
import copy
from typing import Dict, List, Optional, Tuple, Set
from ..classes.edge import Edge
from code.classes.chipset import ChipSet, Coordinate
Coordinate = Tuple[int, int, int]

class AStarSet:
    '''AStarSet router for Chip, with variants as Child below. Use together with ChipSet (not Chip)
    This implementation is much faster than AStar, and has a correct cost/penalty calculation.
    Variants are below: 
    - AStarSetDirectional: avoids movement in the non-preferential direction fo a layer to allows denser packing.
    - AStarOccupation: avoids areas that are expected to be overloaded.

    Major changes:
    - for the frequently used occupied_edges it works with a set rather than a list (O(n)--> O(1)). Consequently much faster.
    - occupied edges are included twice: as (a,b) and (b,a). This allows faster search, but did need correction in the cost calculation.
    - gatelist in the previous version was a dictionary. For consistency the name was changed to gatedict. Same holds for gatedict_reversed.
       this needs correction if other classes/methods call this self.variable.
    - more annotations
    '''

    def __init__(self, chip: ChipSet, crossing_penalty=300, **kwargs) -> None:
        self.chip = chip
        self.name = "AStarSet"
        self.crossing_penalty = crossing_penalty

    def preprocessing(self):
        """Hook for optional preprocessing before routing."""
        pass

    def run(self) -> bool:
        """Route all nets in the chip using AStarSet."""
        self.chip.networks.clear()
        self.chip.cost.clear()
        self.chip.occupied_edges.clear()
        self.preprocessing() # passes by default 

        for start, end in self.chip.netlist:
            path = self.route(start, end)
            if path is None:
                # PLACEHOLDER consider implementing plotting the partial final path in visualize3 in red
                return False
            self.store_net(start, end, path)
            self.chip.cost.append(self.chip.check_cost())
        return True

    def store_net(self, start: Coordinate, end: Coordinate, path: List[Coordinate]) -> None:
        gateA_id = self.chip.gatedict_reversed[start]
        gateB_id = self.chip.gatedict_reversed[end]
        self.chip.networks[(gateA_id, gateB_id)] = path
        for a, b in zip(path, path[1:]):
            self.chip.occupied_edges.add(Edge(a, b))
            self.chip.occupied_edges.add(Edge(b, a))

    def route(self, start: Coordinate, goal: Coordinate) -> Optional[List[Coordinate]]:
        """Return shortest path between start and goal."""
        # Create a heapq for quickly identifying best score
        queue = []
        heapq.heappush(queue, (0, start))

        # calculate the accumulated penalties for each position
        pos_penalty: Dict[Coordinate, int] = {start:0}
        parents: Dict[Coordinate, Optional[Coordinate]] = {start: None}

        # loop through the queue
        while queue:
            # take the position with the lowest total score
            _, current = heapq.heappop(queue)

            # if goal reached exit loop
            if current == goal:
                break

            # for each neighbour calculate the positional penalty
            for edge in self.neighbours(current, goal):
                neighbour = edge.end
                newpos_penalty = pos_penalty[current] + self.edge_penalty(current,neighbour,goal)

                if neighbour not in pos_penalty or newpos_penalty < pos_penalty[neighbour]:
                    parents[neighbour] = current
                    pos_penalty[neighbour] = newpos_penalty
                    est_penalty = newpos_penalty + self.heuristic(neighbour, goal)
                    heapq.heappush(queue, (est_penalty, neighbour))
        else:
            return None

        # find path using parents
        path = [goal]
        while parents[path[-1]] is not None:
            path.append(parents[path[-1]])
        path.reverse()
        return path

    def heuristic(self,coord: Coordinate, goal: Coordinate) -> int:
        # uses Manhattan distance not taking account of direction penalty to assure minimal cost
        return abs(coord[0]-goal[0]) +  abs(coord[1]-goal[1]) +  abs(coord[2]-goal[2]) 

    def edge_penalty(self, current: Coordinate, neighbour: Coordinate, goal: Coordinate) -> int:
        'returns movement cost between both coordinates'
        penalty = 0

        # add penalty 300 if neighbour is in occupied edges list (indicates extra crossing)
        if neighbour != goal:
            deltas = [(-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1)]

            for dx, dy, dz in deltas:
                from_coord = (neighbour[0] + dx, neighbour[1] + dy, neighbour[2] + dz)
                if from_coord == current:
                    continue
                
                edge = Edge(from_coord, neighbour)
                if edge in self.chip.occupied_edges:
                    penalty += self.crossing_penalty

            # since in occupied_edges each edge is also entered in reverse, the penalty for crossing should be halved
            penalty = penalty // 2

        penalty += 1

        return penalty

    def neighbours(self, coord: Coordinate, goal: Coordinate) -> List[Edge]:
        """Generate all valid neighbouring edges from coord."""
        x, y, z = coord
        width, height, layers = self.chip.dimensions
        deltas = [
            (-1, 0, 0), (1, 0, 0),
            (0, -1, 0), (0, 1, 0),
            (0, 0, -1), (0, 0, 1)
        ]
        neighbours: List[Edge] = []
        for dx, dy, dz in deltas:
            nx, ny, nz = x + dx, y + dy, z + dz

            # neighbour not beyond grid
            if not (0 <= nx < width and 0 <= ny < height and 0 <= nz < layers):
                continue
            
            dest = (nx, ny, nz)

            # neighbour is no gate except own goal
            if dest in self.chip.gatedict.values() and dest != goal:
                continue
            
            edge = Edge(coord, dest)

            # no collision
            if edge in self.chip.occupied_edges:
                continue

            # append to the neighbour list
            neighbours.append(edge)

        return neighbours
    
class AStarSetDirectional(AStarSet):
    ''' initialize AStarDirectional as child of class AStar.
    This algorithm assigns extra penalties if the edge is not in the preferential direction of the layer.
    The idea is to allow denser packing of layers.
    '''
    def __init__(self, chip: ChipSet, crossing_penalty=300, directional_penalty=4, **kwargs) -> None:
        super().__init__(chip, crossing_penalty=crossing_penalty, **kwargs)
        self.name = "AStarSetDirectional"
        self.directional_penalty = directional_penalty
 
    def edge_penalty(self, current: Coordinate, neighbour: Coordinate, goal: Coordinate) -> int:
        'returns movement cost between both coordinates'
        penalty = 0

        # add penalty 300 if neighbour is in occupied edges list (indicates extra crossing)
        if neighbour != goal:
            deltas = [(-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1)]

            for dx, dy, dz in deltas:
                from_coord = (neighbour[0] + dx, neighbour[1] + dy, neighbour[2] + dz)
                if from_coord == current:
                    continue
                edge = Edge(from_coord, neighbour)
                if edge in self.chip.occupied_edges:
                    penalty += self.crossing_penalty

            # since in occupied_edges each edge is also entered in reverse, the penalty for crossing should be halved
            penalty = penalty // 2

        # self.directional_penalty is added to the cost if moving in the non-layer direction
        dx, dy = neighbour[0] - current[0], neighbour[1] - current[1]
        if dx != 0 and current[2] % 2 == 0:
            penalty += self.directional_penalty
        if dy != 0 and current[2] % 2 ==1:
            penalty += self.directional_penalty

        # add the standerd penalty for 1 edge
        penalty += 1

        return penalty

class AStarSetOccupation(AStarSet):
    ''' initialize AStarOccupation as child of class AStar
    it implements a penalty based on the predicted occupancy of gridpoints'''
    def __init__(self, chip: ChipSet, crossing_penalty=300, alpha=0.1, **kwargs) -> None:
        super().__init__(chip, crossing_penalty=crossing_penalty, **kwargs)
        self.name = "AStarSetOccupation"
        self.alpha = alpha
 
    def edge_penalty(self, current: Coordinate, neighbour: Coordinate, goal: Coordinate) -> int:
        'returns movement cost between both coordinates'
        penalty = 0

        # add penalty 300 if neighbour is in occupied edges list (indicates extra crossing)
        if neighbour != goal:
            deltas = [(-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1)]

            for dx, dy, dz in deltas:
                from_coord = (neighbour[0] + dx, neighbour[1] + dy, neighbour[2] + dz)
                if from_coord == current:
                    continue
                edge = Edge(from_coord, neighbour)
                if edge in self.chip.occupied_edges:
                    penalty += self.crossing_penalty

            # since in occupied_edges each edge is also entered in reverse, the penalty for crossing should be halved
            penalty = penalty // 2

        # add global_grid_penalty for grid_usage based on global_occupancy
        x, y, z = neighbour
        penalty += self.alpha * self.chip.global_weight(x, y, occupancy_type=0)

        # add the standerd penalty for 1 edge
        penalty += 1

        return penalty

# class AStarSetReorder(AStarSet):

#     def preprocessing(self):
#     """Assign landing zones and reorder netlist using density heuristic."""

#     super().preprocessing()
#     dens = Density(self.chip)
#     dens.define_boxes()
#     self.chip.netlist = dens.reorder_netlist_by_density()