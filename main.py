# voeg de huidige structuur toe aan path
import os, sys
directory = os.path.dirname(os.path.realpath(__file__))
sys.path.append(os.path.join(directory, "code"))
sys.path.append(os.path.join(directory, "code", "classes"))
sys.path.append(os.path.join(directory, "code", "algoritmes"))
sys.path.append(os.path.join(directory, "data", "gates&netlists", "chip_0"))
sys.path.append(os.path.join(directory, "data", "gates&netlists", "chip_1"))
sys.path.append(os.path.join(directory, "data", "gates&netlists", "chip_2"))
sys.path.append(os.path.join(directory, "data", "gates&netlists", "test_chip"))

from code.classes import visualization
from code import chip
from code import ChipParser

if __name__ == "__main__":

def main():
    my_PARSE=ChipParser(Chip_0,net_list1)
    my_chip = Chip(width: int, height: int, layers: int)
    visualize(ChipParser.grid_dimensions, gate_dict, networks)

if __name__ == "__main__":
    main()