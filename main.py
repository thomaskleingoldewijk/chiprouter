import os, sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import datetime
import numpy as np
import copy 
import matplotlib.pyplot as plt
import pandas as pd
import time 
import subprocess
import copy

from visualization.visualization2 import ShowChip, CSVChipVisualizer
from code.classes.chip import Chip 
from code.classes.chipset import *
from code.classes.chipparser import *
from code.algorithms.full_random_illegal import full_random_illegal
from code.algorithms.full_random_legal import full_random_legal
from code.algorithms.random_within_manhattan import random_within_manhattan
from code.algorithms.breadth_first_set_search import *
from code.algorithms.random import Random
from code.algorithms.breadth_first_search import * 
from code.algorithms.a_star import *
from code.algorithms.a_starset import *
from code.algorithms.hill_climber import hill_climber
from code.classes.density import Density
from code.classes.experiment import Experiment
from code.export import output_check50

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
        'AStarSetOccupation' : 'AStarSetOccupation(mychip, crossing_penalty=300, alpha=0.0001, netlist_number=9)',
        'Random': 'Random(mychip)',
        'Breadth first search': 'BreadthFirstSearch(mychip)',
        'BFSSet' : 'BFSSet(mychip)',
        'BFSSetLz' : 'BFSSetLz(mychip)',
        'BFSSet with neighbourhood heuristic': 'BFS_lz_neighbourhood(mychip)',
        'BFSSetLzPlus' : 'BFSSetLzPlus(mychip)',
        'AStar with Landing Zones': 'AStar_lz(mychip)',
        'AStar with Antennas': 'AStar_lz_plus(mychip)', 
        'Back to main menu': lambda: exit()
    }
    output_path = os.path.join("results", 'results_AStar_on_netlist_number_3_2025-06-18_17-53-24.csv')

    # dictionary containing menu options
    options ={
        'Run Experiment': run_experiment(),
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
    print("\n--- RUNNING EXPERIMENT ---")

    # Select netlist
    netlist_number = int(input("Enter netlist_number (1-9): "))
    gatedict, netlist, dimensions, chip = get_input(netlist_number)

    # Select trials
    trials = int(input("How many trials do you want to run?"))

    # Select algorithm
    algorithms = {
        'Random': Random,
        'Random Manhattan': random_within_manhattan,
        'Random Legal': full_random_legal,
        'BreadthFirstSearch': BreadthFirstSearch,
        'BFSSet': BFSSet,
        'BFSSet with Landing Zones': BFSSetLz,
        'BFSSet with Antennas': BFSSetLzPlus,
        'BFSSet with Density shuffling': BFSSetLzDensity,
        'BFS with Landing Zones': BFS_lz,
        'BFS with Antennas': BFS_lz_plus,
        'BFS with Density shuffling': BFS_lz_density,
        'BFS with neighbourhood heuristic': BFS_lz_neighbourhood,
        'AStar with Landing Zones': AStar_lz,
        'AStar with Antennas': AStar_lz_plus,
        'AStar': AStar,
        'AStar neighbourhood': AStar_lz_neighbourhood,
        'AStarDirectional': AStarDirectional,
        'AStarSet': AStarSet,
    }

    print("\nChoose algorithm:")
    for i, name in enumerate(algorithms, 1):
        print(f"{i}. {name}")
    choice = int(input("> "))
    algorithm_name = list(algorithms.keys())[choice - 1]
    AlgorithmClass = algorithms[algorithm_name]

    optimize = input(f'Do you want to optimize the result using hill climber? (y/n, default=y)').strip()
    shuffle = input(f'Do you want to shuffle the netlist? (y/n, default=n)').strip()
    exp = Experiment(shuffle_netlist=shuffle, netlist_number=netlist_number, hillclimb=optimize, trials=trials, algorithm_class=AlgorithmClass, netlist=netlist, gatedict=gatedict, dimensions=dimensions)
    exp.run()
    
    return exp.df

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
    on_chipset = ['AStarSet','AStarSetDirectional','AStarSetOccupation',
        'BFSSet', 'BFSSetLz', 'BFSSetLzDensity', 'BFSSetLzDensity', 'BFSSetLzPlus']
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
    
    # print(mychip.lz_info)
    print(f"The amount of netlines found is {len(mychip.networks)} of the total of {len(mychip.netlist)}")
    print(f"The cost before optimization is: {mychip.check_cost()}")

    stop_counter = 0
    while len(mychip.networks) != len(mychip.netlist) and stop_counter < 100:
        print('Trying again to find all the netlines')
        working_algo.run()
        print(f'Running the algorithm {working_algo.name} now ...')
        stop_counter += 1

    if stop_counter == 100: 
        print(f"The algorithm {working_algo.name} could not make all the netlines")


    # --- Set up folder structure for this single run ---
    ct = datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
    base_dir = os.path.dirname(os.path.abspath(__file__))
    results_root = os.path.join(base_dir, 'results', 'Single_Runs')
    run_folder = f'Run_Netlist{netlist_number}_{working_algo.name}_HC({optimize})_{ct}'
    run_path = os.path.join(results_root, run_folder)
    os.makedirs(run_path, exist_ok=True)

    # Save the result of the initial run
    check50_name = f'output_{working_algo.name}_netlist{netlist_number}.csv'
    check50_path = os.path.join(run_path, check50_name)
    output_check50(mychip, check50_path, working_algo.name, netlist_number)

    #CSVChipVisualizer.visualize_csv(check50_path)

    if optimize == 'y':
        algorithm = AStar
        optimizer = hill_climber(mychip, netlist, algorithm, max_iterations=10000, max_no_improvement=500)
        netlist_order_start = copy.deepcopy(netlist)

        optimized_chip, netlist_order_end, cost_list = optimizer.run()

        plot_path = os.path.join(run_path, 'hc_plot')
        optimizer.plot_cost_vs_iterations(save_path=plot_path)

        print("Hill Climber optimization completed.")
        mychip = optimized_chip

        print(f"The amount of netlines found is {len(mychip.networks)} of the total of {len(mychip.netlist)}")
        print(f"The cost after optimization is: {mychip.check_cost()}")

        hc_check50_name = f'output_hillclimber_netlist{netlist_number}.csv'
        hc_check50_path = os.path.join(run_path, hc_check50_name)
        output_check50(mychip, hc_check50_path, 'hillclimber', netlist_number)

        #CSVChipVisualizer.visualize_csv(hc_check50_path)

    return None



def get_input(netlist_number):
    ''' netlist_number is directly linked to a specific chip. 
    therefore entering the netlist number is sufficient to select chip and netlist.
    Function returns:
    gate_dict   : Dict[int, Coordinate]: A dictionary mapping gate IDs to (x, y, z) coordinates.
    netlist     : List[Tuple[int, int]]: A list of tuples, where each tuple represents a connection between two gate IDs.
    dimensions  : Tuple[int, int, int]: A tuple (width, height, layers) representing chip size. (starts at 0,0)
    chip        : string containing name of the chip: 'chip_0', 'chip_1', 'chip_2'
    '''
    
    chiplist = ['chip_0','chip_0','chip_0','chip_0','chip_1','chip_1','chip_1','chip_2','chip_2','chip_2']
    chip = chiplist[netlist_number]
    
    gatedict = ChipParser.read_gates('data/gates&netlists/'+chip+'/print_'+chip[5:]+'.csv')
    netlist = ChipParser.read_netlist('data/gates&netlists/'+chip+'/netlist_'+str(netlist_number)+'.csv')
    dimensions = ChipParser.read_chip_dimensions('data/gates&netlists/'+chip+'/'+chip+'_size.csv')

    return gatedict,netlist,dimensions,chip

if __name__ == "__main__":
    main()