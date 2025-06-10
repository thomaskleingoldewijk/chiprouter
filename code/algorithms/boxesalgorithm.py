from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from code.classes.chip_class import Chip

Coordinate = Tuple[int, int, int]


@dataclass(eq=False)
class Box:
    """Container for a net bounding rectangle on a specific layer."""

    net: Tuple[Coordinate, Coordinate]
    start: Coordinate
    end: Coordinate
    layer: int = 0
    xmin: int = field(init=False)
    xmax: int = field(init=False)
    ymin: int = field(init=False)
    ymax: int = field(init=False)

    def __post_init__(self) -> None:
        self.xmin = min(self.start[0], self.end[0])
        self.xmax = max(self.start[0], self.end[0])
        self.ymin = min(self.start[1], self.end[1])
        self.ymax = max(self.start[1], self.end[1])

    def overlaps(self, other: "Box") -> bool:
        """Check if two boxes overlap on the same layer."""
        if self.layer != other.layer:
            return False
        return not (
            self.xmax < other.xmin
            or other.xmax < self.xmin
            or self.ymax < other.ymin
            or other.ymax < self.ymin
        )

    def __hash__(self) -> int:  # allow usage as dict key
        return id(self)


class BoxesAlgorithm:
    """Greedy box-based net routing heuristic."""

    def __init__(self, chip: Chip) -> None:
        self.chip = chip
        self.name = "BoxesAlgorithm"
        self.max_layer = chip.layers - 1
        self.boxes: List[Box] = [Box(net, net[0], net[1]) for net in chip.netlist]
        self.layer_dict: Dict[int, List[Box]] = {i: [] for i in range(self.max_layer + 1)}
        for box in self.boxes:
            self.layer_dict[0].append(box)

    def run(self) -> None:
        """Run the placement and routing procedure."""
        self._resolve_overlaps()
        self._route_all()

    def _resolve_overlaps(self) -> None:
        """Promote boxes until layers have no overlaps or top reached."""
        moved = True
        while moved:
            moved = False
            for layer in range(self.max_layer + 1):
                boxes = list(self.layer_dict.get(layer, []))
                if not boxes:
                    continue
                overlap_counts: Dict[Box, int] = {b: 0 for b in boxes}
                # tally overlaps
                for i in range(len(boxes)):
                    for j in range(i + 1, len(boxes)):
                        b1, b2 = boxes[i], boxes[j]
                        if b1.overlaps(b2):
                            overlap_counts[b1] += 1
                            overlap_counts[b2] += 1
                # promote boxes with most overlaps first
                for box, count in sorted(overlap_counts.items(), key=lambda x: x[1], reverse=True):
                    if count > 0 and box.layer < self.max_layer:
                        self.layer_dict[layer].remove(box)
                        box.layer += 1
                        self.layer_dict[box.layer].append(box)
                        moved = True

    def _route_all(self) -> None:
        """After placement, route each box using Manhattan paths."""
        for box in self.boxes:
            path = self._manhattan_route(box)
            self.chip.networks.append(path)
            for i in range(len(path) - 1):
                self.chip.occupied_edges.append((path[i], path[i + 1]))

            # update the chip's cost after routing each box
            self.chip.cost.append(self.chip.check_cost())

    def _manhattan_route(self, box: Box) -> List[Coordinate]:
        """Create a simple Manhattan path for the net inside its box."""
        sx, sy, sz = box.start
        ex, ey, ez = box.end
        layer = box.layer
        path = [(sx, sy, sz)]
        x, y, z = sx, sy, sz
        while z < layer:
            z += 1
            path.append((x, y, z))
        while x != ex:
            x += 1 if ex > x else -1
            path.append((x, y, z))
        while y != ey:
            y += 1 if ey > y else -1
            path.append((x, y, z))
        while z > ez:
            z -= 1
            path.append((x, y, z))
        return path