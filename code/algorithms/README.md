# Algorithms

This directory contains all routing algorithms used in the project.  Each algorithm takes a `Chip` (or `ChipSet`) instance and produces routes connecting the gates in the netlist.  Below is a short overview of the available approaches.

## Random search

* **full_random_legal** – Draws completely random paths while respecting chip boundaries and existing wires. Every step is chosen randomly from all legal edges.
* **full_random_illegal** – Variant of `full_random_legal` that ignores collisions; useful for testing because no validity checks are applied.
* **Random** – Tries to connect nets by repeatedly picking random steps towards the goal. If this is not possible it takes another direction. It restarts when stuck and keeps track of cost.
* **random_within_manhattan** – Random walk biased toward the Manhattan direction of the target. Ninety percent of the time a step is taken in the preferred direction.
* **random_with_landingzones** – Uses the landing‑zone preprocessor to first assign temporary landing spots near gates before running the basic random algorithm.

## Breadth‑First Search

* **BreadthFirstSearch (BFS)** – BFS tries to connect the gates in the netlist one by one. For every of these gate-couples that should be connected, it searches all paths that lead from the start-gate to the end-gate. It returns the shortest route it finds. 

* **BFSSet** – Similar to BFS but stores occupied edges in a set for faster look‑ups.
* **BFS_lz** / **BFSSetLz** – BFS combined with landing‑zone preprocessing.  The preprocessor assigns short "landing lanes" next to gates to reduce congestion.
* **BFS_lz_plus** / **BFSSetLzPlus** – Landing zones extended with extra antenna lanes so the first step away from a gate can be vertical.
* **BFS_lz_density** / **BFSSetLzDensity** – After landing‑zone assignment the nets are ordered by grid density to route crowded areas first.
* **BFS_lz_neighbourhood** / **BFSSetLzNeighbourhood** – Orders nets using a neighbourhood density heuristic that favours gates in busy local regions.

## A* Search

* **AStar** – A* (A-star/AStar) is a path-finding algorithm that, like BFS, explores possible routes from a start point to a goal, but it uses a “best guess” to guide its search. Instead of simply examining all paths in order of increasing length, A* keeps track of two costs for each position:
    - Actual cost so far (the number of steps taken, plus any extra penalties for things like crossing existing wires), and 
    - Estimated cost to the goal (a simple Manhattan-distance heuristic).

    By always expanding the node with the lowest sum of “cost so far” plus “estimated remaining cost,” A* zeroes in on the goal much more directly than BFS would.
* **AStarDirectional** – Adds a penalty for moving against the preferred direction of each layer, encouraging a checkerboard layer usage.
* **AStar_lz** – A* with landing‑zone preprocessing; nets start and end at assigned landing lanes.
* **AStar_lz_plus** – Landing zones with antenna extensions so that the first move can be upward.
* **AStar_lz_neighbourhood** – Combines landing zones with the neighbourhood density heuristic.
* **AStarSet** – Faster A* version that stores occupied edges in a set and works with the `ChipSet` class.
* **AStarSetDirectional** – `AStarSet` with directional layer penalties.
* **AStarSetOccupation** – `AStarSet` variant that adds penalties based on predicted global occupancy to spread wires.
* **AStarSetConflictPrevention** – `AStarSet` variant that adds penalties based on iterative recalculation during wire spreading of global occupancy and local preference scores based on relative position to the end gate, regulated by alpha and beta parameters, respectively.

## Local optimisation

* **hill_climber** – Takes an existing routing and iteratively reroutes batches of nets using one of the algorithms above.  New routings are kept if they lower the total cost.  Optional settings allow mutation of the batch size and random restarts when progress stalls.
