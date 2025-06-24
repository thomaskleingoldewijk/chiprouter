Runnen: 
"""Als we onze vragen willen testen, dan moeten we de volgende runs doen:"""
Random (10000 keer draaien) + hillclimber. 
Random_manhatten (10000 keer draaien) + hillclimber. 
A* (1 trial) + hillclimber
A*+heuristiek+hillclimber (nieuw algoritme/class, not te schrijven), daarna hillclimber op die networks-lijst testen op chip 5. 
BFS (1 keer)
BFS (1 trial) + hillclimber
BFS met landing zones (10000 keer)
BFS met antennes (10000 keer)
BFS+heuristiek (10000 trials) +hillclimber
Met Density de netlist shuffelen en dan BFS draaien op die netlist.
Met A* de netlist shuffelen en dan BFS draaien op die netlist.
BFS (1 keer) terwijl we de netlist blijven shuffelen. 
A* (1 keer) terwijl we de netlist blijven shuffelen. 


### Experiment 1: Random + Hillclimber 

#### path in terminal:
* MAIN MENU: 1. Run Experiment
* RUNNING EXPERIMENT: netlist_number 5
* How many trials do you want to run: 10.000
* Choose algorithm: 3. Random
* Do you want to optimize the result using hill climber: Y


### Experiment 2: Random_manhatten + Hillclimber 

#### path in terminal:
* MAIN MENU: 1. Run Experiment
* RUNNING EXPERIMENT: netlist_number 5
* How many trials do you want to run: 10.000
* Choose algorithm: Random_manhattan
* Do you want to optimize the result using hill climber: Y


