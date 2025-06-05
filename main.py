''' voeg de huidige structuur toe aan path'''
# import os, sys

# directory = os.path.dirname(os.path.realpath(__file__))
# sys.path.append(os.path.join(directory, "code"))
# sys.path.append(os.path.join(directory, "code", "classes"))
# sys.path.append(os.path.join(directory, "code", "algoritmes"))
# sys.path.append(os.path.join(directory, "data", "gates&netlists", "chip_0"))
# sys.path.append(os.path.join(directory, "data", "gates&netlists", "chip_1"))
# sys.path.append(os.path.join(directory, "data", "gates&netlists", "chip_2"))
# sys.path.append(os.path.join(directory, "data", "gates&netlists", "test_chip"))

from code.classes import visualization.py
from code.algorithms import chip
from code.classes import ChipParser

if __name__ == "__main__":

    my_parse=ChipParser(Chip_test_0,netlist_test_0)
    visualize(ChipParser.read_chip_dimensions, ChipParser.gate_dict, ChipParser.networks)
