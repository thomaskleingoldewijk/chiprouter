from dataclasses import dataclass, field
from typing import List, Tuple

from code.classes.chip_class import Chip, Coordinate

@dataclass
class Box:
    start: Coordinate
    end: Coordinate
    z: int = 0
    overlap_count: int = 0

    def __post_init__(self):
        x0, y0, _ = self.start
        x1, y1, _ = self.end
        self.x_min = min(x0, x1)
        self.x_max = max(x0, x1)
        self.y_min = min(y0, y1)
        self.y_max = max(y0, y1)

    def overlaps(self, other: 'Box') -> bool:
        # True if projections on both x and y overlap (inclusive)
        if self.z != other.z:
            return False
        return not (
            self.x_max < other.x_min or
            self.x_min > other.x_max or
            self.y_max < other.y_min or
            self.y_min > other.y_max
        )

class BoxesAlgorithm2:
    """Route nets by boxing: assign each net a bounding box, promote boxes to avoid overlaps per layer,
    then route Manhattan paths within each box on its final layer."""

    def __init__(self, chip: Chip):
        self.chip = chip
        self.name = "BoxesAlgorithm2"
        # initialize boxes list
        self.boxes: List[Box] = []

    def define_boxes(self) -> List[Box]:
        """Create a Box for each net (start, end)."""
        self.boxes = [Box(start, end) for start, end in self.chip.netlist]
        return self.boxes

    def compute_overlaps(self, layer: int) -> bool:
        """Count overlaps on given layer, return True if any overlap exists."""
        # reset counts
        for box in self.boxes:
            if box.z == layer:
                box.overlap_count = 0

        any_overlap = False
        for i, box in enumerate(self.boxes):
            if box.z != layer:
                continue
            for other in self.boxes[i+1:]:
                if other.z != layer:
                    continue
                if box.overlaps(other):
                    box.overlap_count += 1
                    other.overlap_count += 1
                    any_overlap = True
        return any_overlap

    def promote_boxes(self, layer: int) -> None:
        """Promote boxes on given layer based on overlap_count (highest first)."""
        # sort by descending overlap_count, promote ties arbitrarily
        for box in sorted(
            [b for b in self.boxes if b.z == layer],
            key=lambda b: b.overlap_count,
            reverse=True
        ):
            if box.overlap_count > 0:
                box.z += 1

    def assign_layers(self) -> None:
        """Run through all layers, promoting until no overlaps remain or max layer reached."""
        max_layers = self.chip.layers
        for layer in range(max_layers):
            while self.compute_overlaps(layer):
                self.promote_boxes(layer)

    def route_within_box(self, box: Box) -> List[Coordinate]:
        """Draw a simple Manhattan path on box.z between box.start and box.end."""
        path: List[Coordinate] = []
        x0, y0, _ = box.start
        x1, y1, _ = box.end
        z = box.z
        # move in x
        step = x0
        dx = 1 if x1 > x0 else -1
        while step != x1:
            path.append((step, y0, z))
            step += dx
        # move in y
        step_y = y0
        dy = 1 if y1 > y0 else -1
        while step_y != y1:
            path.append((x1, step_y, z))
            step_y += dy
        # include end
        path.append((x1, y1, z))
        return path

    def run(self) -> bool:
        """Main entry: define boxes, assign layers, and route each net."""
        self.define_boxes()
        self.assign_layers()

        # clear previous networks
        self.chip.networks.clear()
        self.chip.occupied_edges.clear()

        for box in self.boxes:
            net_path = self.route_within_box(box)
            gateA_id = self.chip.gatelist_reversed[self.boxes.start]
            gateB_id = self.chip.gatelist_reversed[self.boxes.end]

            self.chip.networks[tuple(gateA_id, gateB_id)] = net_path

            # record edges
            for a, b in zip(net_path, net_path[1:]):
                self.chip.occupied_edges.append((a, b))
                self.chip.occupied_edges.append((b, a))

        print(f"networks is {self.chip.networks}")
        
        return True
