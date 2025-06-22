''' voeg de huidige structuur toe aan path'''
import os, sys
import datetime
import numpy as np
import copy 
import matplotlib.pyplot as plt
import pandas as pd
import time 

from visualization.visualization2 import ShowChip, CSVChipVisualizer
from code.classes.chip_class import Chip 
from code.classes.ChipParser import ChipParser
from code.algorithms.random import Random
from code.algorithms.full_random_illegal import full_random_illegal
from code.algorithms.full_random_legal import full_random_legal
from code.algorithms.random_within_manhattan import random_within_manhattan
from code.algorithms.breadth_first_search import *
from code.algorithms.a_star import *
from code.algorithms.hill_climber import hill_climber
from code.classes.Density import Density

def main():
    '''
    Interface to run algorithms, experiments and visualizations
    '''
    # Dictionary containing algorithm names as keys, and default calls as values.
    algorithms = {
        'AStar': 'AStar(mychip, crossing_penalty=300)',
        'AStarDirectional': 'AStarDirectional(mychip, crossing_penalty=300, directional_penalty=5)',
        'Random': 'Random(mychip)',
        'Breadth first search': 'BreadthFirstSearch(mychip)',
        'AStar with Landing Zones': 'AStar_lz(mychip)',
        'AStar with Antennas': 'AStar_lz_plus(mychip)', 
        'Back to main menu': 'return'
    }
    output_path = os.path.join("results", 'results_AStar_on_netlist_number_3_2025-06-18_17-53-24.csv')

    # dictionary containing m4enu options
    options ={
        'Run Algorithm': lambda: select_algorithm(algorithms),
        'Visualize from outputfile': lambda: visualize_known_file(output_path),
        'Visualize from file dialog': visualize_from_file_dialog,
        'Run Experiment': run_experiment,
        'Visualize Manhattan Boxes': visualize_manhattan_boxes,
        'Visualize Birdnets': visualize_birdnets,
        'Analyze net complexity': analyze_nets,
        'Quit': quit_interface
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

def quit_interface():
    pass
    return

def visualize_from_file_dialog():
    # call visualization from file_dialog
    CSVChipVisualizer.visualize_csv()

def visualize_known_file(output_path):
    # call visualization from file
    CSVChipVisualizer.visualize_csv(output_path)

def run_experiment():
    print("\n--- RUNNING EXPERIMENT ---")

    # Select netlist
    netlist_number = int(input("Enter netlist_number (1-9): "))
    gatedict, netlist, dimensions, chip = get_input(netlist_number)

    # Select trials
    trials = int(input("How many trials do you want to run? "))

    # Select algorithm
    algorithms = {
        'AStar': AStar,
        'AStarDirectional': AStarDirectional,
        'Random': Random,
        'BreadthFirstSearch': BreadthFirstSearch,
        'BFS with Landing Zones': BFS_lz,
        'BFS with Antennas': BFS_lz_plus,
        'BFS with Density shuffling': BFS_lz_density,
        'BFS with neighbourhood heuristic': BFS_lz_neighbourhood,
        'AStar with Landing Zones': AStar_lz,
        'AStar with Antennas': AStar_lz_plus
    }

    print("\nChoose algorithm:")
    for i, name in enumerate(algorithms, 1):
        print(f"{i}. {name}")
    choice = int(input("> "))
    algorithm_name = list(algorithms.keys())[choice - 1]
    AlgorithmClass = algorithms[algorithm_name]

    optimize = input(f'Do you want to optimize the result using hill climber? (y/n, default=n)').strip()

    best_chip = None
    best_result = (-1, float('inf'))

    start_fullexp = time.perf_counter()
    for i in range(trials):
        print(f"\nTrial {i + 1}/{trials}")

        # Start timing every trial 
        start_onetrial = time.perf_counter()

        mychip = Chip(dimensions, copy.deepcopy(netlist), copy.deepcopy(gatedict))
        algo = AlgorithmClass(mychip)

        try:
            algo.run()
        except Exception as e:
            print(f"Error during trial {i + 1}: {e}")
            continue

        networks_found = len(mychip.networks)
        cost = mychip.check_cost()

        # Stop timing the trial 
        stop_onetrial = time.perf_counter()

        print(f"Netlines: {networks_found}/{len(mychip.netlist)} | Cost: {cost} | Time: {stop_onetrial - start_onetrial:0.4f} seconds")

        if networks_found > best_result[0]:
            best_chip = mychip
            best_result = (networks_found, cost) 

        elif networks_found == best_result[0] and cost < best_result[1]:
            best_chip = mychip
            best_result = (networks_found, cost)
    
    # Timing after one full experiment
    stop_withouthillclimber = time.perf_counter()
    time_exp_withouthillclimber = stop_withouthillclimber - start_fullexp

    print("Best result:")
    print(f"Netlines: {best_result[0]}/{len(best_chip.netlist)} | Cost: {best_result[1]}")
    output_results(best_chip, algorithm_name, netlist_number, chip, optimize='n', time_exp_withouthillclimber=time_exp_withouthillclimber)

    if optimize == 'y':
        print("Starting the optimizer using hill climber now...")

        # Time before hillclimber optimization  
        start_hillclimber = time.perf_counter()
        algorithm = AStar
        optimizer = hill_climber(best_chip, netlist, algorithm, max_iterations=10000, max_no_improvement=300)
        netlist_order_start = copy.deepcopy(netlist)

        optimized_chip, netlist_order_end = optimizer.run()
        optimizer.plot_cost_vs_iterations()
        cost_list = optimizer.cost_iterations

        print("Hill Climber optimization completed.")
        best_chip = optimized_chip

        # Timing after hillclimber optimization
        stop_hillclimber = time.perf_counter()
        totaltime_hillclimber = stop_hillclimber - start_hillclimber
        totaltime_experiment = stop_hillclimber - start_fullexp

        print("Best result after optimization:")
        print(f"Netlines: {len(best_chip.networks)}/{len(best_chip.netlist)} | Cost: {best_chip.check_cost()}")
        output_path = output_results(best_chip,algorithm_name+'_optimized',netlist_number, chip, optimize, netlist_order_end, netlist_order_start, cost_list, totaltime_hillclimber=totaltime_hillclimber, totaltime_experiment=totaltime_experiment)


    return 

def visualize_manhattan_boxes():
    for netlist_number in range(1, 10):  # 1 to 9 inclusive
        print(f"Processing netlist {netlist_number}")
        
        # Load chip data
        gatedict, netlist, dimensions, chip_name = get_input(netlist_number)
        
        # Create chip instance
        mychip = Chip(dimensions, netlist, gatedict)
        
        # Create density analyzer
        mydensity = Density(mychip)
        
        mydensity.define_boxes()
        mydensity.compute_overlaps()

        # Plot heatmap
        mydensity.plot_heatmap()
    return

def visualize_birdnets():
    pass
    return

def analyze_nets():
    ''' 
    In a rectangle defined by the shortest routes, the occupancy of the grid points is not uniform.

    Given gate positions (x1,y1,0) and (x2,y2,0) of the nets this function calculates:
    - the expected probability of gridpoint occupancy by the net within the net's rectangle using random shortest routes.
    - this can be summed for all nets for each grid point: 'global_gridpoint_occupancy'.
    - for each net we calculate the 'average point occupancy' by the net in its own rectangle, 
            which depends on the shape of the rectangle.
    - the manhattan length MD
    - the rectangle_surface RS (including the edges)
    - gate_count_lin_rect GC: the number of gates in te rectangle
    - the gate density MD * GC / RS
    - average global density in the rectangle.

   These variables will be used to:
    -   to rank nets for complexity, more comlex go first
    -   but will also be used for steering the A-star algorithm away from busy areas.
   '''
    netlist_number = 9
    gatedict,netlist,dimensions,chip = get_input(netlist_number)
    # print('netlist',netlist)
    # print('dimensions',dimensions)
    # print('chip',chip)
    # print('gatedict',gatedict)
    gate_positions = {(x, y) for x, y, _ in gatedict.values()}

    # define numpy array that holds grid chip densities.
    chip_density = np.zeros((dimensions[0], dimensions[1]))

    # define net_data = [], a list of dictionaries with relevant data for each net.
    net_data = []
    '''
    'net_id'                    : i
    'start'                     : number of first gate
    'end'                       : number of second gate
    'gate_coords'               : ((x1, y1), (x2, y2))
    'manhattan_length'          : manhattan_distance
    'rectangle_surface'         : number of gridpoints in rectangle containing the shortest manhattan length between gates
    'gate_count_in_rect'        : number of gates in rectangle
    'gate_density'              : manharttan_length * gate_count_in_rect / recatangle_surface
    'avg_rectangle_occupancy'   : net_path_len / SR,
    'avg_global_density'        : sum_of_density_in_rectangle / reactangle surface
    '''
    for i, (start, end) in enumerate(netlist):
        x1,y1,_ = gatedict[start]
        x2,y2,_ = gatedict[end]

        rect_x = range(min(x1,x2), max(x1,x2) +1)
        rect_y = range(min(y1,y2), max(y1,y2) +1)

        manhattan_length = abs(x2-x1)+abs(y2-y1)
        rectangle_size = ((abs(x2-x1)+1) * ((abs(y2-y1)+1)))
        gate_count_in_rect = sum((x,y) in gate_positions for x in rect_x  for y in rect_y)      
        gate_density = (manhattan_length * gate_count_in_rect)/rectangle_size

        avg_rectangle_occupancy = manhattan_length / rectangle_size
        avg_global_density = '999'
        
        # place_holder for point_density
        point_density = '999'

        count_crossing_netlines()

        net_data.append({
            'net_id' : i,
            'start': start,
            'end': end,
            'manhattan_length': manhattan_length,
            'rectangle_size': rectangle_size,
            'gate_count_in_rect': gate_count_in_rect,
            'gate_density': gate_density,
            'point_density': point_density,
            'avg_rectangle_occupancy'   : avg_rectangle_occupancy,
            'avg_global_density'        : avg_global_density,
            'number_crossing'           : number_crossing
        })
        df = pd.DataFrame(net_data)

        print(df.info())
        print(df[:5])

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
    gatedict,netlist,dimensions,chip = get_input(netlist_number)
    mychip = Chip(dimensions, netlist, gatedict)

    print(f'The algorithm will work on {chip} with netlist {netlist_number}')
    print('Edit the algorithm call (e.g., change penalties):')
    user_input = input(f'{algorithms[algorithm_name]}\n> ').strip()
    optimize = input(f'Do you want to optimize the result using hill climber? (y/n, default=n)').strip()
    eval_string = user_input or algorithms[algorithm_name]
    print(f'Launching algorithm with {eval_string}')

    working_algo = eval(eval_string, globals(), locals())
    try:
        working_algo.run()
    except AttributeError: 
        print(f"Error for algorithm {algo_name}: please make sure the algorithm {algo} has a method called 'run'.")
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


    output_path = output_results(mychip,algorithm_name,netlist_number, chip, optimize)
    #CSVChipVisualizer.visualize_csv(output_path)

    if optimize == 'y':
        algorithm = AStar
        optimizer = hill_climber(mychip, netlist, algorithm, max_iterations=10000, max_no_improvement=500)
        netlist_order_start = copy.deepcopy(netlist)

        optimized_chip, netlist_order_end = optimizer.run()
        optimizer.plot_cost_vs_iterations()
        cost_list = optimizer.cost_iterations

        print("Hill Climber optimization completed.")
        mychip = optimized_chip

        print(f"The amount of netlines found is {len(mychip.networks)} of the total of {len(mychip.netlist)}")
        print(f"The cost after optimization is: {mychip.check_cost()}")

        output_path = output_results(mychip,algorithm_name+'_optimized',netlist_number, chip, optimize, netlist_order_end, netlist_order_start, cost_list)
        
        CSVChipVisualizer.visualize_csv(output_path)

    return None

def output_results(
        mychip,algo_name,
        netlist_number, 
        chip, 
        optimize, 
        netlist_order_end=None, 
        netlist_order_start=None, 
        cost_list=None, 
        time_onetrial=None, # We don't write the duration of single trials, though this kwarg leaves this as a possibility 
        totaltime_experiment=None,
        time_exp_withouthillclimber=None,
        totaltime_hillclimber=None):
         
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
        f.write(f"The amount of netlines found is {len(mychip.networks)} of the total of {len(mychip.netlist)}\n")
        f.write(f"The cost is {mychip.check_cost()}\n")

        # Outputing timing results
        if time_onetrial is not None: 
            f.write(f"The time of the trial was {time_onetrial}")
        if totaltime_experiment is not None: 
            f.write(f"The time of the full experiment was {totaltime_experiment}")
        if time_exp_withouthillclimber is not None: 
            f.write(f"The time of the experiment without hillclimber optimization was {time_exp_withouthillclimber}")
        if totaltime_hillclimber is not None: 
            f.write(f"The time of the hillclimber optimization was {totaltime_hillclimber}")

        if optimize == 'y':
            f.write(f"The cost at each iteration is: {cost_list}\n")
            
            if netlist_order_end is not None:
                f.write(f"Before optimalization the order of the netlist is: {netlist_order_start}\n")
                f.write(f"After optimalization the order of the netlist is: {netlist_order_end}\n")

            f.write(f"The time it took to run the full experiment was: {totaltime_experiment:0.4f} seconds")

    return output_path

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
