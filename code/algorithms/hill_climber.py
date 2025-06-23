from typing import List, Tuple
import random
import copy 
import matplotlib.pyplot as plt
import numpy as np
from code.classes.chip_class import Chip
from code.classes.edge_class import Edge
from code.algorithms.a_star import AStar, AStarDirectional

class hill_climber:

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
        Then it decides to eiteher keep the old chip with the old netlines, or change to the new chip. 
        In the init function of the class there are 3 variables that can be turned off and on. If you give it 
        a batchpercentage, this will turn on and randomly will select a batch of netlines to run the program on. 
        If you turn the batchpercentage to False and give the init a percentage value, it will select that percentage 
        of most expensive netlines to run the program on. This strategy will also need a p_step, which will 
        decide the step size of change to the percentage after the max_no_improvement is reached. 
        Lastly, it is also possible to turn on the mutation_on variable, witch than will also need a mutation_percentage, 
        and this will add an extra mutation to the algoritm after the max_no_imporvement in reached. 

        Returns: 
        self.chip = the new updated chip 
        self.netlist_order = the order of the netslist for the new chip  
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
        """ Returns a random batch of netlines according to the batchpercentage."""
        found_netlist = []

        # Don't pick empty netlines 
        for gates, path in self.chip.networks.items(): 
            if path:
                found_netlist.append(gates)

        batchsize = int(len(found_netlist) * batchpercentage)
        net_ids = random.sample(found_netlist, batchsize)

        return net_ids

    def select_worst_nets(self):
        """ Returns the batch of most expensive netlines according to the percentage."""
        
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
        are still left and reroutes the given netlines again"""
        
        for net_id in net_ids:
            self.remove_net(net_id)
            self.update_occupied_edges()

            self.route_net(net_id)

    def remove_net(self, net_id):
        """ Removes the given netline from the networks dictionary of the chip and 
        replaces it with an empty list."""
        if net_id in self.chip.networks:
            self.chip.networks[net_id] = []

    def route_net(self, net_id):
        """ Reroutes the netline of the given net_id using the algoritm specified in 
        self.algoritm. After the new netline is drawn, it is also updated to the 
        occupied_edges of the chip."""

        start_gate, end_gate = net_id
        start_coord = self.chip.gatelist[start_gate]
        end_coord = self.chip.gatelist[end_gate]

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
        """ Updates the occupied_edges of the chip to al the existing netlines at that
        moment."""
        self.chip.occupied_edges = []

        for path in self.chip.networks.values():
            for i in range(len(path) - 1):

                edge = Edge(path[i], path[i + 1])
                edge_reversed = Edge(path[i + 1], path[i])
                self.chip.occupied_edges.append(edge)
                self.chip.occupied_edges.append(edge_reversed)  

    def get_collisions(self):
        """ Can check for every step in a netline if there is a collision 
        happening.""" 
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
        Plots the cost as a function of the iteration.

        Args:
            save_path (str, optional): If provided, saves the plot to this path.
                                       Otherwise, displays the plot.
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
    




