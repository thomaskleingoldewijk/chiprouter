from visualization.visualization2 import ShowChip 
from code.classes.ChipParser import ChipParser

my_parse = ChipParser()
gatedict = ChipParser.read_gates('data/gates&netlists/chip_0/print_0.csv')
netlist = ChipParser.read_netlist('data/gates&netlists/chip_0/netlist_3.csv')
dimensions = ChipParser.read_chip_dimensions('data/gates&netlists/chip_0/chip_0_size.csv')
networks = [[(1, 5, 0), [2, 5, 0], [3, 5, 0], [4, 5, 0], [5, 5, 0], [6, 5, 0]], [(1, 5, 0), [1, 4, 0], [2, 4, 0], [3, 4, 0], [4, 4, 0]], [(1, 5, 0), [1, 5, 1], [1, 4, 1], [2, 4, 1], [3, 4, 1], [4, 4, 1], [4, 3, 1], [5, 3, 1], [6, 3, 1], [6, 2, 1], [6, 2, 0]], [(1, 5, 0), [0, 5, 0], [0, 4, 0], [1, 4, 0], [1, 3, 0], [2, 3, 0], [2, 2, 0], [2, 1, 0], [3, 1, 0]], [(6, 5, 0), [6, 4, 0], [5, 4, 0], [4, 4, 0]]]

myPlot = ShowChip(dimensions, gatedict, networks)
myPlot.plotchip(dimensions, gatedict, networks)
