from collections import deque
from typing import Dict, List, Optional, Tuple
from code.classes.chip_class import Chip, Coordinate
from code.classes.edge_class import Edge
Coordinate = Tuple[int, int, int]

class BreadthFirstSearch:
    """Breadth-first router for Chip."""

    def __init__(self, chip: Chip) -> None:
        self.chip = chip
        self.name = "BreadthFirstSearch"

    def run(self) -> bool:
        """Route all nets in the chip using BFS."""
        self.chip.networks.clear()
        self.chip.cost.clear()
        self.chip.occupied_edges.clear()

        for start, end in self.chip.netlist:
            path = self.route(start, end)
            if path is None:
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
        queue: deque[Coordinate] = deque([start])
        parents: Dict[Coordinate, Optional[Coordinate]] = {start: None}

        while queue:
            node = queue.popleft()
            if node == goal:
                break
            for edge in self.neighbours(node, goal):
                nxt = edge.end
                if nxt not in parents:
                    parents[nxt] = node
                    queue.append(nxt)
        else:
            return None

        path = [goal]
        while parents[path[-1]] is not None:
            path.append(parents[path[-1]])
        path.reverse()
        return path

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
            if not (0 <= nx < width and 0 <= ny < height and 0 <= nz < layers):
                continue
            dest = (nx, ny, nz)
            if dest in self.chip.gatelist.values() and dest != goal:
                continue
            edge = Edge(coord, dest)
            if edge in self.chip.occupied_edges:
                continue
            neighbours.append(edge)
        return neighbours