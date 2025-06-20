''' voeg de huidige structuur toe aan path'''
import os, sys
import datetime

from visualization.visualization2 import ShowChip, CSVChipVisualizer
from code.classes.chip_class import Chip 
from code.classes.ChipParser import ChipParser
from code.algorithms.random import Random
from code.algorithms.full_random_illegal import full_random_illegal
from code.algorithms.full_random_legal import full_random_legal
from code.algorithms.random_within_manhattan import random_within_manhattan
from code.algorithms.breadth_first_search import *
from code.algorithms.a_star import AStar, AStarDirectional
from code.algorithms.hill_climber import hill_climber
from code.classes.density import density

def main():
    '''
    Interface to run algorithms, experiments and visualizations
    '''
    # Dictionary containing algorithm names as keys, and default calls as values.
    algorithms = {
        'AStar': 'AStar(mychip, crossing_penalty=300)',
        'AStarDirectional': 'AStarDirectional(mychip, crossing_penalty=300, directional_penalty=5)',
        'Back to main menu': 'return'
    }
    output_path = os.path.join("results", 'results_AStar_on_netlist_number_3_2025-06-18_17-53-24.csv')

    # dictionary containing menu options
    options ={
        'Run Algorithm': lambda: select_algorithm(algorithms),
        'Visualize from outputfile': lambda: visualize_known_file(output_path),
        'Visualize from file dialog': visualize_from_file_dialog,
        'Run Experiment (not implemented)': run_experiment,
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
    pass
    return

def visualize_manhattan_boxes():
    for netlist_number in range(1, 10):  # 1 to 9 inclusive
        print(f"Processing netlist {netlist_number}")
        
        # Load chip data
        gatedict, netlist, dimensions, chip_name = get_input(netlist_number)
        
        # Create chip instance
        mychip = Chip(dimensions, netlist, gatedict)
        
        # Create density analyzer
        mydensity = density(mychip)
        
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
    Given gate positions (x1,y1,0) and (x2,y2,0) this function calculates:
    - manhattan distance md
    - surface sr of rectangle describing the shortest ditance (including both edges)
    - number of gates in the rectangle gr
    - gate density gd = md * gr / sr
    - fraction of gridpoints occupied in rectangle of this net (including gates)
    - average point density in the rectangle summed for all nets.
    
    
    net_characteristics = []

    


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

'''
    # this call generates gatedict,netlist,dimensions based on number of the netlist
    # possible chip/netlist configurations are chip_0 with netlist_0, _1, _2 or _3, chip_1 with netlist_4, _5 or _6 and chip_2 with netlist_7, _8 or _9]
    netlist_number = 9
    gatedict,netlist,dimensions,chip = get_input(netlist_number)
    
    # allowing calling multiple algorithms
    algorithms = [AStar]
    for algo in algorithms: 
        mychip = Chip(dimensions, netlist, gatedict) 
        working_algo = algo(mychip)
        algo_name = working_algo.name

        # run the algorithm, and catch any errors if the algorithm is not implemented correctly
        print(f"Running the algorithm {algo_name} now...")
        working_algo.run()
        print(mychip.lz_info)

        print(f"The amount of netlines found is {len(mychip.networks)} of the total of {len(mychip.netlist)}")
        print(f"The cost before optimization is: {mychip.check_cost()}")

        optimizer_on = True
        if optimizer_on: 
            # vizualize before optimization
            name = "before optimalization"
            myPlot = ShowChip(name, dimensions, gatedict, list(mychip.networks.values()))
            myPlot.display()

            algorithm = AStar
            optimizer = hill_climber(mychip, netlist, algorithm)


            optimized_chip, netlist_order_end = optimizer.run()
            optimizer.plot_cost_vs_iterations()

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
            f.write(f"After optimalization the order of the netlist is: {netlist_order_end}\n")
            # if len(mychip.networks) != len(mychip.netlist): 
            #     f.write(f"Could not find a line for gates: {mychip.netlist[len(mychip.networks)]}")

        # Visualize the results per algorithm
        if optimizer_on: 
            name = "After optimization"
        else: 
            name = "No optimization used"
        
        # call visualization from file
        CSVChipVisualizer.visualize_csv(output_path)

    else:   
        # Visualize heuristic congestion heatmap
        print(f"Computing heuristic heatmap for {algo_name}...")
        h = heuristics(mychip)
        h.define_boxes()
        h.compute_overlaps()
        h.plot_heatmap()

'''

if __name__ == "__main__":
    main()
