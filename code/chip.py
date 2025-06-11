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
        self.netlist = []

        for net in netlist:
            new_net = [] 
            
            for gate in net: 
                id_value = self.gatelist[gate]
                new_net.append(id_value)

            self.netlist.append(new_net)


        # Initialize the networks as an empty list
        # Networks will be used to hold routes between gates
        # Networks contain lists of coordinates, representing the path between gates in the netlist
        self.networks = []

        # Initialize the occupied edges as an empty set
        # This set will be used to track edges that are already occupied by routes    
        # Edges are represented as pairs of coordinates (x1, y1, x2, y2)
        # where (x1, y1) and (x2, y2) are the coordinates of the endpoints of the edge
        self.occupied_edges = []

        # Initialize the cost as an empty list
        # This list will be used to track the cost of routing each net in the netlist
        self.cost = []


    def count_coordinate_occupancy(self):
        """
        Returns a dictionary with coordinates as keys and the number of times
        each coordinate is occupied by a line segment as values.
        """
        occupancy = {}
        for route in self.networks:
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
        for net in self.networks:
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

# --------------------------------------------------------------------
## Functions Camille 
# --------------------------------------------------------------------


    def loop_over_netlist(self):
        """
        Function that loops over al the netlines that have to be made. It applies the make_netline 
        function to make the line and saves the netline in the network list. Next, it calculates the 
        cost function after each new line that is made and append this cost to cost list. 
        """

        for i in range(len(self.netlist)): 

            # Saves the coords of the start and end gate for this netline in a tuple
            tuple_both_gates = self.netlist[i]
            start, end = tuple_both_gates

            # Uses the function to make the netline between these specfiic gates 
            netline = self.make_netline(start, end)
            # Saves the netline in the network list
            self.networks.append(netline)

            # Checks the cost function after making this netline 
            new_cost = self.check_cost()
            # Appends new cost to the cost list 
            self.cost.append(new_cost)


    
    def make_netline(self, start, end, n = 10000):
        """
        This function makes a netline by repeating taking a step using the step function, 
        untill the start position is the same as the end position. n is set by default, and decides 
        how many times we try to make this step, untill we find a step that is valid and not None. 
        Returns every step as a complete netline from start to end, with the coords of each step in a list. 
        """
        # Sets a empy list to save al the steps as a list containing list with coords [x, y, z]
        netline = [start]

        # Sets a parameter to check if the end goal is reached 
        goal_reached = False
        counter = 0 
        step = None
        current_coord = start

        # Repeats a step untill the end goal is reached
        while not goal_reached: 
            step = None
            # Repeats a step untill a valid step is found and counter is not reached 
            while step == None and counter < n:  
                step = self.make_step(current_coord, end)
                counter += 1 
       
            # Saves step in the netline list
            netline.append(step)
            # Append the new step to the occupied_edges
        
            tuple_edge = (current_coord, tuple(step))
            self.occupied_edges.append(tuple_edge) # we saved this only one way 

            # Updates to new current location after a step was made 
            current_coord = tuple(step) 

            # End goal is reached when start has the same coords as end
            if tuple(current_coord) == tuple(end):
                goal_reached = True 

        return netline


    def get_direction(self, current_coord, end, dimension):
        """
        This fucntion gets the correct direction the current_coord has to move in to go to the 
        end gate. Returns the direction. 
        """
        if current_coord[dimension] < end[dimension]: 
            direction = 1 
        elif current_coord[dimension] > end[dimension]: 
            direction = -1 
        else: 
            direction = 0 

        return direction

    def check_step(self,current_coord, step):
        """
        This function checks if the edge between the current_coord and step, is already ocuupied. 
        If not, it returns True, otherwise it returns False. 
        """
        return True

    def make_step(self, current_coord, end):
        """
        First it checks if the step already has the correct end x and y coords, then it only 
        has to move down to the gate. if this is not the case, it will try to make a step in 
        the x or y dimension, if that is not posible it tries to move up in the z dimension. 
        if no there is no possible step in all of the 3 dimensions, the function will return step = None 
        Otherwise it returns the coords of the next step in a list of coords [x, y, z].  
        """
        step = None
    
        # Check if the line only has to move down in z dimension 
        if current_coord[0] == end[0] and current_coord[1] == end[1]:
            # Set dimension to z dimension 
            dimension = 2 
            # make the direction go down  
            direction = -1 
            step = list(current_coord)
            step[dimension] += direction

            # check if we can make this step with the current constraints 
            if self.check_step(current_coord, step): 
                return step 
            else: 
                step = None 


        # Decide randomly to either move in x or y dimension with an equal probability 
        dimension = random.choice([0, 1])
        # Get direction to move in for this dimension
        direction = self.get_direction(current_coord, end, dimension) 

        # Makes sure that the step is only taken if it has to move in this direction. If the direction is zero, try to move on other dimension 
        if direction != 0: 
            # If the direction is not zero, try to make a step
            step = list(current_coord)
            step[dimension] += direction

            # check if we can make this step with the current constraints 
            if self.check_step(current_coord, step): 
                return step 
            else: 
                step = None 

    
        if step == None: 
            # Change dimension
            dimension = (dimension - 1)**2 
            # Get direction for new dimension
            direction = self.get_direction(current_coord, end, dimension) 

            # Makes sure that the step is only taken if it has to move in this direction. If the direction is zero, try to move on other dimension 
            if direction != 0: 
            # If the direction is not zero, try to make a step
                step = list(current_coord)
                step[dimension] += direction

                # check if we can make this step with the current constraints 
                if self.check_step(current_coord, step): 
                    return step 
                else: 
                    step = None 

        # last try to make a step in z dimension 
        if step == None:
            # Set dimension to z dimension 
            dimension = 2 
            # make the direction go up  
            direction = 1 

            # check if we can make this step with the current constraints
            if current_coord[dimension] <=  6:
                step = list(current_coord)
                step[dimension] += direction
                
                if self.check_step(current_coord, step): 
                    return step 
        
        # If non of this is possible 

    def step_and_check(self, )


