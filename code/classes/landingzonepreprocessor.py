from typing import List, Tuple, Dict, Set
import random
from code.classes.chip_class import Chip
from code.classes.edge_class import Edge

# -------------------------------------------------------------
# 1. LZ Preprocessor without antenna's 
# -------------------------------------------------------------

class LandingZonePreprocessor():
    """
    Routing strategy that assigns random 'landing zones' near gates and ignores occupied edges.
    Intended to reduce congestion by rerouting nets to adjacent free tiles.
    This preprocesses a chip's netlist. 

    ------------------------------------------------
    NB: Algorithms, by default, store networks in a networks dict, with k: gate id's, v: coordinate paths. 
    however, if you use lz-preprocessing, this needs to be manually overriden, 
    by getting gate id's from self.chip.lz_info, in order to avoid issues with missing gates. 

    Also, hooks need to be created in the algorithms: 
        - see the BFS with landing zones variant (in the same BFS document) as an example for how to do this. 
        - inherit all the rest of the algorithm's methods and attributes as a subclass
        - define separate preprocessing empty module
        - call it in run() BEFORE looping through the netlist
        - don't call it in the init 
    """
    def __init__(self, chip: Chip): 
        self.chip = chip 
        self.name = 'LandingZonePreprocessor'

    def count_connections(self) -> Dict[Tuple[int, int, int], int]:
        """
        Count total number of netlist connections per gate (incoming + outgoing).
        Returns a dictionary mapping gate coordinates to connection counts.
        """
        self.number_of_connections: Dict[Tuple[int, int, int], int] = {}

        for coordA, coordB in self.chip.netlist:
            self.number_of_connections[coordA] = self.number_of_connections.get(coordA, 0) + 1
            self.number_of_connections[coordB] = self.number_of_connections.get(coordB, 0) + 1

        for coord in self.chip.gatelist_reversed.keys():
            self.number_of_connections.setdefault(coord, 0)
        
        # optional for debugging later 
        return self.number_of_connections

    def count_available_edges(self) -> Dict[Tuple[int, int, int], Dict[str, object]]:
        """
        Count all free (non-gate) adjacent edges per gate.
        Returns a dictionary mapping each gate coordinate to its available neighbor edges.
        """
        W, H, L = self.chip.dimensions

        deltas = [(-1, 0, 0), (1, 0, 0),
                  (0, -1, 0), (0, 1, 0),
                  (0, 0, 1)]

        for gate_coord in self.chip.gatelist_reversed:
            x, y, z = gate_coord
            neighbours: Set[Edge] = set()

            for dx, dy, dz in deltas:
                end = (x + dx, y + dy, z + dz)
                edge = Edge(gate_coord, end)

                if not (0 <= end[0] < W and 0 <= end[1] < H and 0 <= end[2] < L):
                    continue
                if end in self.chip.gatelist.values():
                    continue

                neighbours.add(edge)

            # dictionary will store, per gate, what its (shared) neighbours are, i.e., what the landing zone is 
            self.chip.lz_info[gate_coord] = {
                'coordinates': neighbours, # edge objects 
                'count': len(neighbours), # number of neighbours
                'shared_neighbours_count': 0,
                'shared_neighbours_coords': set(),
                'original_gateID': None,
                'assigned_lane': None,
            }

        lz_info = self.chip.lz_info
        return lz_info

    def choose_landing_zones(self):
        """Pick a landing zone (can be multiple edges) for each gate. 
        Actually assigning the landing zones is passed to another function.
        By default, this is a random procedure, so calling it multiple times
        will give different results (with different associated costs)."""

        for coordA, coordB in self.chip.netlist:             
                
                valid_neighboursA = self.chip.lz_info[coordA]['coordinates'] # list of edge objects
                valid_neighboursB = self.chip.lz_info[coordB]['coordinates'] # list of edge objects
            
                assert valid_neighboursA, "Gate A does not seem to have valid landing zones, so this chip seems impossible..."
                assert valid_neighboursB, "Gate B does not seem to have valid landing zones, so this chip seems impossible..."

                # landing lanes can later be generalized 
                landing_lane_A = random.choice(list(valid_neighboursA)) # is an edge object
                landing_lane_B = random.choice(list(valid_neighboursB)) # is an edge object

                # add info to dictionary, landing lanes can be multiple edges as well (lists of edge objects)
                self.chip.lz_info[coordA]['assigned_lane'] = landing_lane_A
                self.chip.lz_info[coordB]['assigned_lane'] = landing_lane_B

        lz_info = self.chip.lz_info
        return lz_info

    
    def assign_landing_zones(self): 
        """Actually assign the landing zones to each gate."""

        # make copy and clear original netlist  
        original_netlist = list(self.chip.netlist)
        self.chip.netlist = [] 
        for coordA, coordB in original_netlist:   

                # already occupy the edges
                landing_lane_A = self.chip.lz_info[coordA]['assigned_lane']
                landing_lane_B = self.chip.lz_info[coordB]['assigned_lane']
                self.chip.occupied_edges.append(landing_lane_A)
                self.chip.occupied_edges.append(landing_lane_B)

                # change the target destinations in the netlist 
                new_coordA = landing_lane_A.end # edge is defined with gate as starting point (see above)
                new_coordB = landing_lane_B.end # edge is defined with gate as starting point (see above) 
                self.chip.netlist.append((new_coordA, new_coordB))

                # add new landing lonze coords to dictionary
                for newcoord in [new_coordA, new_coordB]:
                    if newcoord not in self.chip.lz_info:
                        self.chip.lz_info[newcoord] = {
                            'coordinates': set(),
                            'count': 0,
                            'shared_neighbours_count': 0,
                            'shared_neighbours_coords': set(),
                            'original_gateID': None,
                            'assigned_lane': None
                        }
                
                # update mapping to avoid looking up coordinates for gates that don't exist 
                gateID_A = self.chip.gatelist_reversed[coordA]
                gateID_B = self.chip.gatelist_reversed[coordB]
                self.chip.lz_info[new_coordA]['original_gateID'] = gateID_A
                self.chip.lz_info[new_coordB]['original_gateID'] = gateID_B 

                # updated assigned landing lanes for later lookup (so that we can lay the final edges)
                self.chip.lz_info[new_coordA]['assigned_lane'] = landing_lane_A
                self.chip.lz_info[new_coordB]['assigned_lane'] = landing_lane_B

        # for debugging later 
        new_netlist = self.chip.netlist
        return new_netlist 
        



# -------------------------------------------------------------
# 2. LZ Preprocessor with Antenna's 
# -------------------------------------------------------------



class LandingZonePreprocessor_Plus(LandingZonePreprocessor): # inherits the normal LZ preprocessor 
    
    def __init__(self, chip: Chip):
        super().__init__(chip)
        self.name = 'LandingZonePreprocessor_plus'


    def count_available_edges(self) -> Dict[Tuple[int, int, int], Dict[str, object]]:
        """
        Count all free (non-gate) adjacent edges per gate.
        Returns a dictionary mapping each gate coordinate to its available neighbor edges.
        """
        W, H, L = self.chip.dimensions

        deltas = [(-1, 0, 0), (1, 0, 0),
                  (0, -1, 0), (0, 1, 0),
                  (0, 0, 1)]

        for gate_coord in self.chip.gatelist_reversed:
            x, y, z = gate_coord
            # neighbours now a set of antennas (routes)
            neighbours: Set[Tuple[Edge]] = set()

            for dx, dy, dz in deltas:
                end = (x + dx, y + dy, z + dz)
                edge = Edge(gate_coord, end)

                if not (0 <= end[0] < W and 0 <= end[1] < H and 0 <= end[2] < L):
                    continue
                if end in self.chip.gatelist.values():
                    continue

                # adding antennas to all valid landing zones
                # choosing antenna-length at random
                # antennas start with a valid neighbour (landing zone)
                antenna = [edge]

                # now, we add the antenna of length 1-7 to that landing zone 
                ant_length = random.randint(1, 7)
                ant_coord = end
                for i in range(ant_length):
                    next_coord = (ant_coord[0], ant_coord[1], ant_coord[2] + 1)
                    if not (0 <= next_coord[2] < L):
                        break
                    ant_edge = Edge(ant_coord, next_coord)
                    antenna.append(ant_edge)
                    ant_coord = next_coord

                # convert list to tuples so that we can add it to the set 
                antenna = tuple(antenna)
                neighbours.add(antenna)

            # dictionary will store, per gate, what its (shared) neighbours are, i.e., what the landing zone is 
            self.chip.lz_info[gate_coord] = {
                'coordinates': neighbours, # edge objects 
                'count': len(neighbours), # number of neighbours
                'shared_neighbours_count': 0,
                'shared_neighbours_coords': set(),
                'original_gateID': None,
                'assigned_lane': None,
            }

        lz_info = self.chip.lz_info
        return lz_info

    def assign_landing_zones(self): 
        """Actually assign the landing zones to each gate."""

        # make copy and clear original netlist  
        original_netlist = list(self.chip.netlist)
        self.chip.netlist = [] 
        for coordA, coordB in original_netlist:   

                # already occupy the edges
                landing_lane_A = self.chip.lz_info[coordA]['assigned_lane']
                landing_lane_B = self.chip.lz_info[coordB]['assigned_lane']

                for e in landing_lane_A:
                    self.chip.occupied_edges.append(e)
                for e in landing_lane_B:
                    self.chip.occupied_edges.append(e)

                # change the target destinations in the netlist 
                new_coordA = landing_lane_A[-1].end
                new_coordB = landing_lane_B[-1].end

                self.chip.netlist.append((new_coordA, new_coordB))

                # add new landing lonze coords to dictionary
                for newcoord in [new_coordA, new_coordB]:
                    if newcoord not in self.chip.lz_info:
                        self.chip.lz_info[newcoord] = {
                            'coordinates': set(),
                            'count': 0,
                            'shared_neighbours_count': 0,
                            'shared_neighbours_coords': set(),
                            'original_gateID': None,
                            'assigned_lane': None
                        }
                
                # update mapping to avoid looking up coordinates for gates that don't exist 
                gateID_A = self.chip.gatelist_reversed[coordA]
                gateID_B = self.chip.gatelist_reversed[coordB]
                self.chip.lz_info[new_coordA]['original_gateID'] = gateID_A
                self.chip.lz_info[new_coordB]['original_gateID'] = gateID_B 

                # updated assigned landing lanes for later lookup (so that we can lay the final edges)
                self.chip.lz_info[new_coordA]['assigned_lane'] = landing_lane_A
                self.chip.lz_info[new_coordB]['assigned_lane'] = landing_lane_B

        # for debugging later 
        new_netlist = self.chip.netlist
        return new_netlist 