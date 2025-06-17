class Edge(): 
    def __init__(self, start, end): 
        self.start = start
        self.end = end
        self.occupied = False
        self.direction = tuple(e - s for s, e in zip(start, end))

        # list of gates who claim this edge as part of their landing zone 
        self.reserved = []

    # for later use
    def __eq__(self, other):
        return {self.start, self.end} == {other.start, other.end}

    def __hash__(self):
        return hash(frozenset((self.start, self.end)))