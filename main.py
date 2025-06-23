''' voeg de huidige structuur toe aan path'''
import os, sys
import datetime
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import subprocess
import copy


from visualization.visualization2 import ShowChip, CSVChipVisualizer
from code.classes.chip_class import Chip 
from code.classes.chipset_class import *
from code.classes.ChipParser import *
from code.algorithms.random import Random
from code.algorithms.full_random_illegal import full_random_illegal
from code.algorithms.full_random_legal import full_random_legal
from code.algorithms.random_within_manhattan import random_within_manhattan
from code.algorithms.breadth_first_search import *
from code.algorithms.a_star import AStar, AStarDirectional
from code.algorithms.a_starset import AStarSet, AStarSetDirectional, AStarOccupation
from code.algorithms.hill_climber import hill_climber
from code.classes.density import Density

def main():
    '''
    Interface to run algorithms, experiments and visualizations
    '''
    # Dictionary containing algorithm names as keys, and default calls as values.
    algorithms = {
        'AStar': 'AStar(mychip, crossing_penalty=300)',
        'AStarDirectional': 'AStarDirectional(mychip, crossing_penalty=300, directional_penalty=5)',
        'AStarSet': 'AStarSet(mychip, crossing_penalty=300)',
        'AStarSetDirectional': 'AStarSetDirectional(mychip, crossing_penalty=300, directional_penalty=5)',
        'AStarOccupation' : 'AStarOccupation(mychip, crossing_penalty=300, alpha=0.0001, netlist_number=9)',
        'Back to main menu': lambda: exit()
    }
    output_path = os.path.join("results", 'results_AStar_on_netlist_number_3_2025-06-18_17-53-24.csv')

    # dictionary containing menu options
    options ={
        'Run Experiment (not implemented)': run_experiment,
        'Run Algorithm': lambda: select_algorithm(algorithms),
        'Visualize from outputfile': lambda: visualize_known_file(output_path),
        'Visualize from file dialog': lambda: CSVChipVisualizer.visualize_csv(),
        'Visualize Manhattan Boxes': CSVChipVisualizer.visualize_manhattan_boxes,
        'Analyze net complexity': refer_complexity_tochip,
        'Quit': lambda: exit()
    }
    while True:
        print('\n--- MAIN MENU ---')
        
        for i, option in enumerate(options,1):
            print(f'{i}. {option}')
        try:
            choice = int(input("Enter the number of your choice: "))
            option_name = list(options.keys())[choice-1]
        except (ValueError, IndexError):
            print('Invalid input. Please enter valid number.')
            continue

        if option_name == 'Quit':
            options[option_name]()
            break
        else:
            options[option_name]()

def refer_complexity_tochip():

    for netlist_number in range(1,10):
        # print(f"netlist number is: {netlist_number}")

        gatedict,netlist,dimensions,chip_name = ChipParser.get_input(netlist_number)

        mychip = ChipSet(dimensions, netlist, gatedict)

        mychip.net_complexity(chip_name,netlist_number)

    return

def visualize_known_file(output_path):
    # call visualization from file
    CSVChipVisualizer.visualize_csv(output_path)

def run_experiment():
    pass
    return

def select_algorithm(algorithms):
    while True:
        print('\n--- CHOOSE ALGORITHM ---')
        
        for i, algorithm in enumerate(algorithms,1):
            print(f'{i}. {algorithm}')
        try:
            choice = int(input("Enter the number of your choice: "))
            algorithm_name = list(algorithms.keys())[choice-1]
        except (ValueError, IndexError):
            print('Invalid input. Please enter valid number.')
            continue

        if algorithm_name == 'Back to main menu':
            return
        else:
            netlist_number = int(input("Enter netlist_number (1-9): "))
            if netlist_number >= 1 or netlist_number <= 9:
                run_algorithm(algorithms,algorithm_name,netlist_number)
    return None

def run_algorithm(algorithms,algorithm_name,netlist_number):
    ''' allows the user to adapt the parameters
    '''
    gatedict,netlist,dimensions,chip = ChipParser.get_input(netlist_number)
    on_chipset = ['AStarSet','AStarSetDirectional','AStarOccupation']
    if algorithm_name in on_chipset:
        print('Instance of ChipSet created')
        mychip = ChipSet(dimensions, netlist, gatedict, netlist_number=netlist_number)
    else:
        print('Instance of Chip created')
        mychip = Chip(dimensions, netlist, gatedict)

    print(f'The algorithm will work on {chip} with netlist {netlist_number}')
    print('If needed edit the algorithm call (e.g., change penalties):')
    user_input = input(f'{algorithms[algorithm_name]}\n> ').strip()
    optimize = input(f'Do you want to optimize the result using hill climber? (y/n, default=n)').strip()
    eval_string = user_input or algorithms[algorithm_name]
    print(f'Launching algorithm with {eval_string}')

    working_algo = eval(eval_string, globals(), locals())
    try:
        working_algo.run()
    except AttributeError as e: 
        print(f"Error for algorithm {working_algo}: please make sure the algorithm has a method called 'run'.")
        print(f'Details: {e}')
        return
    print(f'Running the algorithm {working_algo.name} now ...')
    
    print(mychip.lz_info)

    print(f"The amount of netlines found is {len(mychip.networks)} of the total of {len(mychip.netlist)}")
    print(f"The cost before optimization is: {mychip.check_cost()}")

    output_path = output_results(mychip,algorithm_name,netlist_number, chip, optimize)
    CSVChipVisualizer.visualize_csv(output_path)

    if optimize == 'y':
        algorithm = AStar
        optimizer = hill_climber(mychip, netlist, algorithm, max_iterations=20)

        optimized_chip, netlist_order_end = optimizer.run()
        optimizer.plot_cost_vs_iterations()

        print("Hill Climber optimization completed.")
        mychip = optimized_chip

        print(f"The amount of netlines found is {len(mychip.networks)} of the total of {len(mychip.netlist)}")
        print(f"The cost after optimization is: {mychip.check_cost()}")

        output_path = output_results(mychip,algorithm_name+'_optimized',netlist_number, chip, optimize, netlist_order_end)
        CSVChipVisualizer.visualize_csv(output_path)

    return None

def output_results(mychip,algo_name,netlist_number, chip, optimize, netlist_order_end=None):
    import os
    import datetime
    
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
        # f.write(f"The gatelist is {mychip.gatelist}\n")
        # f.write(f"The size is {mychip.dimensions}\n")
        # if len(mychip.networks) != len(mychip.netlist): 
        #     f.write(f"Could not find a line for gates: {mychip.netlist[len(mychip.networks)]}")

        if optimize == 'y':
            f.write(f"The amount of netlines found is {len(mychip.networks)} of the total of {len(mychip.netlist)}\n")
            f.write(f"The cost is {mychip.check_cost()}\n")
            if netlist_order_end is not None:
                f.write(f"After optimalization the order of the netlist is: {netlist_order_end}\n")
    return output_path

# def get_input(netlist_number):
#     ''' netlist_number is directly linked to a specific chip. 
#     therefore entering the netlist number is sufficient to select chip and netlist.
#     Function returns:
#     gate_dict   : Dict[int, Coordinate]: A dictionary mapping gate IDs to (x, y, z) coordinates.
#     netlist     : List[Tuple[int, int]]: A list of tuples, where each tuple represents a connection between two gate IDs.
#     dimensions  : Tuple[int, int, int]: A tuple (width, height, layers) representing chip size. (starts at 0,0)
#     chip        : string containing name of the chip: 'chip_0', 'chip_1', 'chip_2'
#     '''
    
#     chiplist = ['chip_0','chip_0','chip_0','chip_0','chip_1','chip_1','chip_1','chip_2','chip_2','chip_2']
#     chip = chiplist[netlist_number]
    
#     gatedict = ChipParser.read_gates('data/gates&netlists/'+chip+'/print_'+chip[5:]+'.csv')
#     netlist = ChipParser.read_netlist('data/gates&netlists/'+chip+'/netlist_'+str(netlist_number)+'.csv')
#     dimensions = ChipParser.read_chip_dimensions('data/gates&netlists/'+chip+'/'+chip+'_size.csv')

#     return gatedict,netlist,dimensions,chip

if __name__ == "__main__":
    main()
