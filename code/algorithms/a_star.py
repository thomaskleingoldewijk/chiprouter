''' 
adapted from breath_first_search.py
implements A star algorithm if directional_penalty=False
included penalty calculation to allow for layer directionality and other adaptations later
this has characteristics from the cost function but is used differently to influence the layer utilization
and other decisions of the algorithm'''

import heapq
from typing import Dict, List, Optional, Tuple
from code.classes.chip_class import Chip, Coordinate
from code.classes.Edge import Edge
from code.classes.Landingzonepreprocessor import * 
from code.classes.Density import NeighborhoodDensity
Coordinate = Tuple[int, int, int]

# -------------------------------------------
# A* regular
# -------------------------------------------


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

    def preprocessing(self):
        """Hook for optional preprocessing before routing."""
        pass

    def run(self) -> bool:
        """Route all nets in the chip using AStar."""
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
    
# -------------------------------------------
# A* directional
# -------------------------------------------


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
    

# -------------------------------------------
# A* with Landing Zones heuristic
# -------------------------------------------

class AStar_lz(AStar):
    def __init__(self, chip: Chip, crossing_penalty=300, directional_penalty=4, **kwargs) -> None:
        super().__init__(chip, crossing_penalty=crossing_penalty, **kwargs)
        self.name = "AStar_lz"

    def preprocessing(self):
        """Override the default preprocessing before routing."""
        pre = LandingZonePreprocessor(self.chip)
        pre.count_connections()
        pre.count_available_edges()
        pre.choose_landing_zones()
        new_nl = pre.assign_landing_zones()
        self.chip.netlist = new_nl

    #NB: Algorithms, by default, store networks in a networks dict, with k: gate id's, v: coordinate paths. 
    # however, if you use lz-preprocessing, this needs to be manually overriden, by getting gate id's from self.chip.lzcoord_to_id, in order to avoid issues with missing gates. 
    def store_net(self, start: Coordinate, end: Coordinate, path: List[Coordinate]) -> None:
        gateA_id = self.chip.lz_info[start]['original_gateID']
        gateB_id = self.chip.lz_info[end]['original_gateID']

        # adding the landing lanes to the path (and they have already been added to occupied edges)
        starting_lane = self.chip.lzcoord_to_lane[start]
        ending_lane = self.chip.lzcoord_to_lane[end]

        # when adding a path, we need to add the extra landing-zone edges as well 
        ext_path = [
            starting_lane.start,
            starting_lane.end,
            *path,
            ending_lane.start,
            ending_lane.end
        ]

        # strictly, this is not necessary, because the preprocessor already stores the occupied edges of landing zones
        for a, b in zip(path, path[1:]):
            self.chip.occupied_edges.append(Edge(a, b))
        self.chip.occupied_edges.append(starting_lane)
        self.chip.occupied_edges.append(ending_lane)


        self.chip.networks[(gateA_id, gateB_id)] = ext_path


# -------------------------------------------
# A* with Landing Zones heuristic plus antenna's 
# -------------------------------------------

class AStar_lz_plus(AStar_lz): # inherits the A* landing zones algorithm
    def __init__(self, chip: Chip):
        super().__init__(chip)
        self.name = f"AStar_lz_plus"

    def preprocessing(self):
        """Override the default preprocessing before routing."""

        pre = LandingZonePreprocessor_Plus(self.chip)
        pre.count_connections()
        pre.count_available_edges()
        pre.choose_landing_zones()
        new_nl = pre.assign_landing_zones()
        self.chip.netlist = new_nl


    def store_net(self, start, end, path):
        """Override default storing of nets of BFS_lz, to handle combinations of edges, instead of only edge objects (single landing zones)."""
        # dictionary with all the landing zone info 
        infoA = self.chip.lz_info[start]
        infoB = self.chip.lz_info[end]

        # antenna's 
        routeA = infoA['assigned_lane']
        routeB = infoB['assigned_lane']

        # normalize to tuples of Edges
        edgesA = routeA if isinstance(routeA, tuple) else (routeA,)
        edgesB = routeB if isinstance(routeB, tuple) else (routeB,)

        # original gate IDs
        gateA_id = infoA['original_gateID']
        gateB_id = infoB['original_gateID']

        # building the full sequence of coordinates:
        # gate A -> antenna A -> BFS path -> antenna B -> gate B
        coords = [edgesA[0].start]
        coords += [e.end for e in edgesA]
        coords += path[1:]
        coords += [e.start for e in reversed(edgesB)]

        # store the occupied edges for this path
        for a, b in zip(coords, coords[1:]):
            edge = Edge(a, b)
            if edge not in self.chip.occupied_edges:
                self.chip.occupied_edges.append(edge)

        # save the coordinate sequence
        self.chip.networks[(gateA_id, gateB_id)] = coords


# -------------------------------------------
# A* with Landing Zones neighbourhood density
# -------------------------------------------

class AStar_lz_neighbourhood(AStar_lz):
    """Landing zone preprocessing combined with neighbourhood scoring."""

    def __init__(self, chip: Chip):
        super().__init__(chip)
        self.name = "AStar_lz_neighbourhood"

    def preprocessing(self):
        """Assign landing zones and reorder netlist using neighbourhood heuristic."""

        super().preprocessing()
        hood = NeighborhoodDensity(self.chip)
        hood.define_neighbourhoods()
        self.chip.netlist = hood.reorder_netlist()