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


from code.classes.Visualization import visualize
from code.chip import Chip
from code.classes.ChipParser import ChipParser

def main():
    my_parse = ChipParser()
    gatelist = ChipParser.read_gates('data/gates&netlists/chip_test_0/print_test_0.csv')
    netlist = ChipParser.read_netlist('data/gates&netlists/chip_test_0/netlist_test_0.csv')
    dimensions = ChipParser.read_chip_dimensions('data/gates&netlists/chip_test_0/chip_test_0_size.csv')

    mychip = Chip(dimensions, netlist, gatelist) 
 
    mychip.loop_over_netlist()
    print(f"The netlist is {mychip.netlist}")
    print(f"The gatelist is {mychip.gatelist}")
    print(f"The size is {mychip.dimensions}")
    print(f"The networks are {mychip.networks}\n")
    print(f"The cost is {mychip.cost}")

    visualize(dimensions, gatelist, mychip.networks)
    

if __name__ == "__main__":
    main()
