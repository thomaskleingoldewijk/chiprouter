''' 
File includes:
- AStarSet: encodes A* algorithm, using sets to speed up.
- StarSetDirectional(AStarSet): penalties for non-layer specific moves
- AStarSetOccupation(AStarSet): penalties for busy global areas
- AStarSetConflictPrevention: `AStarSet` variant that adds penalties based on iterative recalculation during 
  wire spreading of global occupancy and local preference scores based on relative position to the end gate, 
  regulated by alpha and beta parameters, respectively.
  Note: penalties are used to steer the algorithm; This is not the same as cost.
'''

import heapq
import copy
import numpy as np

from typing import Dict, List, Optional, Tuple, Set
from ..classes.edge import Edge
from code.classes.chipset import ChipSet, Coordinate
Coordinate = Tuple[int, int, int]

class AStarSet:
    '''AStarSet router for Chip, with variants as Child below. Use together with ChipSet (not Chip)
    This implementation is much faster than AStar, and has a correct cost/penalty calculation.
    Variants are below: 
    - AStarSetDirectional: avoids movement in the non-preferential direction fo a layer to allows denser packing.
    - AStarOccupation: avoids areas that are expected to be overloaded.
    - AStarSetConflictPrevention: `AStarSet` variant that adds penalties based on iterative recalculation during 
        wire spreading of global occupancy and local preference scores based on relative position to the end gate, 
        regulated by alpha and beta parameters, respectively.

    Major changes:
    - for the frequently used occupied_edges it works with a set rather than a list (O(n)--> O(1)). Consequently much faster.
    - occupied edges are included twice: as (a,b) and (b,a). This allows faster search, but did need correction in the cost calculation.
    - gatelist in the previous version was a dictionary. For consistency the name was changed to gatedict. Same holds for gatedict_reversed.
       this needs correction if other classes/methods call this self.variable.
    - more annotations

    A_star router for Chip where occupied_edges are encoded in a set.

    Attributes
    ----------
    chip : Chip 
        The chip to be routed.
    name : str 
        Name of the algorithm.
    crossing_penalty : int
        penalty for crossings

    '''

    def __init__(self, chip: ChipSet, crossing_penalty=300, **kwargs) -> None:
        self.chip = chip
        self.name = "AStarSet"
        self.crossing_penalty = crossing_penalty
        self.current_net_number = None
        self.global_excl = None
        self.global_norm = None

        # keep track whether AStarSetConflictPrevention is calling
        self.conflict_prevention = False

    def run(self) -> bool:
        """
        Route all nets in the chip using AStarSet.
        
        Returns
        -------
        bool
            True if all netlines were successfully routed, False otherwise.
        """
        self.chip.networks.clear()
        self.chip.cost.clear()
        self.chip.occupied_edges.clear()

        eps = 1e-8

        for i, (start, end) in enumerate(self.chip.netlist):
            # store current netnumber in self
            self.current_net_number = i

            # gridpoint_occupation = global occupation minus the current net being laid.
            global_occupancy = np.sum(self.chip.net_occupancy[:, :, :, 0], axis=0)
            self.global_excl = global_occupancy - self.chip.net_occupancy[self.current_net_number, :, :, 0]

            # normalize global_excl to [0,1] to keep alpha ane beta more constant
            min_val = np.min(self.global_excl)
            max_val = np.max(self.global_excl)
            self.global_norm = (self.global_excl - min_val) / (max_val - min_val + eps)

            path = self.route(start, end)
            if path is None:
                # PLACEHOLDER consider implementing plotting the partial final path in visualize3 in red
                return False
            
            self.store_net(start, end, path)

            self.chip.cost.append(self.chip.check_cost())
        return True

    def store_net(self, start: Coordinate, end: Coordinate, path: List[Coordinate]) -> None:
        """
        Stores the edges of the new netline in occupied_edges

        Arguments
        ---------
        start : tuple
            Starting coordinate (x, y, z).
        end : tuple
            Target coordinate (x, y, z).
        path : list of tuples
            The full path between start and end as a list of coordinates (x, y, z).
        """

        # update occupied edges with the new path
        gateA_id = self.chip.gatedict_reversed[start]
        gateB_id = self.chip.gatedict_reversed[end]
        self.chip.networks[(gateA_id, gateB_id)] = path
        for a, b in zip(path, path[1:]):
            self.chip.occupied_edges.add(Edge(a, b))
            self.chip.occupied_edges.add(Edge(b, a))

        # update self.chip.net_occupancy with the new path
        if self.conflict_prevention:
            self.chip.net_occupancy[self.current_net_number, :, :, 1] = 0
            for x, y, z in path:
                self.chip.net_occupancy[self.current_net_number, x, y, 1] = 1

    def route(self, start: Coordinate, goal: Coordinate) -> Optional[List[Coordinate]]:
        """
        Return shortest path between start and goal.

        Arguments
        ---------
        start : tuple
            Starting coordinate (x, y, z).
        goal : tuple
            Target coordinate (x, y, z).

        Returns
        -------
        path : list of tuples
            Sequence of coordinates (x, y, z) forming the routed path if successful.
        None
            If no valid path was found.
        """
        # Create a heapq for quickly identifying best score
        queue = []
        heapq.heappush(queue, (0, start))

        # calculate the accumulated penalties for each position
        pos_penalty: Dict[Coordinate, int] = {start:0}
        parents: Dict[Coordinate, Optional[Coordinate]] = {start: None}

        # loop through the queue
        while queue:
            # take the position with the lowest total score
            _, current = heapq.heappop(queue)

            # if goal reached exit loop
            if current == goal:
                break

            # for each neighbour calculate the positional penalty
            for edge in self.neighbours(current, goal):
                neighbour = edge.end
                newpos_penalty = pos_penalty[current] + self.edge_penalty(current,neighbour,goal)

                if neighbour not in pos_penalty or newpos_penalty < pos_penalty[neighbour]:
                    parents[neighbour] = current
                    pos_penalty[neighbour] = newpos_penalty
                    est_penalty = newpos_penalty + self.heuristic(neighbour, goal)
                    heapq.heappush(queue, (est_penalty, neighbour))
        else:
            return None

        # find path using parents
        path = [goal]
        while parents[path[-1]] is not None:
            path.append(parents[path[-1]])
        path.reverse()
        return path

    def heuristic(self,coord: Coordinate, goal: Coordinate) -> int:
        """"
        Function to determine the heuristic for making the netline

        Arguments
        ---------
        coord : tuple
            Current coordinate (x, y, z).
        goal : tuple
            Target coordinate (x, y, z).

        Returns
        -------
        Manhattan distance between coord and goal : int 
            
        """
        # uses Manhattan distance not taking account of direction penalty to assure minimal cost
        return abs(coord[0]-goal[0]) +  abs(coord[1]-goal[1]) +  abs(coord[2]-goal[2]) 

    def edge_penalty(self, current: Coordinate, neighbour: Coordinate, goal: Coordinate) -> int:
        """
        returns movement cost between both coordinates

        Arguments
        ---------
        current : tuple
            Current coordinate (x, y, z).
        neighbour : tuple
            Neighbor coordinate being evaluated (x, y, z).
        goal : tuple
            Target coordinate (x, y, z).

        Returns
        -------
        penalty : int
            Total movement cost including penalties

        """
        penalty = 0

        # add penalty 300 if neighbour is in occupied edges list (indicates extra crossing)
        if neighbour != goal:
            deltas = [(-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1)]

            for dx, dy, dz in deltas:
                from_coord = (neighbour[0] + dx, neighbour[1] + dy, neighbour[2] + dz)
                if from_coord == current:
                    continue
                
                edge = Edge(from_coord, neighbour)
                if edge in self.chip.occupied_edges:
                    penalty += self.crossing_penalty

            # since in occupied_edges each edge is also entered in reverse, the penalty for crossing should be halved
            penalty = penalty // 2

        penalty += 1

        return penalty

    def neighbours(self, coord: Coordinate, goal: Coordinate) -> List[Edge]:
        """
        Generate all valid neighbouring edges from a given coordinate.

        Arguments
        ---------
        coord : tuple
            Current coordinate (x, y, z).
        goal : tuple
            Target coordinate (x, y, z).

        Returns
        -------
        neighbours : list of Edge instances 
            List of Edge objects
        
        """        
        x, y, z = coord
        width, height, layers = self.chip.dimensions
        deltas = [
            (-1, 0, 0), (1, 0, 0),
            (0, -1, 0), (0, 1, 0),
            (0, 0, -1), (0, 0, 1)
        ]
        neighbours: List[Edge] = []
        for dx, dy, dz in deltas:
            nx, ny, nz = x + dx, y + dy, z + dz

            # neighbour not beyond grid
            if not (0 <= nx < width and 0 <= ny < height and 0 <= nz < layers):
                continue
            
            dest = (nx, ny, nz)

            # neighbour is no gate except own goal
            if dest in self.chip.gatedict.values() and dest != goal:
                continue
            
            edge = Edge(coord, dest)

            # no collision
            if edge in self.chip.occupied_edges:
                continue

            # append to the neighbour list
            neighbours.append(edge)

        return neighbours
    
class AStarSetDirectional(AStarSet):
    ''' initialize AStarDirectional as child of class AStar.
    This algorithm assigns extra penalties if the edge is not in the preferential direction of the layer.
    The idea is to allow denser packing of layers.
    '''
    def __init__(self, chip: ChipSet, crossing_penalty=300, directional_penalty=4, **kwargs) -> None:
        super().__init__(chip, crossing_penalty=crossing_penalty, **kwargs)
        self.name = "AStarSetDirectional"
        self.directional_penalty = directional_penalty
 
    def edge_penalty(self, current: Coordinate, neighbour: Coordinate, goal: Coordinate) -> int:
        """
        returns movement cost between both coordinates

        Arguments
        ---------
        current : tuple
            Current coordinate (x, y, z).
        neighbour : tuple
            Neighbor coordinate being evaluated (x, y, z).
        goal : tuple
            Target coordinate (x, y, z).

        Returns
        -------
        penalty : int
            Total movement cost including penalties

        """        
        penalty = 0

        # add penalty 300 if neighbour is in occupied edges list (indicates extra crossing)
        if neighbour != goal:
            deltas = [(-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1)]

            for dx, dy, dz in deltas:
                from_coord = (neighbour[0] + dx, neighbour[1] + dy, neighbour[2] + dz)
                if from_coord == current:
                    continue
                edge = Edge(from_coord, neighbour)
                if edge in self.chip.occupied_edges:
                    penalty += self.crossing_penalty

            # since in occupied_edges each edge is also entered in reverse, the penalty for crossing should be halved
            penalty = penalty // 2

        # self.directional_penalty is added to the cost if moving in the non-layer direction
        dx, dy = neighbour[0] - current[0], neighbour[1] - current[1]
        if dx != 0 and current[2] % 2 == 0:
            penalty += self.directional_penalty
        if dy != 0 and current[2] % 2 ==1:
            penalty += self.directional_penalty

        # add the standerd penalty for 1 edge
        penalty += 1

        return penalty

class AStarSetOccupation(AStarSet):
    ''' initialize AStarOccupation as child of class AStar
    it implements a penalty based on the predicted occupancy of gridpoints'''
    def __init__(self, chip: ChipSet, crossing_penalty=300, directional_penalty=0, alpha=0.1, **kwargs) -> None:
        super().__init__(chip, crossing_penalty=crossing_penalty, **kwargs)
        self.name = "AStarSetOccupation"
        self.alpha = alpha
        self.directional_penalty = directional_penalty
 
    def edge_penalty(self, current: Coordinate, neighbour: Coordinate, goal: Coordinate) -> int:
        """
        returns movement cost between both coordinates

        Arguments
        ---------
        current : tuple
            Current coordinate (x, y, z).
        neighbour : tuple
            Neighbor coordinate being evaluated (x, y, z).
        goal : tuple
            Target coordinate (x, y, z).

        Returns
        -------
        penalty : int
            Total movement cost including penalties

        """        
        penalty = 0

        # add penalty 300 if neighbour is in occupied edges list (indicates extra crossing)
        if neighbour != goal:
            deltas = [(-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1)]

            for dx, dy, dz in deltas:
                from_coord = (neighbour[0] + dx, neighbour[1] + dy, neighbour[2] + dz)
                if from_coord == current:
                    continue
                edge = Edge(from_coord, neighbour)
                if edge in self.chip.occupied_edges:
                    penalty += self.crossing_penalty

            # since in occupied_edges each edge is also entered in reverse, the penalty for crossing should be halved
            penalty = penalty // 2

        # self.directional_penalty is added to the cost if moving in the non-layer direction
        dx, dy = neighbour[0] - current[0], neighbour[1] - current[1]
        if dx != 0 and current[2] % 2 == 0:
            penalty += self.directional_penalty
        if dy != 0 and current[2] % 2 ==1:
            penalty += self.directional_penalty

        # add global_grid_penalty for grid_usage based on global_occupancy
        x, y, z = neighbour
        penalty += self.alpha * self.chip.global_weight(x, y, occupancy_type=0)

        # add the standerd penalty for 1 edge
        penalty += 1

        return penalty
    
class AStarSetConflictPrevention(AStarSet):
    ''' initialize AStarSetConflictPrevention as child of class AStar
    It implements a penalty based on the predicted conflict risk of gridpoints. The idea is that the active AStarSetConflictPrevention algorithm iteratively updates actual predictions on net predicted net density from all nets 
    (implemented and non-implemented) to steer implementation of the non-implemented nets.
        
    The algorithm requires prior running of 'Analyze net complexity' and 'AStarSet_Optimize_netlist_order' from the main menu. 
    This produces the folowing files, which are stored in '/results/grid_occupation':

    1. 'chip_?_netlist_?_numpy_array.npy' (>Algorithm 'Analyze net complexity'), 1 for each possible chip/netlist combination, contains a numpy array 'net_occupancy', dimensions (number_of nets, 
    X, Y, one_hot_implementation_status). Here X = number of gridpoints in X direction and Y = number fo gridpoints in Y direction. 
    In each layer each gridpoint contains the expected 'net_occupancy' i.e. the probility of occupancy by the net associated with that layer. This probability is calculated under the assumption 
    that each net is implemented as one of the paths with the shortest Manhattan distance. The gridpoints involved form a rectangle between the gates with shape abs((x2-x1) + 1) * abs((y2-y1) + 1). 
    Summing over the layers(nets) gives the 'global occupancy', i.e. the sum of probabilities of all nets at a given 2D gridpoint. Where the gridpoint in principle shoudl only take 1 net (except 
    for the gates), the predicted occupation minus 1 needs to be distributed over the 8 layers and the surrounding grid points.
    
    2.  'chip_?_netlist_?_complexity.npy' (>Algorithm 'Analyze net complexity'), 1 for each possible chip/netlist combination,  contains a dataframe with parameters of netlist complexity.
    
    3. 'preferred_netlists' (extension either .pkl or .csv)' (>algorithm 'AStarSet_Optimize_netlist_order', contains reordered netlists for all possible chip/netlist combinations, based on analysis of 
    permutations for the smaller lists (1 and 2), and based on the effect of presorting based on the different parameters of net complexity (see 2) on the final cost.
    
    Based on the optimized order of the netlist, the algorithm sequentially implements a 'current algorithm'. Before actual implementation of each current net, a collision penalty is calculated as:
    - basic step costs: 1 per edge
    - penalty for crossing: 300 per crossing
    - alpha * global_predicted_occupancy of the neighbour: increase alpha (more avoidance of hot areas) during trial
    - beta * local_preference of the neighbour : decrease beta during trial (more flexibility) = initial_beta * (1 - fraction_done), where initial beta is -1.0
    Alpha and beta are optimized in an experiment.
    '''
    def __init__(self, chip: ChipSet, crossing_penalty=300, directional_penalty=0.5, alpha=1, beta=1, **kwargs) -> None:
        super().__init__(chip, crossing_penalty=crossing_penalty, **kwargs)
        self.name = "AStarSetConflictPrevention"
        self.alpha = alpha
        self.directional_penalty = directional_penalty
        self.beta =beta
        self.conflict_prevention = True
 
    def edge_penalty(self, current: Coordinate, neighbour: Coordinate, goal: Coordinate) -> int:
        """
        returns movement cost between both coordinates

        Arguments
        ---------
        current : tuple
            Current coordinate (x, y, z).
        neighbour : tuple
            Neighbor coordinate being evaluated (x, y, z).
        goal : tuple
            Target coordinate (x, y, z).

        Returns
        -------
        penalty : int
            Total movement cost including penalties

        """        
        penalty = 0

        # add self.crossing penalty if neighbour is in occupied edges list (indicates extra crossing)
        if neighbour != goal:
            deltas = [(-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1)]

            for dx, dy, dz in deltas:
                from_coord = (neighbour[0] + dx, neighbour[1] + dy, neighbour[2] + dz)
                if from_coord == current:
                    continue
                edge = Edge(from_coord, neighbour)
                if edge in self.chip.occupied_edges:
                    penalty += self.crossing_penalty

            # since in occupied_edges each edge is also entered in reverse, the penalty for crossing should be halved
            penalty = penalty // 2

        # # self.directional_penalty is added to the cost if moving in the non-layer direction
        # dx, dy = neighbour[0] - current[0], neighbour[1] - current[1]
        # if dx != 0 and current[2] % 2 == 0:
        #     penalty += self.directional_penalty
        # if dy != 0 and current[2] % 2 ==1:
        #     penalty += self.directional_penalty

        # add a penalty for global_occupancy by other nets, influence is regulated by alpha.
        penalty += self.alpha * self.global_excl[neighbour[0], neighbour[1]]

        # add a penalty for local net preference, influence being regulated by beta.

        # create a grid matching one layer of self.chip.net_occupancy
        _, x_dim, y_dim, _ = self.chip.net_occupancy.shape
        local_grid = np.zeros((x_dim, y_dim), dtype=float)

        rect_occupancy, (x_start, x_end), (y_start, y_end) = self.chip.get_directional_occupancy(current[0],current[1],neighbour[0],neighbour[1])

        # Add to corresponding region of the local grid
        local_grid[x_start:x_end+1, y_start:y_end+1] = rect_occupancy

        penalty += self.beta * local_grid[neighbour[0],neighbour[1]]

        # add the standard penalty for 1 edge
        penalty += 1

        return penalty
    
