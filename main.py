''' voeg de huidige structuur toe aan path'''
import os, sys
import random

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
from code.algorithms.random_1 import Random_1
from code.algorithms.boxesalgorithm import BoxesAlgorithm, Box

def main():
    if False: # chip_0, netlist 0, 1, 2 of 3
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

    # Initialize the parser and read the chip data
    my_parse = ChipParser()
    gatelist = ChipParser.read_gates('data/gates&netlists/chip_2/print_2.csv')
    netlist = ChipParser.read_netlist('data/gates&netlists/chip_2/netlist_7.csv')
    dimensions = ChipParser.read_chip_dimensions('data/gates&netlists/chip_2/chip_2_size.csv')

    mychip = Chip(dimensions, netlist, gatedict) 
    algoritm = Random_1(mychip)
    algoritm.loop_over_netlist()

    print(f"The netlist is {mychip.netlist}")
    print(f"The gatelist is {mychip.gatelist}")
    print(f"The size is {mychip.dimensions}")
    print(f"The networks are {mychip.networks}\n")
    print(f"The cost is {mychip.cost}")
    
    myPlot = ShowChip(dimensions, gatedict, mychip.networks)
    myPlot.plotchip(dimensions, gatedict, mychip.networks)

    # visualize(dimensions, gatedict, mychip.networks)

    # allowing calling multiple algorithms
    algorithms = [Random_1, BoxesAlgorithm]
    for algo in algorithms: 
        mychip = Chip(dimensions, netlist, gatelist) 
        working_algo = algo(mychip)
        algo_name = working_algo.name
        
        # run the algorithm, and catch any errors if the algorithm is not implemented correctly
        print(f"Running the algorithm {algo_name} now...")
        try: 
            # note that each algorithm must have 'run()' as final method 
            working_algo.run()
        except AttributeError: 
            print(f"Error for algorithm {algo_name}: please make sure the algorithm {algo} has a method called 'run'.")
            continue

        # create new filename to save the results of each algorithm
        # adding random subscipt to avoid overwriting files for chips with same algorithm and dimensions
        random_variable = random.randint(0, 9999)  
        filename = f"results_{algo_name}_on_{mychip.dimensions}_{random_variable}"

        # ensure it saves the results in the proper directory
        output_path = os.path.join("results", filename)

        # save the results of each algorithm to a file 
        with open(output_path, "w") as f: 
            f.write(f"The netlist is {mychip.netlist}\n")
            f.write(f"The total length of the netlist is {len(mychip.netlist)}\n")
            f.write(f"The gatelist is {mychip.gatelist}\n")
            f.write(f"The size is {mychip.dimensions}\n")
            f.write(f"The networks are {mychip.networks}\n")
            f.write(f"The cost is {mychip.cost}\n")
            f.write(f"The final cost is {mychip.check_cost()}\n")
            # Note to self: we should check whether this is the right way to save the occupied edges:
            # f.write(f"There are {len(mychip.occupied_edges)} occupied edges.\n")

        # Visualize the results per algorithm (can later be changed to a single visualization function)
        visualize(dimensions, gatelist, mychip.networks)
    
if __name__ == "__main__":
    main()



# comments TkG
# - Camille, ik heb jouw final method aangepast naar run() ipv loop_over_netlist(), zodat we een uniforme call hebben over alle algoritmen. 
# - resultaten results genoemd, omdat dat de standaard naam is voor f.write()
# - moeten nog de output in het goede format wegschrijven, maar wel fijn om het iig nu wat informatiever te hebben, met cost enzo ook erbij 
# - we moeten nog even bijhouden hoeveel collisions er zijn
