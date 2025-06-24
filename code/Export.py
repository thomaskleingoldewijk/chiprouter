import os, sys
import datetime
import numpy as np
import copy 
import matplotlib.pyplot as plt
import pandas as pd
import time 

from visualization.visualization2 import ShowChip, CSVChipVisualizer
from code.classes.chip import Chip 
from code.classes.chipparser import ChipParser
from code.algorithms.random import Random
from code.algorithms.full_random_illegal import full_random_illegal
from code.algorithms.full_random_legal import full_random_legal
from code.algorithms.random_within_manhattan import random_within_manhattan
from code.algorithms.breadth_first_search import *
from code.algorithms.a_star import *
from code.algorithms.hill_climber import hill_climber
from code.classes.density import Density

def output_check50(chip, output_path, algo_name, netlist_number):
    """
    This function writes the output into a check50-compatible CSV file.

    Args:
        chip (Chip): The solved chip object.
        output_path (str): The full path where the file will be saved.
        algo_name (str): The name of the algorithm or run.
        netlist_number (int): The number of the netlist.
    """

    # Get the number of the chip 
    chiplist = ['chip_0','chip_0','chip_0','chip_0','chip_1','chip_1','chip_1','chip_2','chip_2','chip_2']
    chip_number = chiplist[netlist_number]

    # The Experiment class now provides the full, correct path.
    with open(output_path, "w") as f:
        f.write("net,wires\n")

        # Write each connected net and its path
        for net, wire in chip.networks.items():
            f.write(f"\"{net}\",\"{wire}\"\n")

        # Write the final summary line with the algorithm name and total cost
        f.write(f"chip_{chip_number}_net_{netlist_number},{chip.check_cost()}\n")