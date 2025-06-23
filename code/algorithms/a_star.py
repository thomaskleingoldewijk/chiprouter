''' 
adapted from breath_first_search.py
implements A star algorithm if directional_penalty=False
included penalty calculation to allow for layer directionality and other adaptations later
this has characteristics from the cost function but is used differently to influence the layer utilization
and other decisions of the algorithm'''

import heapq
from typing import Dict, List, Optional, Tuple
from code.classes.chip_class import Chip, Coordinate
from code.classes.edge_class import Edge
Coordinate = Tuple[int, int, int]

class AStar:
    '''AStar router for Chip.
    NOTE: This version is slow and the penalty calculation is incorrect.
    Please switch to a_starset.py.
    other changes in the new version:
    - gate list is a dictionary and has been renamed to gatedict. Same holds for 
        gatelist/dict_reversed. This might lead to calling errors!
    - cost / penalty calculation adapted
    - works with sets instead of with lists (O(N) --> O(1))'''

    def __init__(self, chip: Chip, crossing_penalty=300, **kwargs) -> None:
        self.chip = chip
        self.name = "AStar"
        self.crossing_penalty = crossing_penalty

    def run(self) -> bool:
        """Route all nets in the chip using AStar."""
        self.chip.networks.clear()
        self.chip.cost.clear()
        self.chip.occupied_edges.clear()

        for start, end in self.chip.netlist:
            path = self.route(start, end)
            if path is None:
                # PLACEHOLDER consider implementing plotting the partial final path in visualize3 in red
                return False
            self.store_net(start, end, path)
            self.chip.cost.append(self.chip.check_cost())
        return True

    def store_net(self, start: Coordinate, end: Coordinate, path: List[Coordinate]) -> None:
        gateA_id = self.chip.gatelist_reversed[start]
        gateB_id = self.chip.gatelist_reversed[end]
        self.chip.networks[(gateA_id, gateB_id)] = path
        for a, b in zip(path, path[1:]):
            self.chip.occupied_edges.append(Edge(a, b))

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
        dx, dy, dz = neighbour[0] - current[0], neighbour[1] - current[1], neighbour[2] - current[2]
        penalty = 1

        # add penalty 300 if neighbour is in occupied edges list (indicates extra crossing)
        if neighbour != goal:
            for edge in self.chip.occupied_edges:
                if neighbour == edge.end:
                    penalty += self.crossing_penalty
                    break

        # PLACEHOLDER here we can add code to avoid busy areas by introducing extra penalties.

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
            if dest in self.chip.gatelist.values() and dest != goal:
                continue
            edge = Edge(coord, dest)

            # no collision
            if edge in self.chip.occupied_edges:
                continue

            # append to the neighbour list
            neighbours.append(edge)
        return neighbours
    
class AStarDirectional(AStar):
    ''' initialize AStarDirectional as child of class AStar'''
    def __init__(self, chip: Chip, crossing_penalty=300, directional_penalty=4, **kwargs) -> None:
        super().__init__(chip, crossing_penalty=crossing_penalty, **kwargs)
        self.name = "AStarDirectional"
        self.directional_penalty = directional_penalty

    def edge_penalty(self, current: Coordinate, neighbour: Coordinate, goal: Coordinate) -> int:
        'returns movement cost between both coordinates'
        dx, dy, dz = neighbour[0] - current[0], neighbour[1] - current[1], neighbour[2] - current[2]
        penalty = 1

        # self.directional_penalty is added to the cost if moving in the non-layer direction
        if dx != 0 and current[2] % 2 == 0:
            penalty += self.directional_penalty
        if dy != 0 and current[2] % 2 ==1:
            penalty += self.directional_penalty

        # add crossing_penalty if neighbour is in occupied edges list (indicates extra crossing)
        if neighbour != goal:
            for edge in self.chip.occupied_edges:
                if neighbour == edge.end:
                    penalty += self.crossing_penalty
                    break

        # PLACEHOLDER here we can add code to avoid busy areas by introducing extra penalties.

        return penalty