from typing import List, Tuple
import random
import copy 
import matplotlib.pyplot as plt
import numpy as np
from code.classes.chip_class import Chip
from code.classes.edge_class import Edge
from code.algorithms.a_star import A_Star
from code.algorithms.a_star_dir import A_Star_dir

class hill_climber:

    def __init__(self, chip, netlist_order, algorithm, max_iterations=200, max_no_improvement=50, percentage=False, p_step=0.1, mutation_on=False, mutation_percentage=0.3, batchpercentage=0.1):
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

        return self.chip, self.netlist_order

    def select_random_batch(self, batchpercentage):
        batchsize = int(len(self.chip.netlist) * batchpercentage)
        net_ids = random.sample(self.netlist_order, batchsize)

        return net_ids

    def select_worst_nets(self):
        
        dict_cost = self.chip.get_cost_path() 
        sorted_dict_cost = sorted(dict_cost.items(), key=lambda x:x[1], reverse=True)
        
        selection = max(1, int(len(sorted_dict_cost) * self.percentage))
        worst_netlines = sorted_dict_cost[0:selection]

        net_ids = []
        for netline in worst_netlines:
            net_ids.append(netline[0])
        
        return net_ids

    def reroute_nets(self, net_ids): 
        
        for net_id in net_ids:
            self.remove_net(net_id)
            self.update_occupied_edges()

            self.route_net(net_id)

    def remove_net(self, net_id):
        if net_id in self.chip.networks:
            self.chip.networks[net_id] = []

    def route_net(self, net_id):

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
        self.chip.occupied_edges = []

        for path in self.chip.networks.values():
            for i in range(len(path) - 1):

                edge = Edge(path[i], path[i + 1])
                edge_reversed = Edge(path[i + 1], path[i])
                self.chip.occupied_edges.append(edge)
                self.chip.occupied_edges.append(edge_reversed)  

    def manhattan_path(self, start, end):
        x1, y1, z1 = start
        x2, y2, z2 = end
        path = [(x1, y1, z1)]

        while x1 != x2:
            x1 += 1 if x1 < x2 else -1
            path.append((x1, y1, z1))
        while y1 != y2:
            y1 += 1 if y1 < y2 else -1
            path.append((x1, y1, z1))
        while z1 != z2:
            z1 += 1 if z1 < z2 else -1
            path.append((x1, y1, z1))

        return path

    def get_collisions(self): 
        collisions = 0 

        for path in self.chip.networks.values(): 
            for i in range(len(path)-1): 
                a = path[i]
                b = path[i+1]

                if (a, b) in self.chip.occupied_edges: 
                    collisions += 1

        return collisions


    def plot_cost_vs_iterations(self):
        """
        Plot the cost as a function of iteration.
        """
        plt.figure(figsize=(10, 6))
        plt.plot(self.cost_iterations, marker='o', linestyle='-', color='b')
        plt.title('Cost vs Iteration')
        plt.xlabel('Iteration')
        plt.ylabel('Cost')
        plt.grid(True)
        plt.show()
    




