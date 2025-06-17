from typing import List, Dict, Tuple
import random 

Coordinate = Tuple[int, int, int]
Edge = Tuple[Coordinate, Coordinate]

class Chip: 
    "A class representing a chip."

    def __init__(self, dimensions, netlist: List[Tuple[int, int]], gatelist: Dict[int, Coordinate]):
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
        self.gatelist = gatelist

        # dict with key: coordinates and values: ID's (for later look-up)
        self.gatelist_reversed = {v: k for k, v in self.gatelist.items()}
        self.netlist = []

        for net in netlist:
            new_net = [] 
            
            for gate in net: 
                id_value = self.gatelist[gate]
                new_net.append(id_value)

            self.netlist.append(new_net)

        # Initialize the networks as an empty dictionary
        # Networks will be used to hold routes between gates
        # Is a dictionary with key: gate-ID's and value: lists of coordinates. 
        self.networks = {}

        # Initialize the occupied edges as an empty set
        # This set will be used to track edges that are already occupied by routes    
        # Edges are represented as pairs of coordinates (x1, y1, x2, y2)
        # where (x1, y1) and (x2, y2) are the coordinates of the endpoints of the edge
        self.occupied_edges = []
        self.non_occupied_edges = []

        # Initialize the cost as an empty list
        # This list will be used to track the cost of routing each net in the netlist
        self.cost = []

    def count_coordinate_occupancy(self):
        """
        Returns a dictionary with coordinates as keys and the number of times
        each coordinate is occupied by a line segment as values.
        """
        occupancy = {}
        for route in self.networks.values():
            for coord in route:
                occupancy[tuple(coord)] = occupancy.get(tuple(coord), 0) + 1
        return occupancy
    
    def check_cost(self) -> int:
        "Calculates the total cost of routing all nets in the netlist. "
        "Use this method to check the cost after routing between two gates in the netlist."
        "Use this to see when the routing algorithm is succesfull or not."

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
        for count in occupancy.values():
            if count > 1:
                total_cost += 300 * (count - 1)

        return total_cost

    def get_cost_path(self):
        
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