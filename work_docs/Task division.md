**Taakverdeling.**

1.  Camille. 
    
    1.  Al gedaan: 
        
    2.  Nog doen: 
        
        1.  Iteratief algoritme. Een constructief algoritme krijgt een bepaalde netlist (op die volgorde). En dan verwijdert het iteratief algoritme de netlines van twee gate-paren, en verandert dan de volgorde van die gates in de netlist. Daarmee vind je dan de beste manier om de netlist te ordenen. Misschien nog even samen kijken naar hoe we de inheritance van andere classes doen.
            
        2.  Simulated annealing. 
            
    3.  Wishlist: 
        
        1.  Toevoegen van meer randomheid/mutaties aan het iteratieve algoritme.  
            
2.  Niek.
    
    1.  Al gedaan: 
        
        1.  Visualisatie (3D).
            
        2.  A-star maken. Hypothese: denk dat het beter werkt/meer gates verbindt tegen lagere kosten. 
            
        3.  A-star dim maken. Dit algoritme is een variatie legt de lijnen zoveel mogelijk parallel in dezelfde layers. 
            
    2.  Nog doen: 
        
        1.  Visualisatie input het .csv-bestand. 
            
        2.  A-star dim verbeteren, bijvoorbeeld dat het de netlists herschikt. 
            
        3.  Heuristieken in A-star meegeven, zoals directional steering. Dat die bv edges in een hoge density een hoge penalty geeft. 
            
        4.  Netlist husselen. 
            
    3.  Wishlist: 
        
        1.  Visualisatie aanpassen -> visualiseren wanneer de pathfinder vastloopt. Dat kunnen we ook voor de presentatie gebruiken. M.n. relevant voor de algoritmes die ook niet-valide oplossingen vinden/die vastlopen, zoals het Random algorithm. Kan ook nuttig zijn voor de tussentijdse pogingen van bv BFS, om te laten zien dat die soms spaak loopt. 
            
3.  Thomas.
    
    1.  Al gedaan: 
        
        1.  BFS
            
    2.  Nog doen: 
        
        1.  Density heuristic 
            
        2.  Beam heuristic
            
        3.  Landingsbanen
            
        4.  Boxes algorithm verbeteren 
            
        5.  Met random seed werken? 
            
        6.  Zie github
            

**Wat moeten we dan nog doen (wat niet in de individuele onderdelen is)?** 

*   Experiment class maken. 
    
*   Main() herschrijven.
    
*   Inheritance checken -> morgenochtend checken. 
    
*   Presentatie afmaken. 
    

**TA-meeting.** 

*   Uit TA-meeting: run nu alle algoritmes. En sla dan per keer op: hoe lang duurde het runnen, hoeveel valide gates heeft die geconnect, hoe hoog zijn de kosten. 
    
*   Baseline nog kwantificeren. Bv door random heel vaak te runnen. En dan te kijken naar alleen alle valide oplossingen. En daar dan de kosten van te berekenen. Maar: ons random algoritme vindt vaak geen valide oplossingen op grotere chips. Dus voor die chips dan mss BFS runnen. 
    
*   Statespace goed krijgen. 
    
    *   Meer visuals
        
    *   Duidelijker de aannames uitleggen 
        
*   Dat we een mapje maken met preferred order of netlist. Dat die shuffle algoritmes van Camille of de heuristieken van Thomas de preferred netlist bepalen.