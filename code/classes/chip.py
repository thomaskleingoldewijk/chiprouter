
from typing import List, Dict, Tuple

Coordinate = Tuple[int, int, int]
Edge = Tuple[Coordinate, Coordinate]

class Chip: 
    "A class represeting a chip."

    def __init__(self, width: int, height: int, layers: int):
        "Initializes a Chip instance with specified dimensions and layers."
        self.width = width
        self.height = height
        self.layers = layers
        self.dimensions = (width, height, layers)

        # Store the gates in a dictionary with gate IDs as keys and gate coordinates as values
        self.gatelist: Dict[int, Coordinate] = {}

        # Initialize the netlist as an empty list
        # The net list will contain tuples of (gate_id_start, gate_id_end)
        # representing connections between gates
        self.netlist: List[Tuple[int, int]] = []

        # Initialize the networks as an empty list
        # Networks will be used to hold routes between gates
        # Networks contain lists of coordinates, representing the path between gates in the netlist
        self.networks = []

        # Initialize the occupied edges as an empty set
        # This set will be used to track edges that are already occupied by routes    
        # Edges are represented as pairs of coordinates (x1, y1, x2, y2)
        # where (x1, y1) and (x2, y2) are the coordinates of the endpoints of the edge
        self.occupied_edges = set()

        # Initialize the cost as an empty list
        # This list will be used to track the cost of routing each net in the netlist
        self.cost = []



# --------------------------------------------------------------------
## Comments of Thomas
# --------------------------------------------------------------------

#1. We should have another class for reading in the data, so that we don't
#have to work with the unstructured data in the chip class.
#One that reads in the data and creates the chip object.

#2. In the end, we should not implement the routing algorithm in the chip class, as we did 
# now, but in a separate class, so that we can easily change the routing algorithm. 

#3. For checking the cost, it might be better (computationally) to check the intersections
# in a different way, for example by using a dictionary to store the line segments, or by storing
# the line segments as a separate class, which stores the coordinates of the endpoints. 

#4. Here is my idea for how we could implement the cost function, but feel free to change it:

   def count_coordinate_occupancy(self, netlist: list) -> dict:
        """
        Returns a dictionary with coordinates as keys and the number of times
        each coordinate is occupied by a line segment as values.
        Input: netlist - list of lists, where each sublist is a route (list of coordinates).
        """
        occupancy = {}
        for route in netlist:
            for coord in route:
                occupancy[coord] = occupancy.get(coord, 0) + 1
        return occupancy

    def check_cost(self) -> int:
        "Calculates the total cost of routing all nets in the netlist. "
        "Use this method to check the cost after routing between two gates in the netlist."
        "Use this to see when the routing algorithm is succesfull or not."

        total_cost = 0
        # Iterate through each network in the networks list
        # Each network represents a route between gates in the netlist
        for net in self.networks:
            # The cost is the number of edges in the route
            total_cost += len(net)

        # Check how many times a coordinate is occupied
        # If it's occupied more than once, it means there is an intersection
        # This means the total cost will increase
        occupancy = self.count_coordinate_occupancy(self.networks)
        for count in occupancy.values():
            if count > 1:
                total_cost += 300 * (count - 1)

        return total_cost