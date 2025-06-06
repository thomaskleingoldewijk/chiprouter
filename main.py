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

from code.classes.Visualization.py import visualize
from code.chip.py import Chip
from code.classes.ChipParser.py import ChipParser

if __name__ == "__main__":

    my_parse=ChipParser()
    gatelist = ChipParser.read_gates('chip_test_0.csv')
    netlist = ChipParser.read_netlist('netlist_test_0.csv')
    dimensions = ChipParser.read_chip_dimensions('chip_dimensions_test_0.csv')

    mychip = Chip(dimensions, netlist, gatelist)    
    mychip.loop_over_netlist()
    print(f"The netlist is {mychip.netlist}")
    print(f"The gatelist is {mychip.netlist}")
    print(f"The size is {mychip.dimensions}")
    print(f"The networks are {mychip.networks}")

    visualize(dimensions, gatelist, mychip.networks)
