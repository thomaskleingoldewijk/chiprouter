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

def get_input(chip,netlist):
        
    gatedict = ChipParser.read_gates('data/gates&netlists/'+chip+'/print_'+chip[5:]+'.csv')
    netlist = ChipParser.read_netlist('data/gates&netlists/'+chip+'/'+netlist+'.csv')
    dimensions = ChipParser.read_chip_dimensions('data/gates&netlists/'+chip+'/'+chip+'_size.csv')

    return gatedict,netlist,dimensions

def main():

    # this call generates gatedict,netlist,dimensions based on name of chip and netlist 
    # possible chip_x[netlist_y] configurations are chip_0,netlist_y [where y=0,1,2,3], chip_1,netlist_y [y=4,5,6] and chip_2,netlist_y [y=7,8,9]
    gatedict,netlist,dimensions = get_input('chip_0','netlist_3')

    mychip = Chip(dimensions, netlist, gatedict)
    algoritm = Random(mychip)
    algoritm.loop_over_netlist()

    # print(f"The netlist is {mychip.netlist}")
    # print(f"The gatelist is {mychip.gatelist}")
    # print(f"The size is {mychip.dimensions}")
    # print(f"The networks are {mychip.networks}\n")
    print()
    print(f"The increasing cost after every new netline: {mychip.cost}")
    print(f"The total cost after all netlines: {mychip.check_cost()}")
    print(f"The amount of netlines found is {len(mychip.networks)} of the total of {len(mychip.netlist)}")
    
    if len(mychip.networks) != len(mychip.netlist): 
        print(f"Could not find a line for gates: {mychip.netlist[len(mychip.networks)-1]}")

    # print(f"The occupied edges are {mychip.occupied_edges}")
    
    myPlot = ShowChip(dimensions, gatedict, mychip.networks)
    myPlot.display()

if __name__ == "__main__":
    main()
