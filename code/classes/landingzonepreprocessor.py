"""Preprocessing utilities for assigning landing zones to nets.

Classes
-------
LandingZonePreprocessor
    Processing normal landing zones. 
LandingZonePreprocessorPlus
    Able to handle series of edges (antennas).
"""

from typing import Tuple, Dict, Set
import random
from code.classes.chip import Chip
from code.classes.edge import Edge

# -------------------------------------------------------------
# 1. LZ Preprocessor without antenna's 
# -------------------------------------------------------------

class LandingZonePreprocessor():
    """Assign landing zones to nets prior to routing.

    Attributes
    ----------
    chip : Chip
        Chip instance whose netlist will be preprocessed.
    name : str
        Name used when reporting the preprocessing step.
    number_of_connections : dict
        Mapping of gate coordinates to the number of connected nets. Created by
        :meth:`count_connections`.
    """
    def __init__(self, chip: Chip): 
        self.chip = chip 
        self.name = 'LandingZonePreprocessor'

    def count_connections(self) -> Dict[Tuple[int, int, int], int]:
        """
        Count total number of netlist connections per gate.

        Returns
        -------
        number_of_connections : dict
            Mapping from gate coordinate (x, y, z) to its connection count.
        """
        self.number_of_connections: Dict[Tuple[int, int, int], int] = {}

        for coordA, coordB in self.chip.netlist:
            self.number_of_connections[coordA] = self.number_of_connections.get(coordA, 0) + 1
            self.number_of_connections[coordB] = self.number_of_connections.get(coordB, 0) + 1

        for coord in self.chip.gatedict_reversed.keys():
            self.number_of_connections.setdefault(coord, 0)
        
        # optional for debugging later 
        return self.number_of_connections

    def count_available_edges(self) -> Dict[Tuple[int, int, int], Dict[str, object]]:
        """
        Count all free adjacent edges for each gate.

        Returns
        -------
        lz_info : dict
            Mapping from gate coordinate to a dict with keys:
            - 'coordinates': set of Edge objects
            - 'count': number of available edges
            - 'shared_neighbours_count', 'shared_neighbours_coords',
              'original_gateID', 'assigned_lane'
        """
        W, H, L = self.chip.dimensions

        deltas = [(-1, 0, 0), (1, 0, 0),
                  (0, -1, 0), (0, 1, 0),
                  (0, 0, 1)]

        self.chip.lz_info.clear()

        for gate_coord in self.chip.gatedict_reversed:
            x, y, z = gate_coord
            neighbours: Set[Edge] = set()

            for dx, dy, dz in deltas:
                end = (x + dx, y + dy, z + dz)
                edge = Edge(gate_coord, end)

                if not (0 <= end[0] < W and 0 <= end[1] < H and 0 <= end[2] < L):
                    continue
                if end in self.chip.gatedict.values():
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
        """
        Pick a unique landing zone edge pair for each net.

        Returns
        -------
        connection_lanes : dict
            Mapping from (coordA, coordB) net to (landing_edge_A, landing_edge_B).
        """

        # keep track of which edges have already been claimed per gate
        reserved: Dict[Tuple[int, int, int], Set[Edge]] = {
            gate: set() for gate in self.chip.gatedict_reversed
        }

        # mapping from original connection to the chosen landing edges
        self.chip.connection_lanes: Dict[Tuple[Tuple[int, int, int], Tuple[int, int, int]], Tuple[Edge, Edge]] = {}

        for coordA, coordB in self.chip.netlist:

                valid_neighboursA = [e for e in self.chip.lz_info[coordA]['coordinates'] if e not in reserved[coordA]]
                valid_neighboursB = [e for e in self.chip.lz_info[coordB]['coordinates'] if e not in reserved[coordB]]

                assert valid_neighboursA, "Gate A does not seem to have valid landing zones, so this chip seems impossible..."
                assert valid_neighboursB, "Gate B does not seem to have valid landing zones, so this chip seems impossible..."

                landing_lane_A = random.choice(list(valid_neighboursA))
                landing_lane_B = random.choice(list(valid_neighboursB))

                reserved[coordA].add(landing_lane_A)
                reserved[coordB].add(landing_lane_B)

                self.chip.connection_lanes[(coordA, coordB)] = (landing_lane_A, landing_lane_B)

        return self.chip.connection_lanes

    
    def assign_landing_zones(self):
        """
        Assign the chosen landing zones and update the chip netlist.

        Returns
        -------
        new_netlist : list of tuple
            Updated netlist of landing-zone-coordinates pairs.
        """

        self.chip.lzcoord_to_lane: Dict[Tuple[int, int, int], Edge] = {}

        original_netlist = list(self.chip.netlist)
        self.chip.netlist = []
        for coordA, coordB in original_netlist:

                landing_lane_A, landing_lane_B = self.chip.connection_lanes[(coordA, coordB)]

                if isinstance(self.chip.occupied_edges, list):
                    self.chip.occupied_edges.append(landing_lane_A)
                    self.chip.occupied_edges.append(landing_lane_B)
                else:
                    self.chip.occupied_edges.add(landing_lane_A)
                    self.chip.occupied_edges.add(landing_lane_B)

                new_coordA = landing_lane_A.end
                new_coordB = landing_lane_B.end
                self.chip.netlist.append((new_coordA, new_coordB))

                self.chip.lzcoord_to_lane[new_coordA] = landing_lane_A
                self.chip.lzcoord_to_lane[new_coordB] = landing_lane_B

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
                gateID_A = self.chip.gatedict_reversed[coordA]
                gateID_B = self.chip.gatedict_reversed[coordB]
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
    """Extended preprocessor that creates antenna-like landing zones."""
    def __init__(self, chip: Chip):
        super().__init__(chip)
        self.name = 'LandingZonePreprocessor_plus'


    def count_available_edges(self) -> Dict[Tuple[int, int, int], Dict[str, object]]:
        """
        Count all antenna-based landing zones per gate.

        Returns
        -------
        lz_info : dict
            Mapping from gate coordinate to antenna sets and metadata.
        """
        W, H, L = self.chip.dimensions

        deltas = [(-1, 0, 0), (1, 0, 0),
                  (0, -1, 0), (0, 1, 0),
                  (0, 0, 1)]
        
        self.chip.lz_info.clear()

        for gate_coord in self.chip.gatedict_reversed:
            x, y, z = gate_coord
            # neighbours now a set of antennas (routes)
            neighbours: Set[Tuple[Edge]] = set()

            for dx, dy, dz in deltas:
                end = (x + dx, y + dy, z + dz)
                edge = Edge(gate_coord, end)

                if not (0 <= end[0] < W and 0 <= end[1] < H and 0 <= end[2] < L):
                    continue
                if end in self.chip.gatedict.values():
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
        """
        Assign antenna landing zones and update netlist to final endpoints.

        Returns
        -------
        new_netlist : list of tuple
            Updated netlist of final landing-zone coordinates.
        """

        self.chip.lzcoord_to_lane: Dict[Tuple[int, int, int], Tuple[Edge]] = {}

        original_netlist = list(self.chip.netlist)
        self.chip.netlist = []
        for coordA, coordB in original_netlist:

                landing_lane_A, landing_lane_B = self.chip.connection_lanes[(coordA, coordB)]

                for e in landing_lane_A:
                    if isinstance(self.chip.occupied_edges, list):
                        self.chip.occupied_edges.append(e)
                    else:
                        self.chip.occupied_edges.add(e)
                for e in landing_lane_B:
                    if isinstance(self.chip.occupied_edges, list):
                        self.chip.occupied_edges.append(e)
                    else:
                        self.chip.occupied_edges.add(e)

                # change the target destinations in the netlist
                new_coordA = landing_lane_A[-1].end
                new_coordB = landing_lane_B[-1].end

                self.chip.netlist.append((new_coordA, new_coordB))

                self.chip.lzcoord_to_lane[new_coordA] = landing_lane_A
                self.chip.lzcoord_to_lane[new_coordB] = landing_lane_B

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
                gateID_A = self.chip.gatedict_reversed[coordA]
                gateID_B = self.chip.gatedict_reversed[coordB]
                self.chip.lz_info[new_coordA]['original_gateID'] = gateID_A
                self.chip.lz_info[new_coordB]['original_gateID'] = gateID_B 

                # updated assigned landing lanes for later lookup (so that we can lay the final edges)
                self.chip.lz_info[new_coordA]['assigned_lane'] = landing_lane_A
                self.chip.lz_info[new_coordB]['assigned_lane'] = landing_lane_B

        # for debugging later 
        new_netlist = self.chip.netlist
        return new_netlist 