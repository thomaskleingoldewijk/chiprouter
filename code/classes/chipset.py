"""Alternative chip implementation using sets for performance.

Classes: 
- ChipSet
"""

from typing import List, Dict, Tuple, Set
import numpy as np
import pandas as pd
import os
import matplotlib.pyplot as plt
from math import comb
import subprocess

from code.classes.chipparser import ChipParser

Coordinate = Tuple[int, int, int]
Edge = Tuple[Coordinate, Coordinate]

class ChipSet: 
    """Chip variant that stores edges as sets for performance.

    Attributes
    ----------
    dimensions : tuple[int, int, int]
        Width, height and layer count of the chip.
    width : int
        Shortcut to ``dimensions[0]``.
    height : int
        Shortcut to ``dimensions[1]``.
    layers : int
        Number of layers available for routing.
    orginal_netlist: list[tuple[int, int]]
        Netlist containing gate IDs.
    gatedict : dict[int, Coordinate]
        Mapping of gate IDs to their coordinates.
    gatedict_reversed : dict[Coordinate, int]
        Reverse lookup from coordinates to gate IDs.
    lz_info : dict
        Landing zone information populated by preprocessors.
    netlist : list[tuple[Coordinate, Coordinate]]
        Netlist translated to coordinate pairs.
    networks : dict
        Routes laid on the chip keyed by connection.
    net_occupancy : numpy.ndarray[netlist_number,X,Y,occupancy_type] | None
        Pre-computed occupancy per net if a netlist number is given.
    global_occupancy : numpy.ndarray[X,Y] | None
        Aggregated occupancy probabilities across all nets.
    occupied_edges : set[Edge]
        Edges currently used by routed nets.
    non_occupied_edges : set[Edge]
        Edges that are free to use.
    cost : list
        Running cost after each routed net.
    """

    def __init__(self, dimensions, netlist: List[Tuple[int, int]], gatedict: Dict[int, Coordinate], netlist_number=None):
        """
        Initializes a Chip instance with specified dimensions.
        Gates are stored in a dictionary with gate IDs as keys and coordinates as values.
        The netlist is a list of tuples, each containing two gate IDs resp begin and end of net
        In this version occupied_edges is a set, not a list.
        """
        width,height,layers = dimensions
        self.dimensions = dimensions

        self.width = width
        self.height = height
        self.layers = layers
        self.orginal_netlist = netlist

        # gatedict: (v=gate_id : k=coords(x,y,z)), gatedict_reversed (k=coords : v=gate_id)
        self.gatedict = gatedict
        self.gatedict_reversed = {v: k for k, v in self.gatedict.items()}

        # store mapping to landing zones (for later use)
        self.lz_info = {}

        # initialize and format netlist 
        self.netlist: List[Tuple[Coordinate, Coordinate]] = []
        for net in netlist:
            coord_a = self.gatedict[net[0]]
            coord_b = self.gatedict[net[1]]
            self.netlist.append((coord_a, coord_b))

        # Initialize the networks as an empty dictionary
        self.networks = {}

        # if netlist_number is given the net and global occupancy probability is calculated
        if netlist_number is None:
            self.net_occupancy = None
            self.global_occupancy = None
        else:
            self.net_occupancy = self.fill_net_occupancy(netlist_number)
            self.global_occupancy = self.net_occupancy[:, :, :, 0].sum(axis=0)

        # Initialize the occupied edges as an empty list
        self.occupied_edges: Set[Edge] = set()
        self.non_occupied_edges: Set[Edge] = set()

        # Initialize the cost as an empty list, tracking cost after routing each net in the netlist 
        self.cost = []

    def count_coordinate_occupancy(self):
        """
        Count how often each coordinate is occupied by routed nets.

        Returns
        -------
        occupancy : dict
            Keys are coordinate tuples (x, y, z), values are counts of occupancy.
        """
        occupancy = {}
        for route in self.networks.values():
            for coord in route:
                occupancy[tuple(coord)] = occupancy.get(tuple(coord), 0) + 1
        return occupancy
    
    def check_cost(self) -> int:
        """
        Calculate total routing cost including crossings.

        Returns
        -------
        total_cost : int
            Sum of path lengths plus 300 per crossing at non-gate points.
        """

        total_cost = 0
        # Iterate through each network in the networks list
        # Each network represents a route between gates in the netlist
        for net in self.networks.values():
            
            # The cost is the number of edges in the route
            total_cost += max(len(net) - 1, 0)

        # Check how many times a coordinate is occupied
        # If it's occupied more than once, AND NOT A GATE, it means there is an crossing
        # Each crossing costs 300, 2 crossings in the same gridpoint costs 2 x 300 = 600
        occupancy = self.count_coordinate_occupancy()
        for key,count in occupancy.items():
            if count > 1 and key not in self.gatedict_reversed:
                total_cost += 300 * (count - 1)
        return total_cost

    def get_cost_path(self):
        """
        Compute individual path cost for each routed net.

        Returns
        -------
        dict_cost : dict
            Mapping from gate ID pairs to their path cost.
        """
        
        dict_cost = {}

        for gate_id, path in self.networks.items():
            cost_path = 0 
            cost_path += max(len(path) - 1, 0) 

            occupancy = {}
            for coord in path:
                occupancy[tuple(coord)] = occupancy.get(tuple(coord), 0) + 1

            for key,count in occupancy.items():
                if count > 1 and key not in self.gatedict_reversed:
                    cost_path += 300 * (count - 1)

            dict_cost[gate_id] = cost_path

        return dict_cost
    
    def net_complexity(self,chip_name,netlist_number):
        ''' 
        In a rectangle defined by the shortest routes, the occupancy of the grid points is not uniform.

        Given gate positions (x1,y1,0) and (x2,y2,0) of the nets this function calculates:
        - the expected probability of gridpoint occupancy by the net within the net's rectangle using random shortest routes.
        - this can be summed for all nets ("global") for each grid point: 'global_gridpoint_occupancy'.
        - but can also be calculated for the net in question. 
        - laying down a net will be especially problemetic if: 
            - global and net-specific occupancy are BOTH high: take the product for each grid point
            - if there are few better alternatives in the neighbourhood for the net.
            - especialy close to the gates
            - if the aspect_ratio (width/length ratio) is far from unity, which induces relatively little free space in the rectangle
            - if there are many other gates in the rectangle
            - if there are many crossing lines (which of course also influences local global occupancy.)
        - the manhattan length MD
        - the rectangle_surface RS (including the edges)
        - gate_count_lin_rect GC: the number of gates in te rectangle
        - the gate density MD * GC / RS
        - average global density in the rectangle.

        These variables will be used:
        -   to rank nets for complexity, more complex go first
        -   but will also be used for steering the A-star algorithm away from busy areas.

        Arguments
        ---------
        chip_name : str
            Name of the chip used for result files.
        netlist_number : int
            Identifier of the netlist for occupancy computations.

        Returns
        -------
        None
        '''
            
        # create a dictionary with gate position
        gate_positions = {(x, y) for x, y, _ in self.gatedict.values()}
        net_data = []

        # define numpy array that holds gridpoint occupation estimates of the whole grid (global)
        self.net_occupancy = np.zeros((len(self.netlist)+1,self.dimensions[0]+1, self.dimensions[1]+1,1))

        gate_count_in_rect2 = []
        # loop over the nets to sample information on the rectangles (rect) containing the paths with the minimal manhattan distances
        
        print('netlist',self.netlist)
        print('gatedict', self.gatedict)

        for i, (start_gate, end_gate) in enumerate(self.netlist):
            print('start_gate',start_gate)
            x1,y1,_ = start_gate
            x2,y2,_ = end_gate
            start = (x1,y1)
            end = (x2,y2)
            # print('coords',i, start,end)

            rect_x = range(min(x1,x2), max(x1,x2) +1)
            rect_y = range(min(y1,y2), max(y1,y2) +1)
            # print('rects',rect_x,rect_y)

            manhattan_length = abs(x2 - x1) + abs(y2 - y1)
            rect_n_px = abs(x2 - x1) + 1
            rect_n_py = abs(y2 - y1) + 1
            rect_size = rect_n_px * rect_n_py
            rect_width,rect_length = sorted([rect_n_px,rect_n_py])
            aspect_ratio = rect_n_px/rect_n_py
            if aspect_ratio < 1:
                aspect_ratio = 1/aspect_ratio

            # calculate number of gates in rectangle
            gate_positions_in_rect = [(x, y) for x in rect_x for y in rect_y if (x, y) in gate_positions]
            gate_count_in_rect = len(gate_positions_in_rect)

            gate_density = (gate_count_in_rect)/rect_size

            # fraction of the rectangle occupied by the net
            rect_net_occupancy = (manhattan_length+1) / rect_size
            
            number_crossing = self.count_crossing_netlines(self.gatedict, self.netlist, i, start, end)

            net_data.append({
                'net_id'                    : i,
                'start_coords'              : start,
                'end_coords'                : end,
                'manhattan_length'          : manhattan_length,
                'rect_width'                : rect_width,
                'rect_length'               : rect_length,
                'rectangle_size'            : rect_size,
                'aspect_ratio'              : aspect_ratio,
                'gate_count_in_rect'        : gate_count_in_rect,
                'gate_density'              : gate_density,
                'rect_net_occupancy'        : rect_net_occupancy,
                'number_crossing'           : number_crossing
            })
        
        df = pd.DataFrame(net_data)
        
        self.net_occupancy = self.fill_net_occupancy(netlist_number)
        
        self.global_occupancy = self.net_occupancy[:,:,:,0].sum(axis=0)

        self.save_occupation_results(self.global_occupancy,chip_name,netlist_number,df)

        return

    def global_weight(self, x: int, y: int, occupancy_type: int = 0) -> float:
        """
        Retrieve global occupancy probability at a grid point.

        Arguments
        ---------
        x : int
            X-coordinate of the grid point.
        y : int
            Y-coordinate of the grid point.
        occupancy_type : int, optional
            Index of occupancy layer (default is 0).

        Returns
        -------
        float
            Probability of occupancy at (x, y).
        """
        return self.global_occupancy[x, y]

    def save_occupation_results(self,global_occupancy,chip,netlist_number,df):
        """
        Save occupancy DataFrame and numpy array, and generate heatmap.

        Arguments
        ---------
        global_occupancy : array-like
            Aggregated occupancy probabilities for the grid.
        chip : str
            Name of the chip for file naming.
        netlist_number : int
            Identifier of the netlist.
        df : pandas.DataFrame
            DataFrame containing complexity metrics for each net.

        Returns
        -------
        None
        """
        # Ensure directory exists
        folder = "results/grid_occupation"
        os.makedirs(folder, exist_ok=True)

        # # Create timestamp
        # timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

        # Build base file path
        base_filename = f"{folder}/{chip}_netlist_{netlist_number}_addinfo"
    
        # Save DataFrame to CSV
        df_path = base_filename.replace('_addinfo', '_complexity.csv')
        df.to_csv(df_path, index=False)
        print(f"Saved DataFrame to {df_path}")
        print(df)

        # Save .npy array with global_occupancy
        # note reload with arr = np.load("results/grid_occupation/{chip}_netlist_{netlist_number}.npy")
        np.save(base_filename.replace('_addinfo','_numpy_array.npy'), global_occupancy)
        print(f"Saved numpy array to {base_filename.replace('_addinfo','.npy')}")

        # Call heatmap renderer and save image
        self.heatmap_global(global_occupancy, save_path_prefix=base_filename.replace("_addinfo", "_occupancy.png"))

        return

    def heatmap_global(self,global_occupancy, save_path_prefix=None, show_in_preview=False):
        """
        You can set show_preview=False if you want to run on windows.
        This function calculates the global heatmap for occupation probability
        Note arr is transposed for proper x/y orientation when visualizing

        Arguments
        ---------
        global_occupancy : array-like
            Probability grid for occupancy.
        save_path_prefix : str, optional
            File path prefix for saving the heatmap image.
        show_in_preview : bool, optional
            If True, attempt to open the image on macOS preview.

        Returns
        -------
        None
        """
        arr = np.array(global_occupancy).T

        # plot fig
        fig, ax = plt.subplots()
        cax = ax.imshow(arr, origin='lower', cmap='viridis')

        ax.set_title(f'Expected Occupation: {arr.shape[1]}x{arr.shape[0]} Grid')
        ax.set_xlabel("x")
        ax.set_ylabel("y")

        # Integer ticks starting from 0
        ax.set_xticks(np.arange(arr.shape[1]))
        ax.set_yticks(np.arange(arr.shape[0]))
        ax.set_xticklabels(np.arange(arr.shape[1]))
        ax.set_yticklabels(np.arange(arr.shape[0]))

        plt.colorbar(cax, label='Occupation Probability')

        # save heatmeap
        if save_path_prefix:
            fig.savefig(save_path_prefix, dpi=300, bbox_inches='tight')
            print(f'Saved heatmap to {save_path_prefix}')
        else:
            plt.show()

        # Optionally show in Preview (macOS only)
        if show_in_preview:
            try:
                subprocess.run(['open', save_path_prefix + '.png'])
            except Exception as e:
                print(f"Could not open image in Preview (Mac only): {e}")
        
        return

    def count_crossing_netlines(self, gatedict, netlist, current_net, start, end):
        """
        Count how many other nets cross the specified segment.

        Arguments
        ---------
        gatedict : dict
            Mapping of gate IDs to coordinates.
        netlist : list of tuple
            List of gate-coordinate pairs for all nets.
        current_net : int
            Index of the net being checked.
        start : tuple
            Start coordinate (x, y) of the segment.
        end : tuple
            End coordinate (x, y) of the segment.

        Returns
        -------
        number_crossing : int
            Count of crossing segments.
        """
        number_crossing = 0
        for i, (g1,g2) in enumerate(netlist):
            if i != current_net:
                p = (g1[0], g1[1])
                q = (g2[0], g2[1])
                if self.segments_intersect(start,end,p,q):
                    number_crossing += 1
        return number_crossing

    def segments_intersect(self,p1,q1,p2,q2):
        """
        Determine if two line segments intersect (including collinearity).

        Arguments
        ---------
        p1, q1 : tuple
            Endpoints of the first segment.
        p2, q2 : tuple
            Endpoints of the second segment.

        Returns
        -------
        bool
            True if the segments intersect, False otherwise.
        """
        o1 = self.orientation(p1,q1,p2)    
        o2 = self.orientation(p1,q1,q2)    
        o3 = self.orientation(p2,q2,p1)    
        o4 = self.orientation(p2,q2,q1)

        if o1 != o2 and o3 != o4:
            return True

        if o1 == 0 and self.on_segment(p1,p2,q1): return True
        if o2 == 0 and self.on_segment(p1,q2,q1): return True
        if o3 == 0 and self.on_segment(p2,p1,q2): return True
        if o4 == 0 and self.on_segment(p2,q1,q2): return True

        return False

    def orientation(self,p,q,r):
        """"
        calculates orientation:
        0 = collinear
        1 = clockwise
        2 = counterclockwise
        
        Arguments
        ---------
        p, q, r : tuple
            Three points to test.

        Returns
        -------
        int
            0 if collinear, 1 if clockwise, 2 if counterclockwise.
        """
        val = (q[1] - p[1]) * (r[0] - q[0]) - (q[0] - p[0]) * (r[1] - q[1])
        if val == 0:
            return 0
        return 1 if val > 0 else 2

    def on_segment(self,p,q,r):
        """Check if point q lies on segment pr (inclusive)
        
        Arguments
        ---------
        p, q, r : tuple
            Points defining the segment and the test point.

        Returns
        -------
        bool
            True if q lies on the segment pr, False otherwise.
        """
        return (min(p[0], r[0]) <= q[0] <= max(p[0], r[0]) and
                min(p[1],r[1]) <= q[1] <= max(p[1],r[1]))

    def fill_net_occupancy(self,netlist_number):
        """ Starting from netlist_number fill the numpy array net_occupancy with probability of occupancy of a grid point.
        
        Arguments
        ---------
        netlist_number : int
            Netlist identifier for parsing input data.

        Returns
        -------
        numpy.ndarray
            4D array of shape (num_nets, X, Y, occupancy_type) with occupancy probabilities.
        """
        gatedict,netlist,dimensions,chip = ChipParser.get_input(netlist_number)
        
        net_occupancy = np.zeros((len(netlist), dimensions[0], dimensions[1], 3))
    
        EXPECTED = 0
        ACTUAL = 1

        for i,net in enumerate(self.orginal_netlist):
            net_occupancy = self.fill_netlayer_occupancy(net_occupancy,i,*gatedict[net[0]][:2],*gatedict[net[1]][:2],EXPECTED)

        return net_occupancy

    def fill_netlayer_occupancy(self,net_occupancy, net_id, x1,y1,x2,y2, occupancy_type=0):
        '''Fill the net_layer with the probabilities of occupancy of a gridpoint

        Arguments
        ---------
        net_occupancy   : 4D array of shape(num_net, X, Y, occupancy_type) : representing the grid_points (NOT edges)
        net_id          : index of the net
        x1,y1,x2,y2     : coordinates of start and end (= gates)
        occupancy_type  : 0 = expected, 1 = actual 2 = constrained}

        Returns
        -------
        net_occupancy
            returns net_occupancy with layer net_id filled with predicted occupancy probability
        '''
        rect_occupancy, (x_start, x_end), (y_start, y_end) = self.get_directional_occupancy(x1,y1,x2,y2)

        # Add to corresponding region of the net_occupancy array
        net_occupancy[net_id, x_start:x_end+1, y_start:y_end+1, occupancy_type] = rect_occupancy

        return net_occupancy

    def get_directional_occupancy(self,x1,y1,x2,y2):
        ''' use occupation_probability to get correctly oriented occupation matrix
        
        Arguments
        ---------
        x1, y1 : int
            Start gate coordinates.
        x2, y2 : int
            End gate coordinates.

        Returns
        -------
        rect_occupancy : numpy.ndarray
            2D occupancy probability matrix for the rectangle.
        (int, int)
            Min and max X indices of the rectangle.
        (int, int)
            Min and max Y indices of the rectangle.
        '''
        # Now calculate the rectangle occupancy probability
        # accomplish x1 < x2 and y1 < y2
        x_start, x_end = sorted([x1, x2])
        y_start, y_end = sorted([y1, y2])
        flip_x = x1 > x2
        flip_y = y1 > y2

        # Generate rectangle occupancy probability
        rect_occupancy = np.array(self.occupation_probability(x_end - x_start, y_end - y_start))
        if flip_x:
            rect_occupancy = rect_occupancy[::-1, :]
        if flip_y:
            rect_occupancy = rect_occupancy[:,::-1]      

        return rect_occupancy, (x_start, x_end), (y_start, y_end)     

    def occupation_probability(self,dx,dy):
        ''' uses a combined lattice path and combinatorial approach to estimate the probability 
        that within a certain grid the grid nodes are occupied. Each value is the probability of occupation 
        by a random walk from one corner to the opposite corner.

        Arguments
        ---------
        dx, dy : int
            Width and height of the rectangular subgrid.

        Returns
        -------
        list of list of float
            Grid of occupation probabilities from one corner to the opposite.
        '''
        total_paths = comb(dx + dy,dx)
        grid = []
        for i in range(dx+1):
            row = []
            for j in range(dy+1):
                paths_through = comb(i+j,i) * comb(dx - i + dy -j,dx-i)
                row.append(paths_through / total_paths)
            grid.append(row)
        return grid
