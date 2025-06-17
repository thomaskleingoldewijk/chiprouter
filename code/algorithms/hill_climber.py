from typing import List, Tuple
import random
from code.classes.chip_class import Chip
from code.classes.edge_class import Edge
import copy 
from code.algorithms.random_within_manhattan import random_within_manhattan

class hill_climber:

    def __init__(self, chip, max_iterations=1000, max_no_improvement=100, p_max=0.3):
        self.chip = chip
        self.p_max = p_max
        self.max_iterations = max_iterations
        self.max_no_improvement = max_no_improvement

        self.no_improvement = 0
        self.cost_iterations = []

    def run(self):
        """
        """
        for iteration in range(self.max_iterations):
            old_cost = self.chip.check_cost() + (self.get_collisions(self.chip) * 3000)

            percentage = self.p_max
            net_ids = self.select_worst_nets(percentage)
            random.shuffle(net_ids)

            new_chip = copy.deepcopy(self.chip)
            self.reroute_nets(new_chip, net_ids)

            new_cost = new_chip.check_cost() + (self.get_collisions(new_chip) * 3000)

            if new_cost < old_cost:
                self.chip = new_chip
                self.cost_iterations.append(new_cost)
            else:
                self.no_improvement += 1

            if self.no_improvement >= self.max_no_improvement:
                print(f"There was no improvement After {iteration} iterations.")
                break

        return self.chip

    def select_worst_nets(self, percentage):
        
        dict_cost = self.chip.get_cost_path() 
        sorted_dict_cost = sorted(dict_cost.items(), key=lambda x:x[1], reverse=True)
        
        selection = max(1, int(len(sorted_dict_cost) * percentage))
        worst_nets = sorted_dict_cost[0:selection]
        
        return worst_nets

    def reroute_nets(self, chip, net_ids): 
        
        for element in net_ids:
            net_id = element[0]
        
            self.remove_net(chip, net_id)
            self.route_net(chip, net_id)

    def remove_net(self, chip, net_id):
        if net_id in chip.networks:
            chip.networks[net_id] = None

    def route_net(self, chip, net_id):

        start_gate, end_gate = net_id
        start_coord = chip.gatelist[start_gate]
        end_coord = chip.gatelist[end_gate]

        path = self.manhattan_path(start_coord, end_coord)
        chip.networks[net_id] = path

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

    def get_collisions(self, chip): 
        collisions = 0 

        for path in chip.networks.values(): 
            for i in range(len(path)-1): 
                a = path[i]
                b = path[i+1]

                if (a, b) in chip.occupied_edges: 
                    collisions += 1
        
        return collisions




