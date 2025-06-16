from typing import List, Tuple
from code.classes.chip_class import Chip
from code.classes.edge_class import Edge
from dataclasses import dataclass, field
from code.classes.boxes import Box
import matplotlib.pyplot as plt
import numpy as np
from collections import defaultdict


from matplotlib import cbook, cm
from matplotlib.colors import LightSource

"""
Thomas' comments for next steps: 
- now I'm counting overlap double, one for each box that overlaps. We could change this later. 
- the visualization is based on a dictionary which stores per coordinate (on the base layer) how 'busy' it is. 
- we should also look towards other notions of 'buziness' than the one I'm using now. 
e.g. we could do a beam search, or we could draw a straight line between gates and look at the intersections of these lines. 
- Buziness becomes a useful heuristic only if we couple it to the ordering of the gatelist. 
So we order our netlist based on their scores on this heuristic. E.g. wire the very buzy gates first, or last. 
"""



class heuristics:
    
    def __init__(self, chip: Chip):
        self.chip = chip
        self.name = "heuristics"
        # initialize boxes list
        self.boxes: List[Box] = []

    def define_boxes(self) -> List[Box]:
        """Create a Box for each net (start, end).
        z-values are set at 0 by default for the boxes."""
        self.boxes = [Box(start, end) for start, end in self.chip.netlist]
        return self.boxes

    def compute_overlaps(self):
        """Count overlaps on given layer."""
        self.heatmap = defaultdict(int)
        for box in self.boxes: 
            for other in self.boxes: 
                # overlaps(other) returns True
                if box != other and box.overlaps(other): 
                    # store the result in our box object
                    # now we're counting overlap twice, could change this later 
                    box.overlap_count += 1  
                    area = box.overlaps(other)
                    for point in area: 
                        self.heatmap[(point[0], point[1], 0)] += 1 

    def plot_heatmap(self):
        # plotting copied from matplotlib website
        from matplotlib.colors import LightSource

        # Step 1: Determine chip dimensions
        width, height, _ = self.chip.dimensions

        # Step 2: Create 2D grid (z=0 layer only for now)
        z = np.zeros((height, width))  # shape: [y][x]

        for (x, y, z_layer), count in self.heatmap.items():
            if z_layer == 0:
                if 0 <= y < height and 0 <= x < width:
                    z[y][x] += count  

        # Step 3: Build meshgrid for x and y
        x = np.arange(0, width)
        y = np.arange(0, height)
        x, y = np.meshgrid(x, y)

        # Step 4: Plot
        fig, ax = plt.subplots(subplot_kw=dict(projection='3d'))

        ls = LightSource(270, 45)
        rgb = ls.shade(z, cmap=cm.gist_earth, vert_exag=0.1, blend_mode='soft')
        ax.plot_surface(x, y, z, rstride=1, cstride=1, facecolors=rgb,
                        linewidth=0, antialiased=False, shade=False)

        ax.set_title("Overlap Heatmap (Layer z=0)")
        plt.show()










