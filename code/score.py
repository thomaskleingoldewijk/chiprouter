import random
def score(data):
    return random.random()


def loop_over_netlist(self):
    """
    Function that loops over al the netlines that have to be made. It applies the make_netline function to make the line and saves
    the netline in the network list. Next, it calculates the cost function after each new line that is made and append this cost to
    cost list. 
    """

    for i in self.netlist: 

        # Saves the coords of the start and end gate for this netline in a tuple
        coords_both_gates = self.netlist[i]
        start, end = coords_both_gates

        # Uses the function to make the netline between these specfiic gates 
        netline = make_netline(start, end)
        # Saves the netline in the network list
        self.network.append(netline)

        # Checks the cost function after making this netline 
        new_cost = check_cost()
        # Appends new cost to the cost list 
        self.cost.append(new_cost)


def make_netline(self, start, end, n = 10000):
    """
    This function makes a netline by repeating taking a step using the step function, untill the start position is the same as the 
    end position. 
    Returns every step as a complete netline from start to end, with the coords of each step in a list. 
    """
    # Sets a empy list to save al the steps 
    netline = []

    # Sets a parameter to check if the end goal is reached 
    goal_reached = False
    counter = 0 
    step = None
    current_coord = start

    while not goal_reached: 
        # Repeats a step untill the end goal is reached
        while step == None and counter < n:  
            step = step(current_coord, end)
            counter += 1 
       
        # Saves step in the netline list
        netline.append(step)
        # Updates to new current location after a step was made 
        current_coord = step 

        # End goal is reached when start has the same coords as end
        if start == end:
            goal_reached = True 

    return netline

def step(self, current_coord, end):
    """
    Returns the coords of the next step. 
    """
    # Check if the line only has to move down in z dimension 
    if current_coord[0] == end[0] and current_coord[1] == end[0]:
        # Set dimension to z dimension 
        dimension = 2 
        # make the direction go down  
        direction = 1 
        step = current_coord[dimension] += direction

        # check if we can make this step with the current constraints 
        if check_step: 
            return step 
        else: 
            step = None 


    # Decide randomly to either move in x or y dimension with an equal probability 
    dimension = random.choice([0, 1])
    # Get direction to move in for this dimension
    direction = get_direction(current_coord, end, dimension) 

    # Makes sure that the step is only taken if it has to move in this direction. If the direction is zero, try to move on other dimension 
    if direction != 0: 
        # If the direction is not zero, try to make a step
        step = current_coord[dimension] += direction

        # check if we can make this step with the current constraints 
        if check_step: 
            return step 
        else: 
            step = None 

    
    if step == None: 
        # Change dimension
        dimension = (dimension - 1)**2 
        # Get direction for new dimension
        direction = get_direction(current_coord, end, dimension) 

        # Makes sure that the step is only taken if it has to move in this direction. If the direction is zero, try to move on other dimension 
        if direction != 0: 
        # If the direction is not zero, try to make a step
            step = current_coord[dimension] += direction

            # check if we can make this step with the current constraints 
            if check_step: 
                return step 
            else: 
                step = None 

    # last try to make a step in z dimension 
    if step == None:
        # Set dimension to z dimension 
        dimension = 2 
        # make the direction go up  
        direction = 1 
        step = current_coord[dimension] += direction

        # check if we can make this step with the current constraints 
            if check_step: 
                return step 
            else: 
                step = None 



def get_direction(self, current_coord, end, dimension):
    if current_coord[dimension] < end[dimension]: 
        direction = 1 
    elif current_coord[dimension] > end[dimension]: 
        direction = -1 
    else: 
        direction = 0 

    return direction





