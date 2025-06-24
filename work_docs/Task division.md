**Taakverdeling.**

Deadlines:
- vrijdag 1700 individuele technische beschrijvingen
- dinsdag 23:59 experiment deadline
- woensdag 23:59 oplevering URL github
- donderdag en vrijdag presentaties: vrijdagochtend klaar (kan nog donderdag worden)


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
        
        1.  Visualisatie input het .csv-bestand: gedaan
            
        2.  A-star dim verbeteren, bijvoorbeeld dat het de netlists herschikt. 
            
        3.  Heuristieken in A-star meegeven, zoals directional steering. Dat die bv edges in een hoge density een hoge penalty geeft. eventueel highways predefinieren
            
        4.  Netlist husselen. 
            
    3.  Wishlist: 
        
        1.  Visualisatie aanpassen -> visualiseren wanneer de pathfinder vastloopt. Dat kunnen we ook voor de presentatie gebruiken. M.n. relevant voor de algoritmes die ook niet-valide oplossingen vinden/die vastlopen, zoals het Random algorithm. Kan ook nuttig zijn voor de tussentijdse pogingen van bv BFS, om te laten zien dat die soms spaak loopt. 
        2. nets individueel plotten, vergelijken oplossingen (visueel en quantitatief), shortest plot, squares
            
3.  Thomas.
    
    1.  To do: 
        - Experimenten runnen uit ons lijstje, bijhouden welke je gedaan hebt en in mapje opslaan 
        - Zorgen dat het allemaal werkt voor die set-varianten 
        - Presentatie fixen
        - Dubbelchecken hoe experiment alles opslaat; slaat hij echt de check50 van alle beste varianten op bv? en van bv de hillclimber? 
            

**Wat moeten we dan nog doen (wat niet in de individuele onderdelen is)?** 

*   Experiment class maken: zie onder
    
*   Main() herschrijven.
    
*   Inheritance checken -> morgenochtend checken. 

*   github organiseren volgens model
    
*   Presentatie afmaken (allemaal): zie onder

**TA-meeting.** 

*   Uit TA-meeting: run nu alle algoritmes. En sla dan per keer op: hoe lang duurde het runnen, hoeveel valide gates heeft die geconnect, hoe hoog zijn de kosten. 
    
*   Baseline nog kwantificeren. Bv door random heel vaak te runnen. En dan te kijken naar alleen alle valide oplossingen. En daar dan de kosten van te berekenen. Maar: ons random algoritme vindt vaak geen valide oplossingen op grotere chips. Dus voor die chips dan mss BFS runnen. 
        
*   Dat we een mapje maken met preferred order of netlist. Dat die shuffle algoritmes van Camille of de heuristieken van Thomas de preferred netlist bepalen.

** Experiment **
- check tevoren alle codes van de algoritmen met simpele cases
- run verschillende algoritmen op dezelfde machines, evt op verschillende chips (zie beschrijving)
    rapporteer specs van de computer, gebruik geen profiler tijdens de meting
- gebruik aan het begin van het experiment (dus NIET bij iedere aanroep van een algoritme!) een seed:
    import random \n random.seed(42) \n random.random
- leg vast per run van algoritme
    o	tijd, aantal evaluaties
    o	percentage niet valid (Identificeer potentiele biases) / hoeveel nets correct
    o	cost, eventueel opbouw: aantal crossings en aantal edges used
    o	eventueel progressie van optimalisatie
- leg vast per experiment:
    o	variantie, sd, quintiles, mean, median, 
    o	eventueel mann whitney
- eventueel grid search voor tunen parameters per instantie (chip/netlist)
- Een algoritme is in deze context beter als het een betere oplossing kan vinden binnen dezelfde tijd als een ander algoritme.
- definieer betere oplossing

** Presentatie **

Aanwijzingen: Concreet ga je een presentatie geven in de volgende vorm:
Een introductie waarin je elkaar kort introduceert.
Een scherpe en korte uitleg van de case, waarin je ook de terminologie introduceert.
Een introductie in het op te lossen probleem en waar de uitdaging zit.
Een methode-sectie waarin de verschillende algoritmen worden uitgelegd.
Een resultatensectie met de verschillende behaalde resultaten.
Een vergelijkingssectie waarin de resultaten worden besproken en vergeleken.
Een conclusie waarin de oplossing van de case duidelijk naar voren komt.
Eventueel een future work sectie waarin je onderbouwde ideeën geeft voor vervolgonderzoek.

Voorstel voor presentatie:
-	Introductie van elkaar en agenda
-	Beschrijving probleem, chips, definities, constraints and cost schema
    o	B.v. over grid, collisions prohibited, crossings 300 (double crossings 600)
    o	theoretisch beste score
-	Beschrijving state space: hoe groot is het probleem? (per chip) 
    o	meer visuals, aannames uitleggen
    o	Random edges werkt niet, waarom? deel van state space niet relevant.
    o	Nets: 
        	minimal distance: niet per se valide als kortste pad echter …
        	permutaties van volgorde implementatie van netlists
    o	Hoe schaalt het?  waarom schaalt het zo? welke vereenvoudiging, "geen rekening met effect..."
-	Methoden : 
    o	overall opzet
    o	welke outcome parameters
    o   lijst van algoritmen (incl social algorithm): welke gaan we bespreken (niet het social algorithm)
-	Bespreken geselecteerde algoritmen:
    o	Korte beschrijving
    o	Hypothese: 
        	Achtergrond
        	Waarom naar verwachting beter? 
        	specifics: hoe opgezet (vb temp verloop bij SA) en waarom zo?
        	Resultaten met illustratie (en toetsing)
        	Waarom wel / niet beter
    o	Een vergelijkingssectie waarin de resultaten worden besproken en vergeleken.
-	Conclusie (oplossing van de case) en future directions
-	Extra slides voor andere algoritmen (oa social algorithm) en potentiele vragen
Notes: 
- kijk uit met claims, pas op voor biases
- liever minder promise en meer overdeliver
- geef een oplossing voor de case
- geen code, liever geen tabel (teveel data)
