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
from visualization.visualization2 import ShowChip, CSVChipVisualizer

from code.classes.chip_class import Chip 
from code.classes.ChipParser import ChipParser
from code.algorithms.random import Random
from code.algorithms.boxes2 import BoxesAlgorithm2
from code.algorithms.full_random_illegal import full_random_illegal
from code.algorithms.full_random_legal import full_random_legal
from code.algorithms.random_within_manhattan import random_within_manhattan
from code.algorithms.heuristics import heuristics
from code.algorithms.breath_first_search import BreadthFirstSearch
from code.algorithms.a_star import A_Star
from code.algorithms.a_star_dir import A_Star_dir
from code.algorithms.hill_climber import hill_climber

def get_input(netlist_number):
    chiplist = ['chip_0','chip_0','chip_0','chip_0','chip_1','chip_1','chip_1','chip_2','chip_2','chip_2']
    chip = chiplist[netlist_number]
    gatedict = ChipParser.read_gates('data/gates&netlists/'+chip+'/print_'+chip[5:]+'.csv')
    netlist = ChipParser.read_netlist('data/gates&netlists/'+chip+'/netlist_'+str(netlist_number)+'.csv')
    dimensions = ChipParser.read_chip_dimensions('data/gates&netlists/'+chip+'/'+chip+'_size.csv')

    return gatedict,netlist,dimensions,chip

def main():

    # this call generates gatedict,netlist,dimensions based on number of the netlist
    # possible chip/netlist configurations are chip_0 with netlist_0, _1, _2 or _3, chip_1 with netlist_4, _5 or _6 and chip_2 with netlist_7, _8 or _9]
    netlist_number = 5
    gatedict,netlist,dimensions,chip = get_input(netlist_number)
    
    # allowing calling multiple algorithms
    algorithms = [A_Star]
    for algo in algorithms: 
        mychip = Chip(dimensions, netlist, gatedict) 
        working_algo = algo(mychip)
        algo_name = working_algo.name

        # run the algorithm, and catch any errors if the algorithm is not implemented correctly
        print(f"Running the algorithm {algo_name} now...")
        working_algo.run()
        print(f"The amount of netlines found is {len(mychip.networks)} of the total of {len(mychip.netlist)}")
        print(f"The cost before optimization is: {mychip.check_cost()}")


        optimizer_on = True
        if optimizer_on: 
            # vizualize before optimization
            name = "before optimalization"
            myPlot = ShowChip(name, dimensions, gatedict, list(mychip.networks.values()))
            myPlot.display()

            netlist_order = netlist
            optimizer = hill_climber(mychip, netlist_order)
            netlist_order_start = optimizer.netlist_order

            optimized_chip = optimizer.run()
            netlist_order_end = optimizer.netlist_order

            print("Hill Climber optimization completed.")
            mychip = optimized_chip

            print(f"The amount of netlines found is {len(mychip.networks)} of the total of {len(mychip.netlist)}")
            print(f"The cost after optimization is: {mychip.check_cost()}")

            # except AttributeError: 
            #     print(f"Error for algorithm {algo_name}: please make sure the algorithm {algo} has a method called 'run'.")
            #     continue

            # create new filename to save the results of each algorithm
            ct = datetime.datetime.now()
            ct = ct.strftime('%Y-%m-%d_%H-%M-%S')

            filename = f"results_{algo_name}_on_netlist_number_{netlist_number}_{ct}.csv"

            # ensure it saves the results in the proper directory
            output_path = os.path.join("results", filename)

            # save the results of each algorithm to a file 
            with open(output_path, "w") as f: 
                f.write("net,wires\n")
                # outputing gate ID's and the netlines
                list_of_nets = []
                for k, v in mychip.networks.items():
                    f.write(f"\"{k}\", \"{v}\"\n")
                    list_of_nets.append(v)
                f.write(f"{chip}_net_{netlist_number},{mychip.check_cost()}\n")

            # optional additional prints:  
            # f.write(f"The netlist is {mychip.netlist}\n")
            f.write(f"The amount of netlines found is {len(mychip.networks)} of the total of {len(mychip.netlist)}\n")
            # f.write(f"The gatelist is {mychip.gatelist}\n")
            # f.write(f"The size is {mychip.dimensions}\n")
            f.write(f"The cost is {mychip.check_cost()}\n")
            f.write(f"Before optimalization the order of the netlist is: {netlist_order_start}\n")
            f.write(f"After optimalization the order of the netlist is: {netlist_order_end}\n")
            # if len(mychip.networks) != len(mychip.netlist): 
            #     f.write(f"Could not find a line for gates: {mychip.netlist[len(mychip.networks)]}")

        # Visualize the results per algorithm
        if optimizer_on: 
            name = "After optimization"
        else: 
            name = "No optimzation used"
        
        myPlot = ShowChip(name, dimensions, gatedict, list(mychip.networks.values()))
        myPlot.display()

    else:   
        # Visualize heuristic congestion heatmap
        print(f"Computing heuristic heatmap for {algo_name}...")
        h = heuristics(mychip)
        h.define_boxes()
        h.compute_overlaps()
        h.plot_heatmap()

if __name__ == "__main__":
    main()
