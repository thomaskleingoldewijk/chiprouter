"""Utilities for reading chip data from CSV files.

Classes
-------
ChipParser
    Provides static methods for parsing gate locations, netlists and dimensions.
"""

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
        """Read gate coordinates from ``filepath``.

        Arguments
        ---------
        filepath : str
            Path to the CSV file containing gate data.

        Returns
        -------
        gates : Dict[int, Coordinate]
            Mapping of gate IDs to ``(x, y, z)`` coordinates. ``z`` is set to ``0``.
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
        """Read a netlist describing gate connections.

        Arguments
        ---------
        filepath : str
            Path to the CSV file containing the netlist.

        Returns
        -------
        netlist : List[Tuple[int, int]]
            List of ``(gate_a, gate_b)`` tuples describing all connections.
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
        """Read chip grid dimensions from ``filepath``.

        Arguments
        ---------
        filepath : str
            Path to the CSV file containing chip dimensions.

        Returns
        -------
        (x_dim, y_dim, z_dim) : Tuple[int, int, int]
            ``(width, height, layers)`` size of the chip. ``layers`` is fixed to ``8``.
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
        """Return gates, netlist and dimensions for ``netlist_number``.

        Arguments
        ---------
        netlist_number : int
            Index specifying which chip/netlist combination to load.

        Returns
        -------
        gatedict : Tuple[Dict[int, Coordinate], 
            Gates dictionary,  and chip name.
        netlist : List[Tuple[int, int]]
            netlist
        dimensions : Tuple[int, int, int], str]
            dimensions of the chip
        chip : string
            chip name 
        """
        
        chiplist = ['chip_0','chip_0','chip_0','chip_0','chip_1','chip_1','chip_1','chip_2','chip_2','chip_2']
        chip = chiplist[netlist_number]
        
        gatedict = ChipParser.read_gates('data/gates&netlists/'+chip+'/print_'+chip[5:]+'.csv')
        netlist = ChipParser.read_netlist('data/gates&netlists/'+chip+'/netlist_'+str(netlist_number)+'.csv')
        dimensions = ChipParser.read_chip_dimensions('data/gates&netlists/'+chip+'/'+chip+'_size.csv')

        return gatedict,netlist,dimensions,chip