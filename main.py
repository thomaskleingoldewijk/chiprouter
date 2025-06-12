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
from code.algorithms.random import Random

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
    gatedict,netlist,dimensions = get_input(3)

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

    print(f" edges: {mychip.occupied_edges}")
    print(f" netlines: {mychip.networks}")

    # print(f"The occupied edges are {mychip.occupied_edges}")
    
    myPlot = ShowChip(dimensions, gatedict, mychip.networks)
    myPlot.display()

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
