# Results 


### Structure

* __/results:__ contains all the results of our experiments
* __/results/Experiments:__ contains the results of test experiments 
* __/results/Single_Runs:__ contains the results of single test runs 
* __/results/grid_occupation:__ contains the calculation about the occupancy for each chip-netlist combination 
* __/results/final_results:__ contains the results of our final experiments
* __/results/experiments.md:__ lists all the experiments we have done    

### Testing

To start an experiment use the following command:

```
python main.py
```
from here you can pick 'run experiment' in the terminal to start a new experiment for each algorithm. All our experiments are listed in experiments.md, this contains an description of the experiment and how to reproduce it. 

Once you have completed an experiment, a new folder is created in '/Results/Experiments'. 
This folder contains all the relevant information about the experiment in separate files. 
This folder follows the following naming convention, here illustrated for a sample folder name: 
"Exp_Netlist3_BFS_lz_HC(y)_2025-06-23_22-02-06"
- Netlist3: the number of the netlist you chose
- BFS: the algorithm you chose
- HC(y): whether or not you chose to optimize the output with the hillclimber algorithm 
- 2025-06-23_22-02-06: the date and time at the start of the experiment 

This folder contains information about the experiment in separate files:  
1. A dataframe in .csv format with information about all the trials of the experiment, such as the number of crossings and the cost.
2. A file containing the evolution of the cost during hillclimber, and the order of the best netlist found.
3. A plot of the way that the hillclimber algorithm optimized the cost. 
4. A file that contains the check50-compatible output of the best trial of the experiment, which wasn't yet optimized by hillclimber.
5. A file that contains the check50-compatible output of the hillclimber optimization.   
Running the experiment with hillclimber optimization results in a folder with 5 files, and running it without hillclimber results in a folder with 2 files. 


## Authors

* Niek de Vries
* Thomas klein Goldewijk
* Camille Bakker 
