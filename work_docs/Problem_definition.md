# Problem definition and approach
Defining the problem
a good arrangement of logical gates and short nets between them is of vital importance, both economically and performancewise:
- gates have already been arranged
- find very short wiring patterns.

# Input
- netlist = list of connectable gates. Contains in column 'chip_a' and 'chip_b' the gatenumbers to be connected.
- Printlist = list of gates. Gives number of gate in column 'chip', position('x','y') starting at 0 = edge of print (can contain wiring).

# Constraints & Cost
- Wires can go: North, South, East and West, and up and down (distance between levels = distance between grid points). 
- Gates are located in the base layer (layer = 0)
- Maximum on top of base layer is 7 layers 
- Nets cannot go through another gate
- No collision, i.e. no sharing of an edge

# Costs
- one step costs 1 unit length of wire.
- penalty per crossing 300
- crossing of 3 nets in a gtidpoint costs 600

# Needed
- een criterium dat aangeeft of een oplossing correct is, of rangschikt dat de ene oplossing beter is dan de andere.
- een hill climber: Je probeert een aantal aanpassingen en kijkt welke daarvan de score in de juiste richting beweegt. Je hebt immers geen afgeleidenn dus kunt geen gradient descent gebruiken .

# Cost calculation
Cost = n + 300 * k + 600 * k2
where: 
    Cost = total costs
    n = number of unit length wires that are used 
    k = number of crossings
    k2 = number of double crossings (3D)
