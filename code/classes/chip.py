"""Data structures representing a single routable chip.

Classes: 
- Chip
"""

from typing import List, Dict, Tuple
import random 

Coordinate = Tuple[int, int, int]
Edge = Tuple[Coordinate, Coordinate]

class Chip: 
    """Representation of a routable chip grid.

    Attributes
    ----------
    dimensions : tuple[int, int, int]
        Width, height and layer count of the chip.
    width : int
        Shortcut to ``dimensions[0]``.
    height : int
        Shortcut to ``dimensions[1]``.
    layers : int
        Number of layers available for routing.
    gatedict : dict[int, Coordinate]
        Mapping of gate IDs to their coordinates.
    gatelist : dict[int, Coordinate]
        Alias to ``gatedict`` kept for backwards compatibility.
    gatedict_reversed : dict[Coordinate, int]
        Reverse lookup from coordinates to gate IDs.
    gatelist_reversed : dict[Coordinate, int]
        Alias to ``gatedict_reversed``.
    lz_info : dict
        Landing zone information populated by preprocessors.
    netlist : list[tuple[Coordinate, Coordinate]]
        Netlist translated to coordinate pairs.
    networks : dict
        Routes laid on the chip keyed by connection.
    occupied_edges : list
        Edges currently used by routed nets.
    non_occupied_edges : list
        Edges that are free to use.
    cost : list
        Running cost after each routed net.
    """

    def __init__(self, dimensions, netlist: List[Tuple[int, int]], gatedict: Dict[int, Coordinate]):
        """
        Initializes a Chip instance with specified dimensions.
        Gates are stored in a dictionary with gate IDs as keys and coordinates as values.
        The netlist is a list of tuples, each containing two gate IDs representing a connection.
        """
        width,height,layers = dimensions
        self.dimensions = dimensions

        self.width = width
        self.height = height
        self.layers = layers

        # gatedicts, one of them reversed (k: coords, v: ID's)
        self.gatedict = gatedict
        self.gatelist = self.gatedict
        self.gatedict_reversed = {v: k for k, v in self.gatedict.items()}
        self.gatelist_reversed = self.gatedict_reversed

        # store mapping to landing zones (for later use)
        self.lz_info = {}

        # initialize and format netlist 
        self.netlist: List[Tuple[Coordinate, Coordinate]] = []
        for net in netlist:
            coord_a = self.gatedict[net[0]]
            coord_b = self.gatedict[net[1]]
            self.netlist.append((coord_a, coord_b))

        # Initialize the networks as an empty dictionary
        self.networks = {}

        # Initialize the occupied edges as an empty list
        self.occupied_edges = []
        self.non_occupied_edges = []

        # Initialize the cost as an empty list, tracking cost after routing each net in the netlist 
        self.cost = []


    def count_coordinate_occupancy(self):
        """
        Determine coordnate occupancy.

        Returns
        ----------
        occupancy : dict
            Return a mapping of grid coordinates to occupation counts."""
        occupancy = {}
        for route in self.networks.values():
            for coord in route:
                ct = tuple(coord)
                if ct in self.gatedict_reversed:
                    continue        # skip the gate 
                occupancy[ct] = occupancy.get(ct, 0) + 1
        return occupancy
    
    def check_cost(self) -> int:
        """Calculate the total routing cost of the chip.

        Returns
        -------
        total_cost : int
            Total cost including crossing penalties.
        """

        total_cost = 0
        # Iterate through each network in the networks list
        # Each network represents a route between gates in the netlist
        for net in self.networks.values():
            # The cost is the number of edges in the route
            total_cost += max(len(net) - 1, 0)

        # Check how many times a coordinate is occupied
        # If it's occupied more than once, it means there is an intersection
        # This means the total cost will increase
        occupancy = self.count_coordinate_occupancy()
        for coords, count in occupancy.items():
            if count > 1:
                total_cost += 300 * (count - 1)

        return total_cost

    def get_cost_path(self):
        """Return cost per routed net.

        Returns
        -------
        dict_cost : Dict[int, int]
            Mapping of connection ID to its individual cost.
        """

        dict_cost = {}

        for gate_id, path in self.networks.items():
            cost_path = 0 
            cost_path += max(len(path) - 1, 0) 

            occupancy = {}
            for coord in path:
                occupancy[tuple(coord)] = occupancy.get(tuple(coord), 0) + 1

            for count in occupancy.values():
                if count > 1:
                    cost_path += 300 * (count - 1)

            dict_cost[gate_id] = cost_path

        return dict_cost