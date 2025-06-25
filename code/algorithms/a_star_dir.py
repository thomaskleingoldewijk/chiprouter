""" 
A* router with optinional directional and crossing penalties for Chip routing

This module implements a modified A* pathfinding algorithm for routing connections 
(netlines) between gates on a chip. It supports optional penalties for non-preferred
movement directions or penalties for crossing previously routed paths.
It implements regular A* algorithm if directional_penalty=False

Adapted from: breadth_first_search.py

Classes:
- A_Star_dir
"""

import heapq
from typing import Dict, List, Optional, Tuple
from code.classes.chip import Chip, Coordinate
from code.classes.edge import Edge
Coordinate = Tuple[int, int, int]

class A_Star_dir:
    """
    A_star router for Chip with directional layers

    Attributes
    ----------
    chip : Chip 
        The chip to be routed.
    name : str 
        Name of the algorithm.
    directional_penalty : bool  
        option to turn on penalties
    crossing_penalty : int
        penalty for crossings
    """

    def __init__(self, chip: Chip, crossing_penalty=300, directional_penalty=False) -> None:
        self.chip = chip
        self.name = "A_Star_dir"
        self.directional_penalty = directional_penalty
        self.crossing_penalty = crossing_penalty

    def run(self) -> bool:
        """
        Route all nets in the chip using AStar.

        Returns
        -------
        bool
            True if all netlines were successfully routed, False otherwise.
        """
        self.chip.networks.clear()
        self.chip.cost.clear()
        self.chip.occupied_edges.clear()

        for start, end in self.chip.netlist:
            path = self.route(start, end)
            if path is None:
                print(f"Routing failed between {start} and {end}")
                return False
            self.store_net(start, end, path)
            self.chip.cost.append(self.chip.check_cost())
        return True

    def store_net(self, start: Coordinate, end: Coordinate, path: List[Coordinate]) -> None:
        """
        Stores the edges of the new netline in occupied_edges

        Arguments
        ---------
        start : tuple
            Starting coordinate (x, y, z).
        end : tuple
            Target coordinate (x, y, z).
        path : list of tuples
            The full path between start and end as a list of coordinates (x, y, z).
        """
        gateA_id = self.chip.gatedict_reversed[start]
        gateB_id = self.chip.gatedict_reversed[end]
        self.chip.networks[(gateA_id, gateB_id)] = path
        for a, b in zip(path, path[1:]):
            self.chip.occupied_edges.append(Edge(a, b))

    def route(self, start: Coordinate, goal: Coordinate) -> Optional[List[Coordinate]]:
        """
        Return shortest path between start and goal.

        Arguments
        ---------
        start : tuple
            Starting coordinate (x, y, z).
        goal : tuple
            Target coordinate (x, y, z).

        Returns
        -------
        path : list of tuples
            Sequence of coordinates (x, y, z) forming the routed path if successful.
        None
            If no valid path was found.
        """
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
        """"
        Function to determine the heuristic for making the netline

        Arguments
        ---------
        coord : tuple
            Current coordinate (x, y, z).
        goal : tuple
            Target coordinate (x, y, z).

        Returns
        -------
        Manhattan distance between coord and goal : int 
            
        """
        # uses Manhattan distance not taking account of direction penalty to assure minimal cost
        return self.manhattan_distance(coord, goal)

    def manhattan_distance(self, a: Coordinate, b: Coordinate) -> int:
        """
        Compute the Manhattan distance between two coordinates.

        Arguments
        ---------
        a : tuple
            First coordinate (x, y, z).
        b : tuple
            Second coordinate (x, y, z).

        Returns
        -------
        Manhattan distance : int

        """
        return abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2])

    def edge_penalty(self, current: Coordinate, neighbour: Coordinate, goal: Coordinate) -> int:
        """
        returns movement cost between both coordinates

        Arguments
        ---------
        current : tuple
            Current coordinate (x, y, z).
        neighbour : tuple
            Neighbor coordinate being evaluated (x, y, z).
        goal : tuple
            Target coordinate (x, y, z).

        Returns
        -------
        penalty : int
            Total movement cost including penalties

        """
        dx, dy, dz = neighbour[0] - current[0], neighbour[1] - current[1], neighbour[2] - current[2]
        penalty = 1

        # if directional penalty is True: 10 is added to the cost if moving in the non-layer direction
        if self.directional_penalty:
            if dx != 0 and current[2] % 2 == 0:
                penalty += 4
            if dy != 0 and current[2] % 2 ==1:
                penalty += 4

        # add penalty 300 if neighbour is in occupied edges list (indicates extra crossing)
        if neighbour != goal:
            for edge in self.chip.occupied_edges:
                if neighbour == edge.end:
                    penalty += 300
                    break

        return penalty

    def neighbours(self, coord: Coordinate, goal: Coordinate) -> List[Edge]:
        """
        Generate all valid neighbouring edges from a given coordinate.

        Arguments
        ---------
        coord : tuple
            Current coordinate (x, y, z).
        goal : tuple
            Target coordinate (x, y, z).

        Returns
        -------
        neighbours : list of Edge instances 
            List of Edge objects
        
        """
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
            if not (0 <= nx < width and 0 <= ny < height and 0 <= nz < layers):
                continue
            dest = (nx, ny, nz)
            if dest in self.chip.gatedict.values() and dest != goal:
                continue
            edge = Edge(coord, dest)
            if edge in self.chip.occupied_edges:
                continue
            neighbours.append(edge)
        return neighbours