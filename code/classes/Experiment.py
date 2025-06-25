"""Framework for running routing algorithms repeatedly and logging results.

Classes
-------
Experiment
    Running an entire experiment and saving the results properly. 
"""


import os, sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import datetime
import numpy as np
import copy 
import matplotlib.pyplot as plt
import pandas as pd
import time 
import random 

from visualization.visualization2 import ShowChip, CSVChipVisualizer
from code.classes.chip import Chip 
from code.classes.chipparser import ChipParser
from code.algorithms.random import Random
from code.algorithms.full_random_illegal import full_random_illegal
from code.algorithms.full_random_legal import full_random_legal
from code.algorithms.random_within_manhattan import random_within_manhattan
from code.algorithms.breadth_first_set_search import *
from code.algorithms.breadth_first_search import *
from code.algorithms.a_star import *
from code.algorithms.hill_climber import hill_climber
from code.classes.density import Density
from code.classes.chipset import ChipSet
from code.Export import output_check50

class Experiment():
    """Run routing experiments and optionally optimize results.

    Attributes
    ----------
    netlist_number : int
        Identifier for the chosen netlist.
    dimensions : tuple[int, int, int]
        Size of the chip grid.
    netlist : list[tuple[int, int]]
        Connections that must be routed.
    gatedict : dict[int, tuple[int, int, int]]
        Mapping of gate IDs to their coordinates.
    algorithm_class : type
        Routing algorithm class to instantiate.
    shuffle_netlist : str
        ``"y"`` if the netlist order should be randomized per trial.
    algo_name : str
        Human readable name of the routing algorithm.
    hillclimb : str
        ``"y"`` if hill climbing optimization should be executed.
    trials : int
        Number of trials to run.
    hillclimb_info : dict
        Extra information gathered from hill climber optimization.
    experiment_folder_name : str
        Name of the results directory for this experiment.
    results_path : str
        Absolute path to ``experiment_folder_name`` on disk.
    df : pandas.DataFrame
        DataFrame containing metrics for every trial.
    """
    def __init__(self,
                 netlist_number,
                 dimensions,
                 netlist,
                 gatedict,
                 algorithm_class,
                 trials=100,
                 hillclimb='y',
                 shuffle_netlist='n'):
        """
        Initializes the Experiment object.
        """
        # Store experiment details from the init
        self.netlist_number = netlist_number
        self.dimensions = dimensions
        self.netlist = netlist
        self.gatedict = gatedict
        self.algorithm_class = algorithm_class
        self.shuffle_netlist = shuffle_netlist # y or n 

        # Sidenote: guard the fact that not all algorithms might have a name attribute 
        self.algo_name = self.algorithm_class.name if hasattr(self.algorithm_class, 'name') else self.algorithm_class.__name__
        self.hillclimb = hillclimb
        self.trials = trials

        # Getting ready to store some information about the hillclimber-optimization 
        self.hillclimb_info = {}

        # --- Folder Setup for Results ---
        # Get current timestamp for naming our folder 
        ct = datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')

        # Define the folder name
        self.experiment_folder_name = f'Exp_Netlist{self.netlist_number}_{self.algo_name}_HC({self.hillclimb})_{ct}'

        # Construct the path to the 'code/results' directory relative to this file.
        # __file__ is the path to this script (Experiment.py)
        code_dir    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  
        project_dir = os.path.dirname(code_dir)  # -> project root
        results_dir = os.path.join(project_dir, "results", "Experiments")

        # This is the full path for this specific experiment's results folder
        self.results_path = os.path.join(results_dir, self.experiment_folder_name)

        # Create the directory if it doesn't exist
        os.makedirs(self.results_path, exist_ok=True)
        print(f"Created results directory: {self.results_path}")

        # --- DataFrame for Storing Results ---
        # Initialize an empty DataFrame to store the data per trial 
        self.df = pd.DataFrame(columns=['cost', 'crossings', 'time', 'connected_nets', 'pct_connected', 'algorithm'])


    def run(self):
        """
        Execute the full set of routing trials and collect results.

        This method runs the chosen routing algorithm on copies of the chip
        for the configured number of trials, optionally shuffling the netlist
        each time. It records cost, crossings, runtime, and connectivity for
        each trial, identifies the best result, and—if enabled—runs a
        hill-climber optimization on that best chip. Finally it writes out
        all metrics and returns them.

        Returns
        -------
        self.df : pandas.DataFrame
            A DataFrame with one row per trial (plus an optional hill-climber
            summary), containing columns:
            
            - cost: total routing cost  
            - crossings: number of edge crossings  
            - time: trial runtime in seconds  
            - connected_nets: count of successfully routed nets  
            - pct_connected: percentage of nets routed  
            - algorithm: name of the algorithm used  
        """
        best_chip = None
        # Initialize with worst-case scenario: 0 nets connected, infinite cost
        best_result = (0, float('inf'))

        print(f"\n--- Starting Experiment: {self.algo_name} on Netlist {self.netlist_number} for {self.trials} trials ---")
        start_fullexp = time.perf_counter()

        for i in range(self.trials):

            if self.shuffle_netlist == 'y':
                random.shuffle(self.netlist)

            print(f"\nTrial {i + 1}/{self.trials}")

            start_onetrial = time.perf_counter()

            # Choose a different chip if the algorithm requires this 
            on_chipset = ['AStarSet','AStarSetDirectional','AStarSetOccupation',
                'BFSSet', 'BFSSetLz', 'BFSSetLzDensity', 'BFSSetLzPlus']
            if self.algo_name in on_chipset:
                print('Instance of ChipSet created')
                mychip = ChipSet(self.dimensions, copy.deepcopy(self.netlist), copy.deepcopy(self.gatedict), netlist_number=self.netlist_number)
            else:
                print('Instance of Chip created')
                mychip = Chip(self.dimensions, copy.deepcopy(self.netlist), copy.deepcopy(self.gatedict))


            algo = self.algorithm_class(mychip)

            try:
                algo.run()
            except Exception as e:
                print(f"Error during trial {i + 1}: {e}")
                continue # Skip to the next trial if there was an error 

            stop_onetrial = time.perf_counter()

            # --- Logging the data for the Trial ---
            networks_found = len(mychip.networks)
            total_nets = len(mychip.netlist)
            cost = mychip.check_cost()

            # Calculate crossings from occupancy
            occupancy_counts = mychip.count_coordinate_occupancy().values()

            # If correct, our networks list should store only counts above 1 
            crossings = sum(count - 1 for count in occupancy_counts if count > 1)

            trial_time = round(stop_onetrial - start_onetrial, 4)
            pct_connected = (networks_found / total_nets) * 100 if total_nets > 0 else 0

            # Add a new row to the DataFrame
            # Add all the data to the new columns
            trial_data = {
                'cost': cost,
                'crossings': crossings,
                'time': trial_time,
                'pct_connected': pct_connected,
                'connected_nets': networks_found,
                'algorithm': self.algo_name
            }
            self.df.loc[i] = trial_data

            print(f"Result: {networks_found}/{total_nets} nets connected | Cost: {cost} | Time: {trial_time:.4f}s")

            # Update the best result found so far
            # Prioritize more connected nets, then lower cost
            if networks_found > best_result[0] or (networks_found == best_result[0] and cost < best_result[1]):
                best_chip = copy.deepcopy(mychip)
                best_result = (networks_found, cost)
                print(f"New best result found!")

        # --- Summary of the Entire Experiment ---
        print("\n--- Experiment Trials Completed ---")
        if best_chip:
            print("Best result from trials:")
            print(f"Connected Nets: {best_result[0]}/{len(best_chip.netlist)} | Cost: {best_result[1]}")

            # Save the Check50 output for the best trial result
            check50_filename = f'output_{self.algo_name}_netlist{self.netlist_number}.csv'
            check50_path = os.path.join(self.results_path, check50_filename)
            output_check50(best_chip, check50_path, self.algo_name, self.netlist_number)
            print(f"Saved Check50 file to: {check50_path}")

        # --- Optional Hill Climber Optimization ---
        if self.hillclimb == 'y':
            print("\n--- Starting Hill Climber Optimization ---")

            start_hc = time.perf_counter()
            # We need a routing algorithm for the hill climber to use for rerouting
            # We choose A* for this 
            reroute_algorithm = AStar

            # Initialize the optimizer with the best chip from the trials
            optimizer = hill_climber(best_chip, best_chip.netlist, algorithm=reroute_algorithm)
            optimized_chip, netlist_order_end, cost_iterations = optimizer.run()

            # Stopping stopwatch and compute the time 
            stop_hc = time.perf_counter()
            hc_time = round(stop_hc - start_hc, 4)

            print("--- Hill Climber Optimization Completed ---")
            final_cost = optimized_chip.check_cost()
            print(f"Final Optimized Cost: {final_cost}")

            # ---- 
            # Save all the info 
            # ---- 

            # 1. Save the Check50 output for the optimized result
            hc_check50_filename = f'output_hillclimber_netlist{self.netlist_number}.csv'
            hc_check50_path = os.path.join(self.results_path, hc_check50_filename)
            output_check50(optimized_chip, hc_check50_path, 'hillclimber', self.netlist_number)
            print(f"Saved Check50 file after the hillclimber to: {hc_check50_path}")

            # 2. Upload the hillclimber info as a last row to the dataframe 
            final_cost = optimized_chip.check_cost()
            final_networks = len(optimized_chip.networks)
            final_total_nets = len(optimized_chip.netlist)
            final_occupancy = optimized_chip.count_coordinate_occupancy().values()
            final_crossings = sum(count - 1 for count in final_occupancy if count > 1)
            final_pct_connected = (final_networks / final_total_nets) * 100 if final_total_nets > 0 else 0 # preventing dividing by 0

            hc_data = {
                'cost': final_cost,
                'crossings': final_crossings,
                'time': hc_time,
                'pct_connected': final_pct_connected,
                'connected_nets': final_networks,
                'algorithm': 'Hill Climber' 
            }
            
            self.df.loc[len(self.df)] = hc_data
            print(f"Hill Climber results added to DataFrame.")

            # 3. Upload plot
            plot_path = os.path.join(self.results_path, 'hc_plot')
            optimizer.plot_cost_vs_iterations(save_path=plot_path)
            print('Uploaded the HC plot')

            # 4. Save extra HC info (for optional later use)
            optional_info_path = os.path.join(self.results_path, 'hc_extra_info') 
            with open(optional_info_path, 'w') as f: 
                f.write(f"cost_iterations:' {cost_iterations}\n")
                f.write(f"netlist_order:' {netlist_order_end}\n")
                # could elaborate this with more if need be 
            print('Saved the cost history and netlist order')
            
        # --- Final Data Export ---
        df_filename = f'experiment_data_{self.algo_name}_netlist{self.netlist_number}.csv'
        df_path = os.path.join(self.results_path, df_filename)
        self.df.to_csv(df_path)
        print(f"\nFull experiment data saved to: {df_path}")

        return self.df

