# TKG Comments
# we moeten nog een bruggetje bouwen via de csv. dat is veel makkelijker. dus van algo outputten naar csv. En dat dan direct in de visualization. 
# want anders is er overlap en kun je niet het een aanpassen zonder het ander aan te passen. dat moet dan anders. 
# occupied edges moet een set worden ipv list, want daarin willen we nog veel gaan zoeken en dat moet snel zijn. 
# dat oorspronkelijke algo ging mis wnr die ergens overheen hovert vanwege de volgorde van makestep. dat kun je nog aanpassen. 
## want hij wou dan terug 'hoveren' en zich dan laten zakken, maar hij moet een veel ingewikkelder pad-combinatie doen. 
# nieuwe algoritmes: A*, BFS, Boxes. Ook een heel iteratief algoritme. Zoals RRR. 
# random algo aanpassen: chat -> sequence genereren als je ergens overheen hovert. 
# in nieuwe algo's moet eigk de networks list een dictionary zijn, die de gates mapt aan een lijst. 

"""
About the buziness/boxes heuristic: 
- now I'm counting overlap double, one for each box that overlaps. We could change this later. 
- the visualization is based on a dictionary which stores per coordinate (on the base layer) how 'busy' it is. 
- we should also look towards other notions of 'buziness' than the one I'm using now. 
e.g. we could do a beam search, or we could draw a straight line between gates and look at the intersections of these lines. 
- Buziness becomes a useful heuristic only if we couple it to the ordering of the gatelist. 
So we order our netlist based on their scores on this heuristic. E.g. wire the very buzy gates first, or last. t
- beam idee is goed. 
"""




"""About the landing zones."""


    # ---------------------------------------------
    ## For later use -- Possible extensions. extend this to more edges (more than 1). e.g. that edges by default go up as well asap. 
    # ---------------------------------------------

    def check_shared_neighbours(self) -> None:
        """
        For each gate, count how many of its available edges are shared with other gates.
        Updates the available_edges dictionary in-place.
        """
        # double for-loop doesn't matter due to how small netlists are 
        for gate_coordA, gate_infoA in self.available_edges.items():
            neighboursA = gate_infoA['coordinates']

            for gate_coordB, gate_infoB in self.available_edges.items():
                if gate_coordA == gate_coordB:
                    continue

                neighboursB = gate_infoB['coordinates']
                intersection = neighboursA & neighboursB

                gate_infoA['shared_neighbours_coords'].update(intersection)
                gate_infoA['shared_neighbours_count'] += len(intersection)

    def assign_edges(self): 
        """Assigns edges to gates as part of their landing zone. Check whether all the shared neighbours are actually necessary. 
        Drops all unnecessary shared neighbours, then reruns the procedure to see
        whether we have shared neighbours left.""" 

        for gate_coordA, gate_infoA in self.available_edges.items():
            # skip gates without incoming or outgoing connections
            if gate_infoA['count'] == 0: 
                continue

            # 1. first assign all the free non-shared edges 
            if gate_infoA['shared_neighbours_count'] == 0: 
                gate_infoA['assigned_edges'] = 
            
            #### to be continued... 

            neighboursA = gate_infoA['coordinates']

        
### stappen:
# (1) tel voor elke gate hoeveel inkomende netlist verbindingen er zijn
# (2) tel voor elke gate hoeveel vrije vakjes eromheen zijn (+1 voor erboven)
# (3) voeg voor elke gate de vrije vakjes toe. Elk vakje wat aan meerdere gates wordt toegevoegd, moet je opslaan (in chip?). Laten we dit een shared neigbhour noemen. Zorg dat je hier niet alleen de x, y van weet. Maar ook de z
# (4) voor elke shared neighbour, tel hoeveel landing zones de gate nodig heeft en of de shared neighbour echt nodig is.
# (5) kies uit alle vrije vakjes en shared neigbhours per gate random welke je wilt gebruiken, dit worden de landing zones
# (6) kies uit deze landing zones welke netlist welke krijgt! Hier kan je rekening houden met het feit dat een netlist die van een chip aan de linker kant komt, een landing zone aan de linkerkant van de bestemming krijgt.
# (7) leg alvast het stukje draad van de landingzone naar de daadwerkelijke chip, en pas in de netlist aan dat die denkt dat de gate nu op de landing zone ligt
# (8) karren maar met die draden!
# (10) en dan wil je uiteindelijk gwn heel vaak simuleren van: welke free neighbour moet dan toegewezen worden aan welke gatelist verbinding uit de netlist. 

