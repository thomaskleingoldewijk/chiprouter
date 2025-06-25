from typing import List, Tuple
from code.classes.chip import Chip, Coordinate
from code.classes.edge import Edge
from dataclasses import dataclass, field
from code.classes.boxes import Box
import matplotlib.pyplot as plt
import numpy as np
from collections import defaultdict
from matplotlib import cbook, cm
from matplotlib.colors import LightSource
import random

# -------------------------------------
# 1. Original Density Heuritic
# -------------------------------------

class Density:
    """Analyze overlap density between nets.

    Attributes
    ----------
    chip : Chip
        Chip instance containing the netlist to analyze.
    name : str
        Human readable identifier of the heuristic.
    boxes : list[Box]
        Box objects built for each net in the netlist.
    heatmap : dict
        Mapping of coordinates to overlap counts (filled after ``compute_overlaps``).
    """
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
                    # store it for every point in the grid in our dictionary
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

    def reorder_netlist_by_density(self) -> List[Tuple[Coordinate, Coordinate]]:
        """Return netlist ordered by overlap density.

        Nets with a higher overlap count are placed first. Nets with
        equal overlap counts are shuffled to add variation."""

        # Ensure boxes and overlaps are available
        if not self.boxes:
            self.define_boxes()
        self.compute_overlaps()

        grouped: defaultdict[int, List[Tuple[Coordinate, Coordinate]]] = defaultdict(list)
        for box, net in zip(self.boxes, self.chip.netlist):
            grouped[box.overlap_count].append(net)

        ordered_netlist: List[Tuple[Coordinate, Coordinate]] = []
        for count in sorted(grouped.keys(), reverse=True):
            nets = grouped[count]
            random.shuffle(nets)
            ordered_netlist.extend(nets)

        return ordered_netlist

# -------------------------------------
# 2. Variations on Density 
# -------------------------------------


class NeighborhoodDensity:
    """Score nets based on local gate density and Manhattan distance.

    Attributes
    ----------
    chip : Chip
        Chip instance containing the netlist to analyze.
    regions : int
        Number of regions to divide the chip into for density calculations.
    neighbourhoods : list[tuple[tuple[int, int], tuple[int, int]]]
        Boundaries of the defined neighbourhoods.
    counts : list[int]
        Cached gate counts per neighbourhood.
    max_distance : int
        Largest Manhattan distance encountered between any two gates.
    """

    def __init__(self, chip: Chip, regions: int = 14) -> None:
        self.chip = chip
        self.regions = regions
        self.neighbourhoods: List[Tuple[Tuple[int, int], Tuple[int, int]]] = []
        self.counts: List[int] = []
        self.max_distance: int = 1

    def _split_ranges(self, length: int, parts: int) -> List[Tuple[int, int]]:
        base = length // parts
        remainder = length % parts
        ranges = []
        start = 0
        for i in range(parts):
            end = start + base + (1 if i < remainder else 0)
            ranges.append((start, end))
            start = end
        return ranges

    def define_neighbourhoods(self) -> List[Tuple[Tuple[int, int], Tuple[int, int]]]:
        width, height, _ = self.chip.dimensions
        cols = 7
        rows = 2
        x_ranges = self._split_ranges(width, cols)
        y_ranges = self._split_ranges(height, rows)
        self.neighbourhoods = [(xr, yr) for yr in y_ranges for xr in x_ranges]
        return self.neighbourhoods

    def _region_index(self, coord: Coordinate) -> int:
        x, y, _ = coord
        for idx, (xr, yr) in enumerate(self.neighbourhoods):
            if xr[0] <= x < xr[1] and yr[0] <= y < yr[1]:
                return idx
        return len(self.neighbourhoods) - 1

    def compute_gate_counts(self) -> List[int]:
        if not self.neighbourhoods:
            self.define_neighbourhoods()
        counts = [0 for _ in self.neighbourhoods]
        for coord in self.chip.gatedict.values():
            idx = self._region_index(coord)
            counts[idx] += 1
        self.counts = counts
        return counts

    def _distance(self, a: Coordinate, b: Coordinate) -> int:
        return abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2])

    def _score_net(self, net: Tuple[Coordinate, Coordinate]) -> float:
        start, end = net
        i_a = self._region_index(start)
        i_b = self._region_index(end)
        density_avg = (self.counts[i_a] + self.counts[i_b]) / 2
        max_count = max(self.counts) if self.counts else 1
        density_norm = density_avg / max_count

        dist = self._distance(start, end)
        distance_norm = dist / self.max_distance if self.max_distance else 0

        return 0.5 * density_norm + 0.5 * distance_norm

    def reorder_netlist(self) -> List[Tuple[Coordinate, Coordinate]]:
        self.compute_gate_counts()
        distances = [self._distance(a, b) for a, b in self.chip.netlist]
        self.max_distance = max(distances) if distances else 1
        scored = [(net, self._score_net(net)) for net in self.chip.netlist]
        scored.sort(key=lambda x: x[1], reverse=True)
        return [net for net, _ in scored]

    def plot_gate_density(self) -> None:
        if not self.counts:
            self.compute_gate_counts()
        width, height, _ = self.chip.dimensions
        z = np.zeros((height, width))
        for (xr, yr), count in zip(self.neighbourhoods, self.counts):
            for x in range(xr[0], xr[1]):
                for y in range(yr[0], yr[1]):
                    if 0 <= x < width and 0 <= y < height:
                        z[y][x] = count
        x = np.arange(0, width)
        y = np.arange(0, height)
        x, y = np.meshgrid(x, y)
        fig, ax = plt.subplots(subplot_kw=dict(projection='3d'))
        ls = LightSource(270, 45)
        rgb = ls.shade(z, cmap=cm.viridis, vert_exag=0.1, blend_mode='soft')
        ax.plot_surface(x, y, z, facecolors=rgb, linewidth=0, antialiased=False, shade=False)
        ax.set_title("Gate count per neighbourhood")
        plt.show()



