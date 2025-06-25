from typing import List, Tuple
from code.classes.chip import Chip, Coordinate
from code.classes.edge import Edge
from collections import defaultdict
import matplotlib.pyplot as plt
import numpy as np
import random
from code.classes.boxes import Box


class Density:
    """Analyze overlap density between nets."""

    def __init__(self, chip: Chip):
        self.chip = chip
        self.name = "heuristics"
        self.boxes: List[Box] = []

    def define_boxes(self) -> List[Box]:
        """
        Create a bounding box for each net in the netlist.

        Returns
        -------
        boxes : list of Box
            One Box(start, end) for each net in chip.netlist.
        """
        self.boxes = [Box(start, end) for start, end in self.chip.netlist]
        return self.boxes

    def compute_overlaps(self):
        """
        Count pairwise overlaps among all boxes on layer z=0.

        Returns
        -------
        None
        """
        self.heatmap = defaultdict(int)
        for box in self.boxes:
            for other in self.boxes:
                if box != other and box.overlaps(other):
                    box.overlap_count += 1
                    area = box.overlaps(other)
                    for x, y in area:
                        self.heatmap[(x, y, 0)] += 1

    def plot_heatmap(self):
        """
        Render a 3D surface plot of the computed overlap heatmap.

        Returns
        -------
        None
        """
        width, height, _ = self.chip.dimensions
        z = np.zeros((height, width))
        for (x, y, z0), count in self.heatmap.items():
            if z0 == 0 and 0 <= y < height and 0 <= x < width:
                z[y][x] += count

        x = np.arange(width)
        y = np.arange(height)
        x, y = np.meshgrid(x, y)

        fig, ax = plt.subplots(subplot_kw=dict(projection='3d'))
        from matplotlib.colors import LightSource
        ls = LightSource(270, 45)
        rgb = ls.shade(z, cmap=plt.cm.gist_earth, vert_exag=0.1, blend_mode='soft')
        ax.plot_surface(x, y, z, facecolors=rgb, linewidth=0, antialiased=False, shade=False)
        ax.set_title("Overlap Heatmap (Layer z=0)")
        plt.show()

    def reorder_netlist_by_density(self) -> List[Tuple[Coordinate, Coordinate]]:
        """
        Return the netlist sorted by descending overlap count.

        Nets with equal counts are randomly shuffled among themselves.

        Returns
        -------
        ordered_netlist : list of tuple
            The input netlist reordered so that denser nets come first.
        """
        if not self.boxes:
            self.define_boxes()
        self.compute_overlaps()

        buckets = defaultdict(list)
        for box, net in zip(self.boxes, self.chip.netlist):
            buckets[box.overlap_count].append(net)

        ordered = []
        for count in sorted(buckets.keys(), reverse=True):
            group = buckets[count]
            random.shuffle(group)
            ordered.extend(group)
        return ordered


class NeighborhoodDensity:
    """Score nets based on local gate density and Manhattan distance."""

    def __init__(self, chip: Chip, regions: int = 14) -> None:
        """
        Initialize with a chip and number of regions.

        Arguments
        ---------
        chip : Chip
            Chip instance containing gate locations.
        regions : int
            How many subregions to divide the grid into.
        """
        self.chip = chip
        self.regions = regions
        self.neighbourhoods: List[Tuple[Tuple[int,int], Tuple[int,int]]] = []
        self.counts: List[int] = []
        self.max_distance: int = 1

    def _split_ranges(self, length: int, parts: int) -> List[Tuple[int, int]]:
        """
        Split a 1D length into roughly equal integer intervals.

        Arguments
        ---------
        length : int
            Total size (width or height).
        parts : int
            Number of segments to divide into.

        Returns
        -------
        ranges : list of tuple
            Each tuple is (start, end) for one interval.
        """
        base = length // parts
        rem = length % parts
        out = []
        start = 0
        for i in range(parts):
            end = start + base + (1 if i < rem else 0)
            out.append((start, end))
            start = end
        return out

    def define_neighbourhoods(self) -> List[Tuple[Tuple[int,int], Tuple[int,int]]]:
        """
        Partition the chip grid into rectangular neighbourhoods.

        Returns
        -------
        neighbourhoods : list of tuple
            Each entry is ((x_start, x_end), (y_start, y_end)).
        """
        W, H, _ = self.chip.dimensions
        cols, rows = 7, 2
        xs = self._split_ranges(W, cols)
        ys = self._split_ranges(H, rows)
        self.neighbourhoods = [(xr, yr) for yr in ys for xr in xs]
        return self.neighbourhoods

    def _region_index(self, coord: Coordinate) -> int:
        """
        Find which neighbourhood contains a given coordinate.

        Arguments
        ---------
        coord : tuple
            (x, y, z) coordinate to classify.

        Returns
        -------
        idx : int
            Index into self.neighbourhoods of the containing region.
        """
        x, y, _ = coord
        for i, (xr, yr) in enumerate(self.neighbourhoods):
            if xr[0] <= x < xr[1] and yr[0] <= y < yr[1]:
                return i
        return len(self.neighbourhoods) - 1

    def compute_gate_counts(self) -> List[int]:
        """
        Count how many gates fall into each neighbourhood.

        Returns
        -------
        counts : list of int
            Number of gates in each region, in order of self.neighbourhoods.
        """
        if not self.neighbourhoods:
            self.define_neighbourhoods()
        counts = [0] * len(self.neighbourhoods)
        for coord in self.chip.gatedict.values():
            idx = self._region_index(coord)
            counts[idx] += 1
        self.counts = counts
        return counts

    def _distance(self, a: Coordinate, b: Coordinate) -> int:
        """
        Compute Manhattan distance between two 3D points.

        Arguments
        ---------
        a : tuple
            (x, y, z) of first point.
        b : tuple
            (x, y, z) of second point.

        Returns
        -------
        dist : int
            |x1-x2| + |y1-y2| + |z1-z2|.
        """
        return abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2])

    def _score_net(self, net: Tuple[Coordinate, Coordinate]) -> float:
        """
        Compute a combined density–distance score for a single net.

        Arguments
        ---------
        net : tuple of coord
            (start, end) coordinates of the net.

        Returns
        -------
        score : float
            0.5*(normalized gate density) + 0.5*(normalized distance).
        """
        a, b = net
        ia, ib = self._region_index(a), self._region_index(b)
        avg_den = (self.counts[ia] + self.counts[ib]) / 2
        max_den = max(self.counts) if self.counts else 1
        dn = avg_den / max_den

        dist = self._distance(a, b)
        maxd = self.max_distance or 1
        dd = dist / maxd

        return 0.5 * dn + 0.5 * dd

    def reorder_netlist(self) -> List[Tuple[Coordinate, Coordinate]]:
        """
        Return the netlist sorted by decreasing density–distance score.

        Returns
        -------
        ordered : list of tuple
            Nets ordered from highest to lowest score.
        """
        self.compute_gate_counts()
        dists = [self._distance(a, b) for a, b in self.chip.netlist]
        self.max_distance = max(dists) if dists else 1
        scored = [(net, self._score_net(net)) for net in self.chip.netlist]
        scored.sort(key=lambda x: x[1], reverse=True)
        return [net for net, _ in scored]

    def plot_gate_density(self) -> None:
        """
        Plot a 3D surface of gate counts per neighbourhood.

        Returns
        -------
        None
        """
        if not self.counts:
            self.compute_gate_counts()
        W, H, _ = self.chip.dimensions
        z = np.zeros((H, W))
        for (xr, yr), cnt in zip(self.neighbourhoods, self.counts):
            for x in range(xr[0], xr[1]):
                for y in range(yr[0], yr[1]):
                    if 0 <= x < W and 0 <= y < H:
                        z[y, x] = cnt

        x = np.arange(W)
        y = np.arange(H)
        x, y = np.meshgrid(x, y)

        fig, ax = plt.subplots(subplot_kw=dict(projection='3d'))
        from matplotlib import cm
        from matplotlib.colors import LightSource
        ls = LightSource(270, 45)
        rgb = ls.shade(z, cmap=cm.viridis, vert_exag=0.1, blend_mode='soft')
        ax.plot_surface(x, y, z, facecolors=rgb, linewidth=0, antialiased=False, shade=False)
        ax.set_title("Gate count per neighbourhood")
        plt.show()




