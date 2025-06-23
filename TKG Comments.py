# TKG Comments


# max iterations bij hill climber bij experiment is nu 2 voor test purposes, kan later meer ofc 
# order van netlist die nu naar hillclimber gepast wordt is van de chip van de beste vd trials 





"""to do
- bfs route stukje herschrijven
- algehele structuur ff helder krijgen van dat inheriten 
- landingszone maken en werkend krijgen bij elk algoritme
- boxes algo verbeteren? check ff wat het resultaat daarvan is 
- random manhattan ff verbeteren (wrm werkt die nu niet goed?) en nieuwe Visuals toevoegen aan de ppt 
- heuristic met die boxes verbeteren -> voor ordering v/d netlist toch? 
- heuristic met beam van een gate naar de ander? dus een lijn trekken en dan +/- een paar vakjes. 
ook voor ordering v/d netlist toch?
- optioneel voor later: de landing zones uitbreiden (zie stappenplan Jacob hieronder)
- evt later: oude random algo nog verbeteren (die omweg nog maken als ie erboven hovert)
- checken of de run van BFS_lz nu zo goed is 
"""

"""presentaties
Feedback
_________________________________________________________
Beginnen met een introductie van elkaar, maak nog een agenda. 
Waar ze sterk op letten is dat je verschillende algoritmen kan vergelijken. Voor- en nadelen noemen. 
Check de slide template van team Zij Smart. 
Maak het minder een procesbeschrijving van alles wat we hebben gedaan/doen. Je wil er meer een soort rode draad in maken. Dat je mensen echt meeneemt in hoe anderen moeten experimenteren hiermee. Bv: je zou kunnen proberen om het random te doen. Maar, dan stuit je hier en hier tegenaan. 
En kwantificeer dan ook de score. Wat is score? Bv (1) hoeveel valide verbindingen, en (2) de kosten. En dan met een bepaald percentage: dit algoritme vindt 10% v/d verbindingen. 
Die drieslag is wel nice. Van steeds beter. Maar wordt dan uiteindelijk met andere algoritmen. 
Wat ook een punt leek was: leg focus op hypothesen en experimenten die je doet om die te onderzoeken. Bv: we vermoedden dat we met random altijd uitkomen bij de gates als we vaak genoeg draaien. Maar dat werkt niet, want zus en zo. Bv omdat de gates dan blokkeren. Dus we vermoeden nu dat dit en dit werkt, dat hebben we ook getest. En dat dan in de drieslag. 
Beschrijving van de case is goed, kan wel iets sneller. 
Maak een slide met alle terminologie en zorg ervoor dat iedereen die consistent gebruikt. Wat hier ook goed werkt is rechts een lijstje. En dan links steeds een wisselend plaatje per term. 
Maak nog pagina’s met de resultaten. Simulaties van de kosten. 
Paginanummers doen. 
Verander de plaatjes. Maak het gewoon stap voor stap in een heel kleine grid. Zie ook Philip’s presentatie. Met een toy problem. Eerst bv een lege kleine grid. Zonder gates. Dan vier gates toevoegen en steeds dat laten oplichten. Met een edge. En dan met tekst erbij van: ‘edge’. En dan vier gates en dan crossing en collisions laten zien. 
Check ook even de powerpoint-slides van Zij-smart. 
En dan kun je bv een teller met de kosten laten zien. En dan leg je bv een paar wires en dan gaat per plaatje de kosten omhoog. En dan leg je een crossing en gaat de kosten nog meer omhoog. En dan leg je een collision en dat mag dan niet. 
Voeg een slide toe met terminologie. 
Maak slides met antwoorden op potentiële vragen die je kunt krijgen. Achteraan de presentatie. 
Kunnen zelf ook random nog heel vaak runnen als experiment. En dan zien wat de kosten zijn van alle valide oplossingen. Dus full random legal. 
"""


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

    # def check_shared_neighbours(self) -> None:
    #     """
    #     For each gate, count how many of its available edges are shared with other gates.
    #     Updates the available_edges dictionary in-place.
    #     """
    #     # double for-loop doesn't matter due to how small netlists are 
    #     for gate_coordA, gate_infoA in self.available_edges.items():
    #         neighboursA = gate_infoA['coordinates']

    #         for gate_coordB, gate_infoB in self.available_edges.items():
    #             if gate_coordA == gate_coordB:
    #                 continue

    #             neighboursB = gate_infoB['coordinates']
    #             intersection = neighboursA & neighboursB

    #             gate_infoA['shared_neighbours_coords'].update(intersection)
    #             gate_infoA['shared_neighbours_count'] += len(intersection)

    # def assign_edges(self): 
    #     """Assigns edges to gates as part of their landing zone. Check whether all the shared neighbours are actually necessary. 
    #     Drops all unnecessary shared neighbours, then reruns the procedure to see
    #     whether we have shared neighbours left.""" 

    #     for gate_coordA, gate_infoA in self.available_edges.items():
    #         # skip gates without incoming or outgoing connections
    #         if gate_infoA['count'] == 0: 
    #             continue

    #         # 1. first assign all the free non-shared edges 
    #         if gate_infoA['shared_neighbours_count'] == 0: 
    #             gate_infoA['assigned_edges'] = 
            
    #         #### to be continued... 

    #         neighboursA = gate_infoA['coordinates']

        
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

