import os, sys
import datetime
import numpy as np
import copy 
import matplotlib.pyplot as plt
import pandas as pd
import time 

from visualization.visualization2 import ShowChip, CSVChipVisualizer
from code.classes.Chip_class import Chip 
from code.classes.ChipParser import ChipParser
from code.algorithms.random import Random
from code.algorithms.full_random_illegal import full_random_illegal
from code.algorithms.full_random_legal import full_random_legal
from code.algorithms.random_within_manhattan import random_within_manhattan
from code.algorithms.breadth_first_search import *
from code.algorithms.a_star import *
from code.algorithms.hill_climber import hill_climber
from code.classes.Density import Density
from code.Export import output_check50, output_hillclimber

class Experiment(): 
    def __init__(self,
                 chip,  
                 dimensions,
                 netlist_number
                 netlist, 
                 gatelist, 
                 algoritm_class, 
                 trials=100, 
                 hillclimb=False): 
        
        # Store information
        self.chip = chip
        self.netlist_number = netlist_number
        self.dimensions = dimensions
        self.netlist = netlist
        self.gatelist = gatelist 
        self.algoritm_class = algoritm_class
        self.algo_name = self.algoritm_class.name 
        self.hillclimb = hillclimb # y or n 
        self.trials = trials
        self.hillclimb_info = {}

        # Get date and time of experiment for storing the information into the 
        # appropriate folder 
        ct = datetime.datetime.now()
        ct = ct.strftime('%Y-%m-%d_%H-%M-%S')

        # Set folder name 
        self.experiment_folder_name = f'Exp_algo_{self.algorithm_class}_hillclimber({self.hillclimb})_{ct}' 

        # Create the folder 
        project_root = os.path.dirname(os.path.dirname(__file__))  
        output_dir = os.path.join(project_root, "results")
        new_path = os.path.join("results", self.experiment_folder_name)
        if not os.path.exists(new_path):
            os.makedirs(new_path)

        # Make dataframe to store the results
        self.df = pd.DataFrame(columns=['cost', 'crossings', 'time', 'connected_gates', 'pct_connected', 'algorithm'], index=range(1,trials+1))






    def run(self): 

        best_chip = None
        best_result = (-1, float('inf'))

        start_fullexp = time.perf_counter()

        for i in range(self.trials):
            print(f"\nTrial {i + 1}/{self.trials}")

            # Start timing every trial 
            start_onetrial = time.perf_counter()

            mychip = Chip(self.dimensions, copy.deepcopy(self.netlist), copy.deepcopy(self.gatedict))
            algo = self.algoritm_class(mychip)

            try:
                algo.run()
            except Exception as e:
                print(f"Error during trial {i + 1}: {e}")
                continue

            # Stop timing the trial (excluding the time it takes to log the trials)
            stop_onetrial = time.perf_counter()

            # Getting all the info required for logging to the dataframe 
            networks_found = len(mychip.networks)
            cost = mychip.check_cost()
            occupancy_rates = mychip.count_coordinate_occupancy().values() # for getting the crossings 
            crossings_list = [x - 1 for x in occupancy_rates]
            crossings = sum(crossings_list) 
            time = round(stop_onetrial - start_onetrial, 4) 
            connected_gates = networks_found/len(mychip.netlist)

            # Storing the trial in the dataframe
            self.df.loc[len(self.df)] = {
            'cost': cost,
            'crossings': crossings,
            'time': time,
            'pct_connected': connected_gates,
            'connected_gates': networks_found,
            'algorithm': self.algo_name
            }

            # Printing to terminal for sanity check
            print(f"Netlines: {networks_found}/{len(mychip.netlist)} | Cost: {cost} | Time: {stop_onetrial - start_onetrial:0.4f} seconds")

            # Optional storing of best score, to print to terminal for overview 
            if networks_found > best_result[0]:
                best_chip = mychip
                best_result = (networks_found, cost) 

            elif networks_found == best_result[0] and cost < best_result[1]:
                best_chip = mychip
                best_result = (networks_found, cost)
        
        # Timing after one full experiment
        stop_withouthillclimber = time.perf_counter()
        time_exp_withouthillclimber = stop_withouthillclimber - start_fullexp

        # Printing the results in the terminal, for extra overview
        print("Best result:")
        print(f"Netlines: {best_result[0]}/{len(best_chip.netlist)} | Cost: {best_result[1]}")

        # ----------------------------------------------------------------------
        # Storing the experiment before hillclimber in three files: 
        # - Dataframe .csv to be used for analysis 
        # - Summary file, that can later be used to add the analysis results 
        # - Check50 .csv file 
        # ----------------------------------------------------------------------

        # Storing check50 file of best trial  
        output_check50(best_chip, self.algo_name, self.netlist_number)


        # Start the hillclimber if that was chosen 
        if self.hillclimb == 'y':
            print("Starting the optimizer using hill climber now...")

            # Time before hillclimber optimization  
            start_hillclimber = time.perf_counter()
            algorithm = AStar
            optimizer = hill_climber(best_chip, self.netlist, algorithm, max_iterations=10000, max_no_improvement=300)
            netlist_order_start = copy.deepcopy(self.netlist)

            optimized_chip, netlist_order_end = optimizer.run()
            optimizer.plot_cost_vs_iterations()

            print("Hill Climber optimization completed.")
            best_chip = optimized_chip
            cost_list = optimizer.cost_iterations

            # Timing after hillclimber optimization
            stop_hillclimber = time.perf_counter()
            totaltime_hillclimber = stop_hillclimber - start_hillclimber
            totaltime_experiment = stop_hillclimber - start_fullexp

            print("Best result after optimization:")
            print(f"Netlines: {len(best_chip.networks)}/{len(best_chip.netlist)} | Cost: {best_chip.check_cost()}")

            # Get all the results for saving 
            networks_found = len(best_chip.networks)
            cost = best_chip.check_cost()
            occupancy_rates = best_chip.count_coordinate_occupancy().values() # for getting the crossings 
            crossings_list = [x - 1 for x in occupancy_rates]
            crossings = sum(crossings_list) 
            time = round(stop_onetrial - start_onetrial, 4) 
            connected_gates = networks_found/len(best_chip.netlist)

            # Storing the results of the hillclimber optimization 
            # 1. Store in our original dataframe 
            self.df.loc[len(self.df)] = {
                'cost': best_chip.check_cost(),
                'crossings': crossings,
                'time': time,
                'pct_connected': connected_gates,
                'connected_gates': networks_found,
                'algorithm': 'hillclimber'
            }

            # 2. Store the check50 file 
            output_check50('hillclimber, initialized with'+best_chip, self.netlist_number)

            # 3. Store optional extra information 
            # For later, store costlist? 


        # Write final internal file: the dataframe to new .csv file in the experiments class 
        df_filename = f'Algo_{self.algoritm_classalgorithm_name}_without_optimization_trials_{trials}'
        path = os.path.join(self.experiment_folder_name, df_filename)
        self.df.to_csv(path_or_buf=path)


        return 