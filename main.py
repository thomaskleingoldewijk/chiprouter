''' voeg de huidige structuur toe aan path'''
import os, sys

# directory = os.path.dirname(os.path.realpath(__file__))
# sys.path.append(os.path.join(directory, "code"))
# sys.path.append(os.path.join(directory, "code", "classes"))
# sys.path.append(os.path.join(directory, "code", "algoritmes"))
# sys.path.append(os.path.join(directory, "data", "gates&netlists", "chip_0"))
# sys.path.append(os.path.join(directory, "data", "gates&netlists", "chip_1"))
# path = sys.path.append(os.path.join(directory, "data", "gates&netlists", "chip_2"))
# test_chip_path = sys.path.append(os.path.join(directory, "data", "gates&netlists", "test_chip"))


# from code.classes.Visualization import visualize
from visualization.visualization2 import ShowChip

from code.classes.chip_class import Chip 
from code.classes.ChipParser import ChipParser
from code.algorithms.random import Random


def main():
    if True: # chip_0, netlist 0, 1, 2 of 3
        my_parse = ChipParser()
        gatedict = ChipParser.read_gates('data/gates&netlists/chip_0/print_0.csv')
        netlist = ChipParser.read_netlist('data/gates&netlists/chip_0/netlist_3.csv')
        dimensions = ChipParser.read_chip_dimensions('data/gates&netlists/chip_0/chip_0_size.csv')
    elif False: #chip_1 netlist 4, 5 of 6
        my_parse = ChipParser()
        gatedict = ChipParser.read_gates('data/gates&netlists/chip_1/print_1.csv')
        netlist = ChipParser.read_netlist('data/gates&netlists/chip_1/netlist_6.csv')
        dimensions = ChipParser.read_chip_dimensions('data/gates&netlists/chip_1/chip_1_size.csv')
    else:    # chip_2   netlist 7, 8 of 9
        my_parse = ChipParser()
        gatedict = ChipParser.read_gates('data/gates&netlists/chip_2/print_2.csv')
        netlist = ChipParser.read_netlist('data/gates&netlists/chip_2/netlist_7.csv')
        dimensions = ChipParser.read_chip_dimensions('data/gates&netlists/chip_2/chip_2_size.csv')

    mychip = Chip(dimensions, netlist, gatedict) 
    algoritm = Random(mychip)
    algoritm.loop_over_netlist()

    print(f"The netlist is {mychip.netlist}")
    print(len(mychip.netlist))
    print(f"The gatelist is {mychip.gatelist}")
    print(f"The size is {mychip.dimensions}")
    print(f"The networks are {mychip.networks}")
    print(len(mychip.networks))
    print(f"The cost is {mychip.cost}")
    print(f"The occupied edges are {mychip.occupied_edges}")
    
    myPlot = ShowChip(dimensions, gatedict, mychip.networks)
    myPlot.plotchip(dimensions, gatedict, mychip.networks)

    # visualize(dimensions, gatedict, mychip.networks)

if __name__ == "__main__":
    main()
