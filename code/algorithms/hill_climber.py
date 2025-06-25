"""
Hill Climber optimization for Chip routing

Implements a hill climbing optimization strategy for improving netline routing on a Chip instance. 
It iteratively removes and reroutes a subsets of netlines using a given 
routing algorithm (A*), trying to reduce the overall cost.

The hill climber supports different rerouting strategies:
- Random batch selection (batchpercentage)
- Cost-based selection of worst-performing nets (percentage + p_step)
- Mutation after stagnation (mutation_on + mutation_percentage)

It keeps track of the cost across iterations, this allows early stopping or mutation
when no further improvements are detected. Cost progression across the iterations
can be visualized using the provided plotting function.

This optimizer can be used with any router that implements a .route(start, goal) 
method and works with a Chip instance. One constraint is that this router should 
be able to always find a valid route. 

Classes:
- hill_climber
"""

from typing import List, Tuple
import random
import copy 
import matplotlib.pyplot as plt
import numpy as np
from code.classes.chip import Chip
from code.classes.edge import Edge
from code.algorithms.a_star import AStar, AStarDirectional

class hill_climber:
    """
    Hill Climber optimization algorithm for chip net routing.
    This class iteratively improves the routing on a Chip instance by rerouting 
    a subset of netlines using a specified routing algorithm. It supports various 
    strategies such as random batch selection, cost-based net prioritization, and 
    mutation after stagnation.

    Note: There are 3 variables that can be turned off and on. 
        - If you give it a batchpercentage, this will turn on and randomly will select a batch of netlines 
        to run the program on. 
        - If you set the batchpercentage to False and give percentage a value, it will select that percentage 
        of most expensive netlines to run the program on. This strategy will also need a p_step, which will 
        decide the step size of change to the percentage after the max_no_improvement is reached. 
        - If you set mutation_on to True, this will turn on the mutation after stagnation. This also needs 
        a value for mutation_percentage.

    Attributes
    ----------
    chip : Chip
        The chip object containing gate coordinates, netlist, and routing data.
    netlist_order : list
        The current order of net connections to route.
    algorithm : Callable
        The routing algorithm class used to reroute individual nets.
    max_iterations : int
        The maximum number of optimization iterations to perform.
    max_no_improvement : int
        Maximum iterations allowed without improvement before triggering fallback logic.
    percentage : float or bool
        Percentage of worst-performing nets to reroute, or False if not used.
    p_step : float or None
        Step size to reduce `percentage` when no improvement is found.
    mutation_on : bool
        Whether to enable random mutation after stagnation.
    mutation_percentage : float or None
        Percentage of nets to randomly mutate when mutation is active.
    batchpercentage : float
        Percentage of nets to reroute in each batch when using random batch strategy.
    no_improvement : int
        Counter for iterations without improvement.
    cost_iterations : list
        Tracks the total cost at each iteration for plotting and analysis.
    """

    def __init__(self, chip, netlist_order, algorithm, max_iterations=10000, max_no_improvement=300, percentage=False, p_step=None, mutation_on=False, mutation_percentage=None, batchpercentage=0.05):
        self.chip = chip
        self.netlist_order = netlist_order
        self.percentage = percentage
        self.p_step = p_step
        self.batchpercentage = batchpercentage
        self.max_iterations = max_iterations
        self.max_no_improvement = max_no_improvement
        self.algorithm = algorithm
        self.mutation_on = mutation_on
        self.mutation_percentage = mutation_percentage

        self.no_improvement = 0
        self.cost_iterations = []

    def run(self):
        """ This function runs the algorithm. It selects a batch of netlines that has to removed and rerouted. 
        Then it decides to either keep the old chip with the old netlines, or change to the new chip.  

        Returns
        -------
        tuple:
            - chip : Chip
                The updated chip instance with optimized routing.
            - netlist_order : list of tuples
                The final netlist order after optimization.
            - cost_iterations : list of int
                Total cost (length + intersections) at each iteration.
        """
        random_mutation = False 

        for i in range(self.max_iterations):
            print(f"At iteration {i}: ")
            old_cost = self.chip.check_cost() 
            old_chip = copy.deepcopy(self.chip)

            if self.batchpercentage:
                batchpercentage = self.batchpercentage
                net_ids = self.select_random_batch(batchpercentage) 

            elif random_mutation:
                print('Random batch mutation is applied')
                batchpercentage = self.mutation_percentage
                net_ids = self.select_random_batch(batchpercentage)

            elif self.percentage:
                net_ids = self.select_worst_nets()

            for netline in net_ids: 
                if netline in self.netlist_order: 
                    self.netlist_order.remove(netline)

            random.shuffle(net_ids)

            for netline in net_ids: 
                self.netlist_order.append(netline)

            self.reroute_nets(net_ids)

            new_cost = self.chip.check_cost() 

            if new_cost < old_cost:
                self.cost_iterations.append(new_cost)
                self.no_improvement = 0
                random_mutation = False
                print(f"There was an improvement in the cost. The new cost is: {new_cost}")
                print(f"The amount of netlines found is {len(self.chip.networks)} of the total of {len(self.chip.netlist)}")
            
            else:

                # Decided to always except the random mutation, even if it results in a higher cost
                if not random_mutation: 
                    self.chip = old_chip
                    print(f"There was no improvement in the cost. The cost is still: {old_cost}")
                    self.cost_iterations.append(old_cost)
                    self.no_improvement += 1
                else: 
                    print(f"There was no improvement in the cost. The cost is: {new_cost}")
                    self.cost_iterations.append(new_cost)
                    self.no_improvement = 0
                    random_mutation = False
                

            if self.no_improvement >= self.max_no_improvement:
                print(f"There was no improvement after {i} iterations.")
                if self.batchpercentage:
                    break
                
                elif self.percentage:
                    self.no_improvement = 0 
                    self.percentage -= self.p_step
                    
                    if self.mutation_on: 
                        random_mutation = True

                    if self.percentage <= 0:
                        break
                    print(f"The percentage of netline re-do's changed to {round(100*(self.percentage))}%")

            print()

        return self.chip, self.netlist_order, self.cost_iterations

    def select_random_batch(self, batchpercentage):
        """
        Selects a random batch of netlines according to the batchpercentage.

        Arguments
        ---------
        batchpercentage : float
            Percentage of netlines to select randomly.

        Returns
        -------
        net_ids : list of tuple
            List of net_id (gateA, gateB) to be rerouted.
        """
        found_netlist = []

        # Don't pick empty netlines 
        for gates, path in self.chip.networks.items(): 
            if path:
                found_netlist.append(gates)

        batchsize = int(len(found_netlist) * batchpercentage)
        net_ids = random.sample(found_netlist, batchsize)

        return net_ids

    def select_worst_nets(self):
        """ 
        Selects the batch of most expensive netlines according to the percentage.

        Returns
        -------
        net_ids : list of tuple
            List of net_id (gateA, gateB) to be rerouted.
        
        """
        
        dict_cost = self.chip.get_cost_path() 
        sorted_dict_cost = sorted(dict_cost.items(), key=lambda x:x[1], reverse=True)
        
        selection = max(1, int(len(sorted_dict_cost) * self.percentage))
        worst_netlines = sorted_dict_cost[0:selection]

        net_ids = []
        for netline in worst_netlines:
            net_ids.append(netline[0])
        
        return net_ids

    def reroute_nets(self, net_ids): 
        """ Removes the given netlines, updates the occupied_edges to the netlines that 
        are still left and reroutes the given netlines again
        
        Arguments
        ---------
        net_ids : list of tuple
            List of net_id (gateA, gateB) to be rerouted.
        """
        
        for net_id in net_ids:
            self.remove_net(net_id)
            self.update_occupied_edges()

            self.route_net(net_id)

    def remove_net(self, net_id):
        """ 
        Removes the given netline from the networks dictionary of the chip and 
        replaces it with an empty list.
        
        Arguments
        ---------
        net_id : tuple
            Tuple (gateA, gateB) of gates between netline.
        """
        if net_id in self.chip.networks:
            self.chip.networks[net_id] = []

    def route_net(self, net_id):
        """ 
        Reroutes the netline of the given net_id using the algorithm specified in 
        self.algorithm. After the new netline is drawn, it is also updated to the 
        occupied_edges of the chip.

        Arguments
        ---------
        net_id : tuple
            Tuple (gateA, gateB) of gates between netline.
        
        """

        start_gate, end_gate = net_id
        start_coord = self.chip.gatedict[start_gate]
        end_coord = self.chip.gatedict[end_gate]

        router = self.algorithm(self.chip)
        path = router.route(start_coord, end_coord) 

    
        if path is not None:
            # Store the new path in the chip's networks
            self.chip.networks[net_id] = path
        
            # Update occupied edges with the new path
            self.update_occupied_edges()
        else:
            print(f"Error: A* could not find a path for net {net_id}")

    def update_occupied_edges(self):
        """ Updates the occupied_edges of the chip to all the existing netlines at that
        moment."""
        self.chip.occupied_edges = []

        for path in self.chip.networks.values():
            for i in range(len(path) - 1):

                edge = Edge(path[i], path[i + 1])
                edge_reversed = Edge(path[i + 1], path[i])
                self.chip.occupied_edges.append(edge)
                self.chip.occupied_edges.append(edge_reversed)  

    def get_collisions(self):
        """ 
        Can check for every step in a netline if there is a collision happening.

        Returns
        -------
        collisions : int
            Number of edge collisions found in current netlines.
        """ 
        collisions = 0 

        for path in self.chip.networks.values(): 
            for i in range(len(path)-1): 
                a = path[i]
                b = path[i+1]

                if (a, b) in self.chip.occupied_edges: 
                    collisions += 1

        return collisions


    def plot_cost_vs_iterations(self, save_path=None):
        """
        Plot cost over each iteration and optionally save the plot.

        Arguments
        ---------
        save_path : str or None
            If provided, the plot is saved to this file path. Otherwise, displays the plot.
        """
        plt.figure(figsize=(12, 7))
        plt.plot(self.cost_iterations, marker='.', linestyle='-', markersize=4)
        plt.title('Hill Climber Optimization Progress', fontsize=16)
        plt.xlabel('Iteration', fontsize=12)
        plt.ylabel('Total Wire Cost & Crossings', fontsize=12)
        plt.grid(True, which='both', linestyle='--', linewidth=0.5)
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Cost plot saved to: {save_path}")
        else:
            plt.show()
    




