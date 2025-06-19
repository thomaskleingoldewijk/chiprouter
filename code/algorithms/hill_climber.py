from typing import List, Tuple
import random
import copy 
from code.classes.chip_class import Chip
from code.classes.edge_class import Edge
from code.algorithms.a_star import A_Star
from code.algorithms.a_star_dir import A_Star_dir

class hill_climber:

    def __init__(self, chip, netlist_order, max_iterations=5, max_no_improvement=100, p_max=0.7):
        self.chip = chip
        self.netlist_order = netlist_order
        self.p_max = p_max
        self.max_iterations = max_iterations
        self.max_no_improvement = max_no_improvement

        self.no_improvement = 0
        self.cost_iterations = []

    def run(self):

        for i in range(self.max_iterations):
            old_cost = self.chip.check_cost() 
            old_chip = copy.deepcopy(self.chip)

            percentage = self.p_max
            worst_net_ids = self.select_worst_nets(percentage)

            net_ids = []
            for netline in worst_net_ids:
                net_ids.append(netline[0])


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
                print(f"There was an improvement in the cost. The new cost is: {new_cost}")
                print(f"The amount of netlines found is {len(self.chip.networks)} of the total of {len(self.chip.netlist)}")
            else:
                print(f"There was no improvement in the cost. The cost is still: {old_cost}")

                self.chip = old_chip
                self.no_improvement += 1

            if self.no_improvement >= self.max_no_improvement:
                print(f"There was no improvement After {i} iterations.")
                break

        return self.chip

    def select_worst_nets(self, percentage):
        
        dict_cost = self.chip.get_cost_path() 
        sorted_dict_cost = sorted(dict_cost.items(), key=lambda x:x[1], reverse=True)
        
        selection = max(1, int(len(sorted_dict_cost) * percentage))
        worst_nets = sorted_dict_cost[0:selection]
        
        return worst_nets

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

        a_star_router = A_Star(self.chip) 
        path = a_star_router.route(start_coord, end_coord) 
    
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




