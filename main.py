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
import itertools
import random
import math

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
        'Run Experiment': run_experiment,
        'Run Algorithm': lambda: select_algorithm(algorithms),
        'Visualize from outputfile': lambda: visualize_known_file(output_path),
        'Visualize from file dialog': lambda: CSVChipVisualizer.visualize_csv(),
        'Visualize Manhattan Boxes': CSVChipVisualizer.visualize_manhattan_boxes,
        'Analyze net complexity': refer_complexity_tochip,
        'AStarSet_Effect_crossing_penalty' : astarset_effect_crossing_penalty,
        'AStarSet_Ordering_small_netlists' : astarset_ordering_small_netlists,
        'AStarSet_Ordering_larger_netlists' : astarset_ordering_larger_netlists,
        'AStarSetOccupation_Finding_alpha' : astarsetoccupation_finding_alpha,
        'AStarSet_Compare_Variations' : astarset_compare_variations,
        'AStarSet_Random' : astarset_random_order_netlists,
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

def astarset_compare_variations():
    ''' produces a dataframe feeding into def run_evaluations(exp_name,results_dir).
    The dataframe contains funtions calls together forming an experiment.
    This describes an experiment to compare effect of combinations of directional penalties en gris occupancy on cost
    The netlist that resulted in the lowest cost in the sorted netlist approach of astarset_ordering_larger_netlists was used
    '''
    # Construct the list
    evaluations = pd.DataFrame(columns=[
        "exp_name",
        "netlist_number", 
        "netlist",
        "chip_call", 
        "algo_call", 
        "cost", 
        "crossings", 
        "trial_time", 
        "pct_connected", 
        "networks_found"
        ])
    exp_name = 'AStarSet_Compare_Variations'

    project_dir  = os.path.dirname(os.path.abspath(__file__)) 
    results_dir = os.path.join(project_dir, "results", "Experiments", exp_name)
    os.makedirs(results_dir, exist_ok=True)
    print(f"Created results directory: {results_dir}")

    netlist = []
    netlist.append([])
    netlist.append([(1, 2), (1, 3), (3, 5), (4, 5), (4, 2)])
    netlist.append([(1, 2), (2, 4), (1, 3), (3, 5), (3, 4), (1, 4), (5, 2)])
    netlist.append([(1, 2), (1, 3), (1, 5), (2, 3), (2, 4), (3, 4), (3, 5), (4, 5), (1, 4), (2, 5)])
    netlist.append([(6, 8), (2, 1), (16, 22), (8, 14), (14, 19), (11, 5), (4, 6), (7, 15), (16, 18), (12, 25), (23, 17), (23, 12), (10, 14), (4, 1), (17, 10),
                (11, 8), (16, 9), (21, 11), (23, 14), (20, 6), (8, 10), (4, 5), (21, 20), (24, 5), (24, 9), (20, 3), (16, 6), (3, 21), (4, 16), (4, 24)])
    netlist.append([(24, 21), (19, 14), (5, 1), (3, 6), (14, 20), (12, 8), (14, 12), (23, 19), (11, 5), (18, 12), (12, 13), (13, 14), (16, 11), (10, 24), (17, 22),
                (23, 9), (15, 7), (11, 21), (9, 19), (16, 5), (1, 16), (15, 8), (6, 18), (15, 6), (25, 13), (23, 11), (19, 22), (11, 6), (20, 9), (12, 16),
                (16, 14), (2, 23), (2, 22), (5, 4), (9, 24), (4, 1), (7, 10), (15, 2), (20, 10), (13, 21)])
    netlist.append([(8, 6), (16, 22), (13, 15), (3, 4), (14, 20), (5, 2), (18, 16), (4, 20), (23, 19), (9, 11), (9, 8), (3, 7), (5, 10), (25, 24), (7, 5), (9, 2),
                (21, 17), (12, 18), (11, 2), (19, 3), (13, 10), (9, 10), (5, 9), (23, 12), (11, 1), (6, 13), (19, 21), (18, 22), (12, 4), (14, 3), (25, 17),
                (6, 15), (19, 11), (13, 25), (18, 10), (2, 16), (3, 17), (20, 22), (17, 8), (25, 16), (12, 1), (2, 14), (11, 4), (14, 5), (4, 10), (1, 23),
                (1, 14), (8, 24), (21, 7), (1, 15)])
    netlist.append([(3, 4), (29, 28), (47, 13), (18, 26), (49, 25), (15, 5), (13, 15), (32, 12), (33, 30), (30, 10), (27, 25), (21, 41), (23, 50), (37, 5), (13, 2),
                (22, 7), (34, 31), (36, 15), (9, 43), (4, 49), (5, 24), (9, 29), (32, 26), (36, 27), (29, 44), (47, 36), (1, 13), (15, 7), (35, 46), (22, 8),
                (38, 17), (36, 20), (44, 16), (48, 23), (40, 16), (5, 30), (1, 22), (44, 31), (11, 33), (37, 3), (5, 31), (40, 19), (15, 40), (6, 32), (42, 2),
                (47, 1), (4, 32), (6, 45), (43, 4), (50, 14)])
    netlist.append([(40, 49), (49, 48), (26, 50), (18, 4), (45, 43), (44, 45), (23, 31), (10, 6), (2, 4), (19, 12), (37, 38), (26, 25), (17, 2), (21, 30), (33, 12),
                (35, 22), (3, 18), (32, 5), (1, 13), (31, 10), (5, 9), (46, 19), (1, 17), (19, 28), (1, 11), (5, 16), (29, 46), (27, 9), (29, 41), (8, 29), (9, 28),
                (21, 48), (13, 26), (20, 34), (34, 37), (27, 2), (20, 31), (11, 20), (37, 30), (13, 25), (45, 35), (35, 6), (32, 42), (24, 44), (1, 22), (39, 17),
                (13, 33), (34, 5), (41, 11), (28, 23), (45, 30), (48, 6), (42, 14), (5, 41), (25, 9), (25, 24), (14, 50), (16, 43), (4, 34), (36, 7)])
    netlist.append([(26, 18), (4, 11), (38, 41), (25, 30), (38, 44), (41, 48), (9, 5), (40, 39), (49, 35), (13, 10), (13, 6), (17, 11), (16, 23), (17, 9),
                (6, 18), (2, 12), (28, 37), (28, 39), (15, 17), (26, 7), (46, 39), (22, 34), (4, 22), (30, 38), (2, 14), (34, 32), (2, 21), (39, 50),
                (31, 33), (48, 45), (47, 30), (44, 32), (19, 43), (35, 20), (28, 48), (31, 41), (15, 44), (40, 4), (37, 21), (27, 42), (2, 38), (6, 42),
                (13, 37), (33, 3), (33, 26), (35, 3), (6, 40), (27, 40), (7, 34), (38, 3), (15, 35), (15, 47), (50, 29), (12, 11), (1, 4), (45, 29),
                (45, 35), (34, 8), (14, 46), (4, 15), (12, 46), (22, 43), (49, 3), (39, 8), (50, 13), (31, 8), (18, 36), (47, 1), (23, 45), (1, 40)])

    for netlist_number in range(1,10):
        print('netlist_number',netlist_number)

        for alpha in [0,0.1,0.25,0.5,0.75,1,2]:
            for directional_penalty in [0,0.1,0.25,0.5,0.75,1,2,4,8,16,32]:
                chip_call = f"ChipSet(dimensions, netlist, gatedict, netlist_number={netlist_number})"
                algo_call = f"AStarSetOccupation(mychip, directional_penalty={directional_penalty}, alpha={alpha})"

                evaluations.loc[len(evaluations)] = [exp_name, netlist_number, netlist[netlist_number], chip_call, algo_call,0,0,0.0,0.0,0]

        chip_call = f"ChipSet(dimensions, netlist, gatedict, netlist_number={netlist_number})"
        algo_call = f"AStarSet(mychip)"

        evaluations.loc[len(evaluations)] = [exp_name, netlist_number, netlist[netlist_number], chip_call, algo_call,0,0,0.0,0.0,0]

    evaluations.to_pickle(os.path.join(results_dir, exp_name+".pkl"))

    run_evaluations(exp_name,results_dir)

def astarsetoccupation_finding_alpha():
    # Construct the list
    evaluations = pd.DataFrame(columns=[
        "exp_name",
        "netlist_number", 
        "netlist",
        "chip_call", 
        "algo_call", 
        "cost", 
        "crossings", 
        "trial_time", 
        "pct_connected", 
        "networks_found"
        ])
    exp_name = 'AStarSetOccupation_Finding_alpha'

    project_dir  = os.path.dirname(os.path.abspath(__file__)) 
    results_dir = os.path.join(project_dir, "results", "Experiments", exp_name)
    os.makedirs(results_dir, exist_ok=True)
    print(f"Created results directory: {results_dir}")

    for netlist_number in range(1,10):
        print('netlist_number',netlist_number)
        gatedict,netlist,dimensions,chip = ChipParser.get_input(netlist_number)

        for alpha in [0.001,0.01,0.25,0.5,1,1.5,2,4,7,10]:
            chip_call = f"ChipSet(dimensions, netlist, gatedict, netlist_number={netlist_number})"
            algo_call = f"AStarSetOccupation(mychip, alpha={alpha})"

            evaluations.loc[len(evaluations)] = [exp_name, netlist_number, netlist, chip_call, algo_call,0,0,0.0,0.0,0]

    evaluations.to_pickle(os.path.join(results_dir, exp_name+".pkl"))

    run_evaluations(exp_name,results_dir)

def astarset_random_order_netlists():
    ''' Runs Start on netlists randomly generated from the orignal netlist.
    Applies optimal directional_penalty and alpha (From Compare_Variations).'''
    
    random.seed(42)

    # Construct the list
    evaluations = pd.DataFrame(columns=[
        "exp_name",
        "netlist_number", 
        "netlist",
        "chip_call", 
        "algo_call", 
        "cost", 
        "crossings", 
        "trial_time", 
        "pct_connected", 
        "networks_found"
        ])
    exp_name = 'AStarSet_Random'

    project_dir  = os.path.dirname(os.path.abspath(__file__)) 
    results_dir = os.path.join(project_dir, "results", "Experiments", exp_name)
    os.makedirs(results_dir, exist_ok=True)
    print(f"Created results directory: {results_dir}")

    for netlist_number in range(1,10):
        print('netlist_number',netlist_number)
        gatedict,netlist,dimensions,chip = ChipParser.get_input(netlist_number)
    
        for i in range(1000):
            if 1 % 50 == 0:
                print('netlist:',netlist_number,'   iteration: ',i)
            
            shuffled_netlist = netlist.copy()
            random.shuffle(shuffled_netlist)
            
            chip_call = f"ChipSet(dimensions, netlist, gatedict, netlist_number={netlist_number})"
            algo_call = f"AStarSetOccupation(mychip, directional_penalty=0.5, alpha=1)"

            evaluations.loc[len(evaluations)] = [exp_name, netlist_number, shuffled_netlist, chip_call, algo_call,0,0,0.0,0.0,0]

    evaluations.to_pickle(os.path.join(results_dir, exp_name+".pkl"))

    run_evaluations(exp_name,results_dir)

def astarset_ordering_larger_netlists():
    ''' produces a dataframe feeding into def run_evaluations(exp_name,results_dir).
    The dataframe contains funtions calls together forming an experiment.
    the function ChipSet.net_complexity(chip_name,netlist_number), called in the menu under 'Analyze net complexity' prduced 
    among others a dataframe that produces different parameters that describe net complexity.
    Here we use use these parameters to sort the netlists, and study whether which paramters influence final cost and how
    '''
    # Construct the list
    evaluations = pd.DataFrame(columns=[
        "exp_name",
        "netlist_number", 
        "netlist",
        "chip_call", 
        "algo_call", 
        "cost", 
        "crossings", 
        "trial_time", 
        "pct_connected", 
        "networks_found"
        ])
    exp_name = 'AStarSet_Ordering_larger_netlists'

    project_dir  = os.path.dirname(os.path.abspath(__file__)) 
    results_dir = os.path.join(project_dir, "results", "Experiments", exp_name)
    os.makedirs(results_dir, exist_ok=True)
    print(f"Created results directory: {results_dir}")

    for netlist_number in range(3,10):
        net_to_chip = [0,0,0,0,1,1,1,2,2,2]
        filename = f"chip_{net_to_chip[netlist_number]}_netlist_{netlist_number}_complexity.csv"
        print('netlist_number',netlist_number)
        gatedict,netlist,dimensions,chip = ChipParser.get_input(netlist_number)
  
        # Load the CSV file
        load_path = os.path.join(project_dir, "results", "grid_occupation", filename)
        df = pd.read_csv(load_path)
        print(netlist)
        df.info()
        print(df[:5])

        # Columns to sort by
        sort_columns = ["manhattan_length", "rect_width", "rectangle_size", "aspect_ratio",
            "gate_count_in_rect", "gate_density", "rect_net_occupancy", "number_crossing"]

        for col in sort_columns:
            print(f"\n=== Sorting by {col}  ===")

            # Sort the df, create a list of sorted net_ids, and use it to reorder the original netlist
            df_sorted_asc = df.sort_values(by=col, ascending=True)
            sorted_net_ids = df_sorted_asc["net_id"].tolist()
            asc_netlist = [netlist[i] for i in sorted_net_ids]

            chip_call = f"ChipSet(dimensions, netlist, gatedict, netlist_number={netlist_number})"
            algo_call = f"AStarSet(mychip)"

            exp_label = f"{exp_name}_sorted_asc_by_{col}"
            evaluations.loc[len(evaluations)] = [exp_label, netlist_number, asc_netlist, chip_call, algo_call,0,0,0.0,0.0,0]

            df_sorted_desc = df.sort_values(by=col, ascending=False)
            sorted_net_ids = df_sorted_desc["net_id"].tolist()
            desc_netlist = [netlist[i] for i in sorted_net_ids]

            chip_call = f"ChipSet(dimensions, netlist, gatedict, netlist_number={netlist_number})"
            algo_call = f"AStarSet(mychip)"

            exp_label = f"{exp_name}_sorted_desc_by_{col}"
            evaluations.loc[len(evaluations)] = [exp_label, netlist_number, desc_netlist, chip_call, algo_call,0,0,0.0,0.0,0]

    evaluations.to_pickle(os.path.join(results_dir, exp_name+".pkl"))

    run_evaluations(exp_name,results_dir)

def astarset_ordering_small_netlists():
    ''' produces a dataframe feeding into def run_evaluations(exp_name,results_dir).
    The dataframe contains funtions calls together forming an experiment.
    Here for small netlists, we analyse all permutations of the netlists to see which induce the lowest cost.
    '''
    # Construct the list
    evaluations = pd.DataFrame(columns=[
        "exp_name",
        "netlist_number", 
        "netlist",
        "chip_call", 
        "algo_call", 
        "cost", 
        "crossings", 
        "trial_time", 
        "pct_connected", 
        "networks_found"
        ])
    exp_name = 'AStarSet_Ordering_small_netlists'

    project_dir  = os.path.dirname(os.path.abspath(__file__)) 
    results_dir = os.path.join(project_dir, "results", "Experiments", exp_name)
    os.makedirs(results_dir, exist_ok=True)
    print(f"Created results directory: {results_dir}")

    for netlist_number in range(1,3):
        print('netlist_number',netlist_number)
        gatedict,netlist,dimensions,chip = ChipParser.get_input(netlist_number)
  
        all_permutations = list(itertools.permutations(netlist))
        print(f"Evaluating {len(all_permutations)} permutations...")

        for idx,perm in enumerate(all_permutations):
            
            # Run your algorithm on this permuted netlist (Convert tuple back to list)
            perm_netlist = list(perm)

            chip_call = f"ChipSet(dimensions, netlist, gatedict, netlist_number={netlist_number})"
            algo_call = f"AStarSet(mychip)"

            evaluations.loc[len(evaluations)] = [exp_name, netlist_number, perm_netlist, chip_call, algo_call,0,0,0.0,0.0,0]

    evaluations.to_pickle(os.path.join(results_dir, exp_name+".pkl"))

    run_evaluations(exp_name,results_dir)

def astarset_effect_crossing_penalty():
    ''' produces a dataframe feeding into def run_evaluations(exp_name,results_dir).
    The dataframe contains funtions calls together forming an experiment.
    Here set up an experiment to check what the effect of changes in crossing penalty is on final cost
    '''
    # Construct the list
    evaluations = pd.DataFrame(columns=[
        "exp_name",
        "netlist_number", 
        "netlist",
        "chip_call", 
        "algo_call", 
        "cost", 
        "crossings", 
        "trial_time", 
        "pct_connected", 
        "networks_found"
        ])
    exp_name = 'AStarSet_Effect_crossing_penalty'

    project_dir  = os.path.dirname(os.path.abspath(__file__)) 
    results_dir = os.path.join(project_dir, "results", "Experiments", exp_name)
    os.makedirs(results_dir, exist_ok=True)
    print(f"Created results directory: {results_dir}")

    for netlist_number in range(1,10):
        print('netlist_number',netlist_number)
        gatedict,netlist,dimensions,chip = ChipParser.get_input(netlist_number)

        for crossing_penalty in [0,5,10,25,50,100,300,500,1000]:
            chip_call = f"ChipSet(dimensions, netlist, gatedict, netlist_number={netlist_number})"
            algo_call = f"AStarSet(mychip, crossing_penalty={crossing_penalty})"

            evaluations.loc[len(evaluations)] = [exp_name, netlist_number, netlist, chip_call, algo_call,0,0,0.0,0.0,0]

    evaluations.to_pickle(os.path.join(results_dir, exp_name+".pkl"))

    run_evaluations(exp_name,results_dir)

def run_evaluations(exp_name,results_dir):
    '''This function takes a dataframe of calls, describing individual analyses in an experiment.
    The results are summarized in the dataframe .
    '''
    # Run the file with instructions
    best_cost = 1000000
    most_nets = -1
    evaluations = pd.read_pickle(os.path.join(results_dir, exp_name+".pkl"))

    for row_idx, row in evaluations.iterrows():

        netlist_number = row['netlist_number']
        gatedict,old_netlist,dimensions,chip = ChipParser.get_input(netlist_number)
        netlist = row['netlist']
        number_of_nets = len(netlist)

        # report progress, and time
        if row_idx % 50 == 0:
            print(f"--- Trial {row_idx}/{len(evaluations)} ---")
        start_onetrial = time.perf_counter()

        # Evaluate ChipSet construction
        mychip = eval(row['chip_call'])

        # Evaluate algorithm call
        exec(f"result = {row['algo_call']}.run()")

        # store output parameters
        crossings = 0
        gatedict_reversed = {v: k for k, v in gatedict.items()}
        occupancy = mychip.count_coordinate_occupancy()
        for key,count in occupancy.items():
            if count > 1 and key not in gatedict_reversed:
                crossings += 1   

        cost = mychip.check_cost()
        networks_found = len(mychip.networks)
        total_nets = len(netlist)
        pct_connected = (networks_found / (total_nets+0.000000001)) * 100

        algo_name = exp_name.partition('(')[0]

        stop_onetrial = time.perf_counter()
        trial_time = round(stop_onetrial - start_onetrial, 4)

        # create output_path
        ct = datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        filename = f"check50_cost_{cost}_{ct}_{exp_name}.txt"
        output_path = os.path.join(results_dir, filename)

        # keep best result
        if len(mychip.networks) > most_nets:
            output_check50(mychip, output_path, algo_name, netlist_number)           
            most_nets = len(mychip.networks)
        elif len(mychip.networks) == number_of_nets and cost < best_cost:
            best_cost = cost
            output_check50(mychip, output_path, algo_name, netlist_number)

        # Store results back in the DataFrame
        evaluations.loc[row_idx, "cost"] = cost
        evaluations.loc[row_idx, "crossings"] = crossings
        evaluations.loc[row_idx, "trial_time"] = trial_time
        evaluations.loc[row_idx, "pct_connected"] = pct_connected
        evaluations.loc[row_idx, "networks_found"] = networks_found

        del mychip

    # print best result
    print(f"chip: {row['chip_call']}, algorithm: {row['algo_call']} for netlist number {netlist_number}")
    if number_of_nets == most_nets:
        print(f"All networks implemented with optimal cost {best_cost}")
    else:
        print(f"Only {most_nets} / {number_of_nets} nets implemented ({100 * most_nets} / {number_of_nets}%)")          

    filename = f"{exp_name}_results__{ct}_{exp_name}"
    evaluations.to_pickle(os.path.join(results_dir, filename+".pkl"))
    evaluations.to_csv(os.path.join(results_dir, filename+".csv"), index=False)    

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
    print(working_algo)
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