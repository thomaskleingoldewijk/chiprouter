"""
Random router with directional fallback strategy

Implements a basic random routing algorithm for connecting gates on a chip. 
The router makes stepwise decisions based on random choices but includes a fallback
system to handle blocked or invalid moves. It prefers to move in the x or y direction 
towards the goal and uses z-layer movement when necessary.

This algorithm avoids occupied edges and gates, but does not guarantee success 
within a specified number of attempts.

Class:
- Random
"""

from typing import List, Dict, Tuple
import random 
from code.classes.chip import Chip 

class Random:
    """
    Random router for Chip with stepwise routing and fallback system.
    The algorithm randomly selects directions to route each net, prioritizing 
    Manhattan-aligned moves. If blocked, it attempts alternative directions or 
    moves up/down layers. Paths are retried up to a maximum number of attempts.

    Attributes
    ----------
    chip : Chip
        The chip instance to be routed.
    name : str
        Name of the algorithm.
    """

    def __init__(self, chip: Chip):
        self.chip = chip
        self.name = "Random"

    def preprocessing(self):
        """Hook for optional preprocessing before routing."""
        pass

    def run(self, max_attempts=1):
        """
        Function that loops over al the netlines that have to be made. It applies the make_netline 
        function to make the line and saves the netline in the network list. Next, it calculates the 
        cost function after each new line that is made and append this cost to cost list. 

        Arguments
        ---------
        max_attempts : int
            Maximum number of routing retries allowed if not all netlines are found.

        Returns
        -------
        bool :
            True if all netlines were successfully routed within max_attempts, False otherwise.
        """
        # optional preprocessing 
        self.preprocessing()

        attempt = 0

        while attempt < max_attempts:
            self.chip.networks.clear()
            self.chip.cost.clear()
            self.chip.occupied_edges.clear()

            i = 0
            success = True

            while i < len(self.chip.netlist):
                # Saves the coords of the start and end gate for this netline in a tuple
                tuple_both_gates = self.chip.netlist[i]
                start, end = tuple_both_gates

                #print(f"I'm trying to connect gate {start} to gate {end}")

                # Uses the function to make the netline between these specfiic gates 
                netline = self.make_netline(start, end)
            
                if netline == None: 
                
                    random.shuffle(self.chip.netlist)
                    attempt += 1
                    success = False
                    break 

                # Saves the netline in the network list
                gateA_id = self.chip.gatedict_reversed[start]
                gateB_id = self.chip.gatedict_reversed[end]
                self.chip.networks[(gateA_id, gateB_id)] = netline

                # Checks the cost function after making this netline 
                new_cost = self.chip.check_cost()
                # Appends new cost to the cost list 
                self.chip.cost.append(new_cost)

                i += 1

            if success:
                print(f"Routing completed in {attempt + 1} attempt(s).")
                return True

        print(f"Failed to route all netlines after {max_attempts} attempts.")
        return False

    
    def make_netline(self, start, end, n = 10):
        """
        This function makes a netline by repeating taking a step using the step function, 
        untill the start position is the same as the end position. n is set by default, and decides 
        how many times we try to make this step, untill we find a step that is valid and not None. 
        Returns every step as a complete netline from start to end, with the coords of each step in a list. 

        Arguments
        ---------
        start : tuple
            Starting coordinate (x, y, z).
        end : tuple
            Target coordinate (x, y, z).
        n : int
            Maximum of retries allowed.

        Returns
        -------
        list of tuples : 
            List of coordinates (x, y, z) forming the routed netline.
        None : 
            If no valid path could be found within n retries.
        """
        # Sets an empy list to save all the steps as a list containing list with coords [x, y, z]
        netline = [start]

        # Sets a parameter to check if the end goal is reached 
        goal_reached = False
        current_coord = start
        counter = 0
        #tellen = 0 
        netline_edges = [] 

        # Repeats a step untill the end goal is reached
        while not goal_reached and counter < n:
            
            step = self.make_step(current_coord, end, netline_edges)
            #print(f"Stepping from {current_coord} to {step}, heading to {end}.")


            # Repeats making the netline n times 
            if step == None: # step == None means our pathfinder got stuck
                #print("could not find an appropiate path")
                step = start
                counter += 1
                netline = [start]
                netline_edges = []
            else: 
                netline.append(step)
                # Append the new step to the netline_edges
                tuple_edge = (current_coord, tuple(step))
                tuple_edge_reversed = (tuple(step), current_coord)
                netline_edges.append(tuple_edge)
                netline_edges.append(tuple_edge_reversed) 

            if counter == n: 
                #print("no possible path for this netlist")
                return None

            # Updates to new current location after a step was made 
            current_coord = tuple(step) 

            # End goal is reached when start has the same coords as end
            if current_coord == tuple(end): # current_coord should not be packed, since it is already a tuple
                goal_reached = True 
                #print('goal reached')

        # occupy edges of whole netline
        for edge in netline_edges: 
            self.chip.occupied_edges.append(edge)
    
        return [tuple(coord) for coord in netline]



    def get_direction(self, current_coord, end, dimension):
        """
        This fucntion gets the correct direction the current_coord has to move in to go to the 
        end gate. Returns the direction. 

        Arguments
        ---------
        current_coord : tuple
            Current coordinate (x, y, z).
        end : tuple
            Target coordinate (x, y, z).
        dimension : int
            Axis index (0 for x, 1 for y, 2 for z).

        Returns
        -------
        direction : int
            Direction of movement: -1, 0, or 1.
        """
        if current_coord[dimension] < end[dimension]: 
            direction = 1 
        elif current_coord[dimension] > end[dimension]: 
            direction = -1 
        else: 
            direction = 0 

        return direction

    def is_within_bounds(self, coord):
        """
        Checks whether a coordinate is within the chip boundaries.

        Arguments
        ---------
        coord : tuple
            Coordinate to check (x, y, z).

        Returns
        -------
        bool : 
            True if the coordinate lies within Chip grid bounds, False otherwise.
        """
        x, y, z = coord
        width, height, layers = self.chip.dimensions
        return 0 <= x < width and 0 <= y < height and 0 <= z < layers

    def check_step(self,current_coord, step, end, netline_edges):
        """
        This function checks if the edge between the current_coord and step, is already ocuupied. 
        If not, it returns True, otherwise it returns False. 

        Arguments
        ---------
        current_coord : tuple
            Current position (x, y, z).
        step : list
            Next step to validate [x, y, z].
        end : tuple
            Target gate coordinate (x, y, z).
        netline_edges : list of tuples
            Already-used edges in the current netline to avoid re-use.

        Returns
        -------
        bool : 
            True if the step is valid, False otherwise.
        """

        step_tuple = (current_coord, tuple(step))
        
        if step_tuple in self.chip.occupied_edges or step_tuple in netline_edges: 
            return False

        if tuple(step) in self.chip.gatedict.values() and tuple(step) != tuple(end): 
            return False

        if not self.is_within_bounds(step): 
            return False

        return True

    def make_step(self, current_coord, end, netline_edges):
        """
        First it checks if the step already has the correct end x and y coords, then it only 
        has to move down to the gate. if this is not the case, it will try to make a step in 
        the x or y dimension, if that is not posible it tries to move up in the z dimension. 
        if no there is no possible step in all of the 3 dimensions, the function will return step = None 
        Otherwise it returns the coords of the next step in a list of coords [x, y, z]. 
        
        Arguments
        ---------
        current_coord : tuple
            Current position (x, y, z).
        end : tuple
            Target gate coordinate (x, y, z).
        netline_edges : list of tuples
            Already-used edges in the current netline to avoid re-use.

        Returns
        -------
        step : list
            Next coordinate as [x, y, z] if a valid step is found.
        None
            If no valid step can be made.
        """
    
        step = None
        
    
        # Check if the line only has to move down in z dimension
        if current_coord[0] == end[0] and current_coord[1] == end[1]:
            dimension = 2
            step = list(current_coord)
            step[dimension] -= 1

            # Attempt to go down if the edge is free
            if self.check_step(current_coord, step, end, netline_edges):
                return step

            # If unable to descend, try a horizontal fallback move
            for dim in (0, 1):
                for direction in (-1, 1):
                    candidate = list(current_coord)
                    candidate[dim] += direction
                    if self.check_step(current_coord, candidate, end, netline_edges):
                        return candidate

        # Decide randomly to either move in x or y dimension with an equal probability 
        dimension = random.choice([0, 1])
        # Get direction to move in this dimension
        direction = self.get_direction(current_coord, end, dimension) 

        # Makes sure that the step is only taken if it has to move in this direction. If the direction is zero, try to move on other dimension 
        if direction != 0: 
            # If the direction is not zero, try to make a step
            step = list(current_coord)
            step[dimension] += direction

            # check if we can make this step with the current constraints 
            if self.check_step(current_coord, step, end, netline_edges): 
                #print(f"Try x or y randomly")
                return step 
    
        # Change dimension
        dimension = (dimension - 1)**2 
        # Get direction for new dimension
        direction = self.get_direction(current_coord, end, dimension) 

        # try to make a step
        step = list(current_coord)
        step[dimension] += direction

        # check if we can make this step with the current constraints 
        if self.check_step(current_coord, step, end, netline_edges):
            #print(f"Try the other (from x or y)")
            return step 

        # Set dimension to z dimension 
        dimension = 2 
        # make the direction go up  
        direction = 1 

        # check if we can make this step with the current constraints
        step = list(current_coord)
        step[dimension] += direction
                
        if self.check_step(current_coord, step, end, netline_edges): 
            #print(f"Try up")
            return step 
        
        # try to go down
        direction = -1 
        step = list(current_coord)
        step[dimension] += direction

        if self.check_step(current_coord, step, end, netline_edges):
            #print(f"Try down")
            return step 

        # try to move in opposite direction 

        # Decide randomly to either move in x or y dimension with an equal probability 
        dimension = random.choice([0, 1])
        # Get direction to move in for this dimension
        direction = - (self.get_direction(current_coord, end, dimension)) 

        # try to make a step
        step = list(current_coord)
        step[dimension] += direction

        # check if we can make this step with the current constraints 
        if self.check_step(current_coord, step, end, netline_edges):
            #print(f"Try wrong way") 
            return step 
    
        # Change dimension
        dimension = (dimension - 1)**2 
        # Get direction for new dimension
        direction = - (self.get_direction(current_coord, end, dimension)) 

        # try to make a step
        step = list(current_coord)
        step[dimension] += direction

        # check if we can make this step with the current constraints 
        if self.check_step(current_coord, step, end, netline_edges):
            #print(f"Try wrong way") 
            return step 

        step = None 
        return step
