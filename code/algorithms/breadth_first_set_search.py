"""
BFS set search routing variants for Chip grid

Breadth-First Search router adaptation of breadth_first_search.py, using sets for occupied edge tracking.
This version improves performance by using sets instead of lists for collision checks. 
It has the same design as breadth_first_search.py, with a base BFS class for all the BFS variants that use
heuristics like landing zones, density, or antennas.

This module implements several versions of the Breadth-First set Search algorithm for routing
net connections on a chip.
All algorithms operate on a Chip instance and aim to route all gates with minimal interference.

Classes:
- BFS routing
- BFSSet with landing zone preprocessing
- BFSSet with density-based net prioritization
- BFSSet with antennas (multi-edge landing extensions)
- BFSSet with neighborhood density heuristics
"""

from collections import deque
from typing import Dict, List, Optional, Tuple
from code.classes.chip import Chip, Coordinate
from code.classes.edge import Edge
from code.classes.landingzonepreprocessor import LandingZonePreprocessor, LandingZonePreprocessor_Plus
from code.classes.density import Density, NeighborhoodDensity
Coordinate = Tuple[int, int, int]


# -------------------------------------------
# Regular BFS 
# -------------------------------------------

class BFSSet:
    """
    Basic Breadth-First Search (BFS) router for a chip.

    Attributes
    ----------
    chip : Chip 
        The chip to be routed.
    name : str 
        Name of the algorithm.
    """

    def __init__(self, chip: Chip) -> None:
        self.chip = chip
        self.name = "BFSSet"
    
    def preprocessing(self):
        """Hook for optional preprocessing before routing."""
        pass

    def run(self) -> bool:
        """
        Route all nets in the chip using BFS.

        Returns
        -------
        bool
            True if all nets were successfully routed, False otherwise.
        
        """
        self.chip.networks.clear()
        self.chip.cost.clear()
        self.chip.occupied_edges.clear()
        self.preprocessing() # passes by default 

        for start, end in self.chip.netlist:
            path = self.route(start, end)
            if path is None:
                return False
            self.store_net(start, end, path)
            # print( 'type self.chip.cost: ',type(self.chip.cost))
            self.chip.cost.append(self.chip.check_cost())
        return True

    def store_net(self, start: Coordinate, end: Coordinate, path: List[Coordinate]) -> None:
        """
        Stores the edges of the new netline in occupied_edges

        Arguments
        ---------
        start : tuple
            Starting coordinate of the netline (x, y, z).
        end : tuple
            Ending coordinate of the netline (x, y, z).
        path : list of tuples
            Full list of coordinates forming the routed path.
        
        """
        gateA_id = self.chip.gatedict_reversed[start]
        gateB_id = self.chip.gatedict_reversed[end]
        self.chip.networks[(gateA_id, gateB_id)] = path
        for a, b in zip(path, path[1:]):
            self.chip.occupied_edges.add(Edge(a, b))
            self.chip.occupied_edges.add(Edge(b, a))

    def route(self, start: Coordinate, goal: Coordinate) -> Optional[List[Coordinate]]:
        """
        Returns shortest path between start and goal.

        Arguments
        ---------
        coord : tuple
            Starting coordinate (x, y, z).
        goal : tuple
            Target coordinate (x, y, z).

        Returns
        -------
        path : list of tuples
            List of coordinates forming the path from start to goal.
        None
            If no valid path is found.
        
        """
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
        """
        Generate all valid neighbouring edges from coord.

        Arguments
        ---------
        coord : tuple
            Starting coordinate (x, y, z).
        goal : tuple
            Target coordinate (x, y, z).

        Returns
        -------
        neighbours : list of Edge instances 
            list of all valid neighbouring edges
    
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

            neighbours.append(edge)

        return neighbours
    
# -------------------------------------------
# BFS with Landing Zones heuristic
# -------------------------------------------

class BFSSetLz(BFSSet): # inherits the BFS algorithm
    """
    BFS router with Landing Zone heuristic in preprocessing.
    Assigns landing zones to gates and modifies the netlist accordingly to simplify routing.

    Attributes
    ----------
    chip : Chip 
        The chip to be routed.
    name : str 
        Name of the algorithm.
    """
    def __init__(self, chip: Chip):
        super().__init__(chip)
        self.name = "BFSSetLz"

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
        """
        Stores the edges of the new netline in occupied_edges

        Arguments
        ---------
        start : tuple
            Starting landing zone coordinate (not the original gate).
        end : tuple
            Ending landing zone coordinate (not the original gate).
        path : list of tuples
            Path coordinates between start and end, excluding landing zone edges.

        """

        gateA_id = self.chip.lz_info[start]['original_gateID']
        gateB_id = self.chip.lz_info[end]['original_gateID']

        # adding the landing lanes to the path (and they have already been added to occupied edges)
        starting_lane = self.chip.lzcoord_to_lane[start]
        ending_lane = self.chip.lzcoord_to_lane[end]

        # when adding a path, we need to add the extra landing-zone edges as well 
        ext_path = [starting_lane.start] + [starting_lane.end] + path + [ending_lane.end] + [ending_lane.start]

        # strictly, this is not necessary, because the preprocessor already stores the occupied edges of landing zones
        for a, b in zip(path, path[1:]):
            self.chip.occupied_edges.add(Edge(a, b))
            self.chip.occupied_edges.add(Edge(b, a))
        self.chip.occupied_edges.add(starting_lane)
        self.chip.occupied_edges.add(ending_lane)


        self.chip.networks[(gateA_id, gateB_id)] = ext_path

    
    # try it many times, because the landing zones are appointed at random to the gates 
    def run(self) -> bool:
        """
        Route all nets in the chip using BFS.

        Returns
        -------
        bool
            True if all nets were successfully routed, False otherwise.
        
        """
        max_netlines_found = 0
        best_networks = None
        best_costs = None

        trials = 1
        original_netlist = list(self.chip.netlist)

        for i in range(trials):
            # reset everything 
            self.chip.netlist = list(original_netlist)
            self.chip.networks.clear()
            self.chip.cost.clear()
            self.chip.occupied_edges.clear()
            self.chip.lz_info.clear()
            self.chip.connection_lanes = {}
            self.chip.lzcoord_to_lane = {}

            # start preprocessing 
            self.preprocessing() # passes by default 

            # run trial 
            skip_trial = False 
            for start, end in self.chip.netlist:
                path = self.route(start, end)

                if path is None:
                    skip_trial = True 
                    break 
                
                self.store_net(start, end, path)
                self.chip.cost.append(self.chip.check_cost())

            if skip_trial: 
                continue # continue to next trial, since it's no valid attempt 
            
            # score the valid attempt
            routed = len(self.chip.networks)
            if routed > max_netlines_found:
                max_netlines_found = routed
                # deep copy so we don’t overwrite it next loop
                best_networks = dict(self.chip.networks)
                best_costs    = list(self.chip.cost)

            
            if max_netlines_found > (len(self.chip.netlist) - 4):
                print("We found all gates!")
                print(f"The amount of netlines found is {len(self.chip.networks)} of the total of {len(self.chip.netlist)}\n")

                break 

        if best_networks is None: 
            print("We couldn't find any completely valid routing for this chip.")
            return False
        
        self.chip.networks = best_networks
        self.chip.cost = best_costs
        print("We found all gates!")
        print(f"Cost: {self.chip.cost}")

        return True

# -------------------------------------------
# BFS with Landing Zones + Density heuristic
# -------------------------------------------

class BFSSetLzDensity(BFSSetLz): # inherits the BFS landing zones algorithm
    """
    BFS router with Landing zones preprocessing combined with net ordering based on density.
    After assigning landing zones, it reorders the netlist to prioritize dense regions.

    Attributes
    ----------
    chip : Chip 
        The chip to be routed.
    name : str 
        Name of the algorithm.
    """

    def __init__(self, chip: Chip):
        super().__init__(chip)
        self.name = "BFSSetLzDensity"

    def preprocessing(self):
        """Assign landing zones and reorder netlist using density heuristic."""

        super().preprocessing()
        dens = Density(self.chip)
        dens.define_boxes()
        self.chip.netlist = dens.reorder_netlist_by_density()

# -------------------------------------------
# BFS with Landing Zones + Neighbourhood Density heuristic
# -------------------------------------------

class BFSSetLzNeighbourhood(BFSSetLz): # inherits the BFS landing zones algorithm
    """
    BFS router with Landing zone preprocessing combined with neighbourhood scoring Heuristic.
    Prioritizes nets based on how locally clustered their connections are.
    
    Attributes
    ----------
    chip : Chip 
        The chip to be routed.
    name : str 
        Name of the algorithm.
    """

    def __init__(self, chip: Chip):
        super().__init__(chip)
        self.name = "BFSSetLzNeighbourhood"

    def preprocessing(self):
        """Assign landing zones and reorder netlist using neighbourhood heuristic."""

        super().preprocessing()
        hood = NeighborhoodDensity(self.chip)
        hood.define_neighbourhoods()
        self.chip.netlist = hood.reorder_netlist()

# -------------------------------------------
# BFS with Landing Zones heuristic plus antenna's 
# -------------------------------------------

class BFSSetLzPlus(BFSSetLz): # inherits the BFS landing zones algorithm
    """
    BFS router with multi-edge antenna extensions on landing zones.
    Enables gates to connect via longer landing lanes ("antennas"), useful for crowed areas in chips.

    Attributes
    ----------
    chip : Chip 
        The chip to be routed.
    name : str 
        Name of the algorithm.
    """

    def __init__(self, chip: Chip):
        super().__init__(chip)
        self.name = f"BFSSetLzPlus"

    def preprocessing(self):
        """Override the default preprocessing before routing."""

        pre = LandingZonePreprocessor_Plus(self.chip)
        pre.count_connections()
        pre.count_available_edges()
        pre.choose_landing_zones()
        new_nl = pre.assign_landing_zones()
        self.chip.netlist = new_nl


    def store_net(self, start, end, path):
        """
        Override default storing of nets of BFS_lz, to handle combinations of edges, 
        instead of only edge objects (single landing zones).

        Arguments
        ---------
        start : tuple
            Starting landing zone coordinate (not the original gate).
        end : tuple
            Ending landing zone coordinate (not the original gate).
        path : list of tuples
            Path coordinates between start and end, excluding landing zone edges.

        """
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
                self.chip.occupied_edges.add(edge)

        # save the coordinate sequence
        self.chip.networks[(gateA_id, gateB_id)] = coords
