from typing import Dict, List, Tuple
import csv

# A coordinate is represented as an (x, y, z) tuple
Coordinate = Tuple[int, int, int]


class ChipParser:
    """
    ChipParser is a class responsible for reading chip-related data from CSV files.
    It provides static methods to read gate locations, netlists (connections between gates),
    and chip dimensions. These are typically used to initialize a Chip object.
    """

    @staticmethod
    def read_gates(filepath: str) -> Dict[int, Coordinate]:
        """
        Reads gate coordinates from a CSV file.

        Each row in the CSV (excluding the header) must contain:
        - gate_id (int)
        - x coordinate (int)
        - y coordinate (int)

        The z-coordinate is set to 0 by default.

        Parameters:
            filepath (str): Path to the CSV file containing gate data.

        Returns:
            Dict[int, Coordinate]: A dictionary mapping gate IDs to (x, y, z) coordinates.
        """

        # Open the CSV file and read its content
        with open(filepath, 'r') as csvfile:
            reader_object = csv.reader(csvfile)
            next(reader_object)  # Skip the header row

            gates = {}
            for row in reader_object:
                gate_id = int(row[0])
                x = int(row[1])
                y = int(row[2])
                z = 0
                gates[gate_id] = (x, y, z)

        return gates

    @staticmethod
    def read_netlist(filepath: str) -> List[Tuple[int, int]]:
        """
        Reads the netlist from a CSV file, specifying connections between gates.

        Each row in the CSV (excluding the header) must contain:
        - gate_id_start (int)
        - gate_id_end (int)

        Parameters:
            filepath (str): Path to the CSV file containing the netlist.

        Returns:
            List[Tuple[int, int]]: A list of tuples, where each tuple represents a connection
                                   between two gate IDs.
        """

        with open(filepath, 'r') as csvfile:
            reader_object = csv.reader(csvfile)
            next(reader_object)  # Skip the header row

            netlist = []
            for row in reader_object:
                # print(row)
                gate_id_1 = int(row[0])
                gate_id_2 = int(row[1])
                netlist.append((gate_id_1, gate_id_2))

        return netlist

    @staticmethod
    def read_chip_dimensions(filepath: str) -> Tuple[int, int, int]:
        """
        Reads the chip's dimensions from a CSV file.

        Assumes the first data row contains:
        - width (int)
        - height (int)

        The number of layers (z-dimension) is hardcoded to 7 on top of the base layer,
        but can be adjusted depending on your use case.

        Parameters:
            filepath (str): Path to the CSV file containing chip dimensions.

        Returns:
            Tuple[int, int, int]: A tuple (width, height, layers) representing chip size.
        """

        with open(filepath, 'r') as csvfile:
            reader_object = csv.reader(csvfile)
            next(reader_object)  

            row = next(reader_object)  
            x_dim = int(row[0])
            y_dim = int(row[1])
            z_dim = 8  

        return (x_dim, y_dim, z_dim)

    def get_input(netlist_number):
        ''' netlist_number is directly linked to a specific chip. 
        therefore entering the netlist number is sufficient to select chip and netlist.
        Function returns:
        gate_dict   : Dict[int, Coordinate]: A dictionary mapping gate IDs to (x, y, z) coordinates.
        netlist     : List[Tuple[int, int]]: A list of tuples, where each tuple represents a connection between two gate IDs.
        dimensions  : Tuple[int, int, int]: A tuple (width, height, layers) representing chip size. (starts at 0,0)
        chip        : string containing name of the chip: 'chip_0', 'chip_1', 'chip_2'
        '''
        
        chiplist = ['chip_0','chip_0','chip_0','chip_0','chip_1','chip_1','chip_1','chip_2','chip_2','chip_2']
        chip = chiplist[netlist_number]
        
        gatedict = ChipParser.read_gates('data/gates&netlists/'+chip+'/print_'+chip[5:]+'.csv')
        netlist = ChipParser.read_netlist('data/gates&netlists/'+chip+'/netlist_'+str(netlist_number)+'.csv')
        dimensions = ChipParser.read_chip_dimensions('data/gates&netlists/'+chip+'/'+chip+'_size.csv')

        return gatedict,netlist,dimensions,chip