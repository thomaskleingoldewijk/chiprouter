############ Toelichting: Dit kan weg in uiteindelijk presentatie #########################################
Voor de README kijken we o.a. naar:
De case waar de studenten mee bezig geweest zijn is duidelijk geïntroduceerd in de README.
De aanpak van de verschillende algoritmen is duidelijk beschreven in de README.
Het is na lezen van de README duidelijk hoe de resultaten te reproduceren zijn, via een interface (command line), argumenten die meegegeven kunnen worden voor de verschillende functionaliteiten/algoritmen, of bijvoorbeeld een duidelijke uitleg welke file te runnen om welk resultaat te krijgen.

Oplevering
Bij deze laatste milestone lever je de code van het project in. De code is een artifact bij de eindpresentatie. Het idee is dat anderen (lees: de staff) de resultaten uit de presentatie kan reproduceren. Dat betekent dat de code vooral begrijpelijk moet zijn en er instructies moeten zijn om de verschillende resultaten te reproduceren.

Minimumeisen
Er is een README.md aanwezig.
Eventuele afhankelijkheden (dependencies) staan in een requirements.txt of soortgelijks.
Alle code om de resultaten uit de presentatie te produceren is aanwezig.
############################################################################################################

# Chips & Circuits

Chips are found in electrical devices and consist of a silicon plate. On this plate, there are mutiple gates that have to be connected. The amount of possibilities for connceting all the gates in a single chip is enormeous. This gives rise to our problem; How can we find the best solution for connecting all the gates on a chip? 
A chip exists on a grid in manhattan style, with a base-layer and 7 layers of the same size on top of this base-layer. All the gates are located on the base-layer. 
There are a few hard constraints that determine if a solution is valid and some soft constraints that calculate the cost of a chip. To make a valid chip, all gates in the netlist of a chip have to be connected. Another hard constraint is that collisions are not allowed, so only one netline can occupy an edge in the chip. Lastly, netlines cannot go through gates. While the soft constraints are allowed, we want to keep them as low as possible. This means that we want to avoid crossings, netlines crossing eachother perpendicular, and make netlines as short as possible. 

## Aan de slag (Getting Started)

### Vereisten (Prerequisites)

Deze codebase is volledig geschreven in [Python3.8.3](https://www.python.org/downloads/). In requirements.txt staan alle benodigde packages om de code succesvol te draaien. Deze zijn gemakkelijk te installeren via pip dmv. de volgende instructie:

```
pip install -r requirements.txt
```

### Structuur (Structure)

Alle Python scripts staan in de folder Code. In de map Data zitten alle input waardes en in de map resultaten worden alle resultaten opgeslagen door de code.

### Test (Testing)

Om de code te draaien met de standaardconfiguratie (bv. brute-force en voorbeeld.csv) gebruik de instructie:

```
python main.py
```

## Auteurs (Authors)

* Ik

## Dankwoord (Acknowledgments)

* StackOverflow
* minor programmeren van de UvA
