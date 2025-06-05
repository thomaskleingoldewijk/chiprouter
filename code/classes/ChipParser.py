from typing import Dict, List, Tuple
import csv 

Coordinate = Tuple[int, int, int]

class ChipParser: 
    """A class for loading chip data from CSV files."""

    @staticmethod
    def read_gates(filepath: str) -> Dict[int, Coordinate]:  
        """Reads gate coordinates from a CSV file and returns a dictionary of gate IDs and their coordinates."""

        with open(filepath, 'r') as csvfile: 
            reader_object = csv.reader(csvfile) 
            next(reader_object)  
            gates = {}

            for row in reader_object:  
                gate_id = int(row[0])
                x = int(row[1])
                y = int(row[2])
                z = int(0) 
                gates[gate_id] = (x, y, z)  
        return gates      
        
    @staticmethod
    def read_netlist(filepath: str) -> List[Tuple[int, int]]:
         """Reads a netlist from a CSV file and returns a list of tuples representing gates that should be connected."""

         with open(filepath, 'r') as csvfile: 
            reader_object = csv.reader(csvfile) 
            next(reader_object)  
            netlist = []

            for row in reader_object: 
                gate_id_1 = int(row[0])
                gate_id_2 = int(row[1])
                netlist.append((gate_id_1, gate_id_2))  
        return netlist   

    @staticmethod
    def read_chip_dimensions(filepath: str) -> Tuple[int, int, int]:

        with open(filepath, 'r') as csvfile: 
            reader_object = csv.reader(csvfile) 
            next(reader_object)
            
            for row in reader_object: 
                x_dim = int(row[0])
                y_dim = int(row[1])
                z_dim = int(0) 
        return (x_dim, y_dim, z_dim)



    
