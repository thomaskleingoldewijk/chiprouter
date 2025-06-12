''' voeg de huidige structuur toe aan path'''
import os, sys
import datetime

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
from code.algorithms.boxesalgorithm import BoxesAlgorithm

def get_input(netlist_number):
    chiplist = ['chip_0','chip_0','chip_0','chip_0','chip_1','chip_1','chip_1','chip_2','chip_2','chip_2']
    chip = chiplist[netlist_number]
    gatedict = ChipParser.read_gates('data/gates&netlists/'+chip+'/print_'+chip[5:]+'.csv')
    netlist = ChipParser.read_netlist('data/gates&netlists/'+chip+'/netlist_'+str(netlist_number)+'.csv')
    dimensions = ChipParser.read_chip_dimensions('data/gates&netlists/'+chip+'/'+chip+'_size.csv')

    return gatedict,netlist,dimensions

def main():

    # this call generates gatedict,netlist,dimensions based on number of the netlist
    # possible chip/netlist configurations are chip_0 with netlist_0, _1, _2 or _3, chip_1 with netlist_4, _5 or _6 and chip_2 with netlist_7, _8 or _9]
    gatedict,netlist,dimensions = get_input(4)
    gatedict,netlist,dimensions = get_input(4)
    # allowing calling multiple algorithms
    algorithms = [Random, BoxesAlgorithm]
    for algo in algorithms: 
        mychip = Chip(dimensions, netlist, gatedict) 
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
        ct = datetime.datetime.now()
        ct = ct.strftime('%Y-%m-%d_%H-%M-%S')
        filename = f"results_{algo_name}_on_{mychip.dimensions}_{ct}.txt"

        filename = f"results_{algo_name}_on_{mychip.dimensions}_{ct}"

        # ensure it saves the results in the proper directory
        output_path = os.path.join("results", filename)

        # save the results of each algorithm to a file 
        with open(output_path, "w") as f: 
            f.write(f"The netlist is {mychip.netlist}\n")
            f.write(f"The amount of netlines found is {len(mychip.networks)} of the total of {len(mychip.netlist)}\n")
            f.write(f"The gatelist is {mychip.gatelist}\n")
            f.write(f"The size is {mychip.dimensions}\n")
            f.write(f"The networks are {mychip.networks}\n")
            f.write(f"The cost is {mychip.cost}\n")
            f.write(f"The final cost is {mychip.check_cost()}\n")
            if len(mychip.networks) != len(mychip.netlist): 
                f.write(f"Could not find a line for gates: {mychip.netlist[len(mychip.networks)]}")
            # Note to self: we should check whether this is the right way to save the occupied edges:
            # f.write(f"There are {len(mychip.occupied_edges)} occupied edges.\n")

        # Visualize the results per algorithm (can later be changed to a single visualization function)
        myPlot = ShowChip(dimensions, gatedict, mychip.networks)
        myPlot.display()
    
if __name__ == "__main__":
    main()






