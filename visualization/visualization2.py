import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from mpl_toolkits.mplot3d.art3d import Line3DCollection
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import itertools
import numpy as np
import os
import sys
import ast
import time
import tkinter as tk
from tkinter import filedialog
from code.classes.chipparser import ChipParser
from code.classes.chip import Chip
from code.classes.density import Density

class CSVChipVisualizer:

	_root = None  # Keep one hidden root for the whole app

	@staticmethod
	def select_file():
		# Only create root once, hide it
		if CSVChipVisualizer._root is None:
			CSVChipVisualizer._root = tk.Tk()
			CSVChipVisualizer._root.withdraw()

		# Use a separate Toplevel window
		dialog_parent = tk.Toplevel(CSVChipVisualizer._root)
		dialog_parent.geometry("1x1+200+200")  # Tiny window in safe screen area
		dialog_parent.lift()
		dialog_parent.attributes("-topmost", True)
		dialog_parent.update()  # Ensure window is drawn	

		start_dir = os.path.dirname(os.path.abspath(sys.argv[0]))

		file_path = filedialog.askopenfilename(
		parent=dialog_parent,
		initialdir=start_dir,
		title="Select .CSV file",
		filetypes=[("CSV Files", "*.csv"), ("All files", "*.*")]
		)

		# Clean up only the Toplevel, not the root
		dialog_parent.destroy()

		return file_path
		
	@staticmethod
	def visualize_csv(path: str = None, no_error: bool = False):
		'''
		Visualizes nets on a chip starting from a csv output file.
		Parameters:
		- path (str,optional): Path to the input .csf file. If not provided or invalid, a file dialog box is 
		opened unless 'no_error' is True.
		- no_error (boolean, optional): If True no file dialog box is given, but only an error message is printed,
		and the method exits.
		The method:
		- extracts the chip id and netlist number used from the last line
		- loads gate info and chip diensions based on the chip type from data
		- loads net paths to a list of nets, each consisting of a list of tuples representing the coordinates.
		- calls ShowChip to visualize the chip.
		'''
	
		# validate path
		if path and os.path.isfile(path):
			final_path = path
		else:
			# If no valid path but path was given print warning
			if path:
				print(f"File not found: {path}")
			
			# if no_error is True, e.g. in script, give no filedialog
			if no_error:
				return
			
			# create filedialogbox
			final_path = CSVChipVisualizer.select_file()
			if not final_path:
				print("No file selected.")
				return

		# Read file
		with open(final_path, 'r') as file:
			lines = file.readlines()
		
		nets = []
		# loop over the lines, skipping the first and last line
		for i, line in enumerate(lines[1:], start=2):
			if line[:4].lower() == 'chip':
				chip_info = line.strip().split(',')[0]
				break

			try:
				parts = line.strip().split('", "')
				if len(parts) != 2:
					parts = line.strip().split('","')
				if len(parts) != 2:
					raise ValueError("Unexpected format")
				_, coords_str = parts
				coords_str = coords_str.strip().rstrip('"').lstrip('"')
				coord_list = ast.literal_eval(coords_str)
				nets.append(coord_list)
			except (ValueError, SyntaxError) as e:
				print(f'WARNING: Line {i} failed to parse line:\n {line.strip()}\n Error: {e}')
				print(f'Skipping this net in file: {path}')

		# get chip info

		if not chip_info.startswith('chip_') or '_net_' not in chip_info:
			print(f'WARNING: Unexpected format in last line: { chip_info}')
			print(f'on last line of: {path}')
			print('Example of a non-related correct format: "chip_2_net_9,59871"')
			print('program will continu by trying to interprete this line')

		try:
			netlist_number = int(chip_info.split('_')[-1])
		except ValueError:
			print(f'WARNING: Could not extract netlist number from:\n {chip_info}')
			print(f'on last line of: {path}')
			print('Example of a non-related correct format: "chip_2_net_9,59871"')
			print('This file is skipped')
			return

		chiplist = ['chip_0','chip_0','chip_0','chip_0','chip_1','chip_1','chip_1','chip_2','chip_2','chip_2']
		if netlist_number >= len(chiplist):
			print(f'Netlist number {netlist_number} out of range.")')
			print(f'in chip_info {chip_info} on last line of: {path}')
			print('Example of a non-related correct format: "chip_2_net_9,59871"')
			print('This file is skipped')
			return
		
		chip = chiplist[netlist_number]
		datapath = 'data/gates&netlists/' + chip
		gatedict = ChipParser.read_gates(f'{datapath}/print_{chip[5:]}.csv')
		dimensions = ChipParser.read_chip_dimensions(f'{datapath}/{chip}_size.csv')
		
		myPlot = ShowChip(" ",dimensions, gatedict, nets)
		myPlot.display()

	@staticmethod
	def visualize_manhattan_boxes():
		print('enter manhattan in visualize')
		for netlist_number in range(1, 10):  # 1 to 9 inclusive
			print(f"Processing netlist {netlist_number}")
			
			# Load chip data
			gatedict, netlist, dimensions, chip_name = ChipParser.get_input(netlist_number)
			
			# Create chip instance
			mychip = Chip(dimensions, netlist, gatedict)
			
			# Create density analyzer
			mydensity = Density(mychip)
			
			mydensity.define_boxes()
			mydensity.compute_overlaps()

			# Plot heatmap
			mydensity.plot_heatmap()
		return
	
	@staticmethod
	def get_input(netlist_number):
		''' netlist_number is directly linked to a specific chip. 
        therefore entering the netlist number is sufficient to select chip and netlist.
        Function returns:
        gate_dict   : Dict[int, Coordinate]: A dictionary mapping gate IDs to (x, y, z) coordinates.
        netlist     : List[Tuple[int, int]]: A list of tuples, where each tuple represents a connection between two gate IDs.
        dimensions  : Tuple[int, int, int]: A tuple (width, height, layers) representing chip size. (starts at 0,0)
        chip        : string containing name of the chip: 'chip_0', 'chip_1', 'chip_2'
		note: @for now implemented twice since referral could not be arranged.
        '''
        
		chiplist = ['chip_0','chip_0','chip_0','chip_0','chip_1','chip_1','chip_1','chip_2','chip_2','chip_2']
		chip = chiplist[netlist_number]

		gatedict = ChipParser.read_gates('data/gates&netlists/'+chip+'/print_'+chip[5:]+'.csv')
		netlist = ChipParser.read_netlist('data/gates&netlists/'+chip+'/netlist_'+str(netlist_number)+'.csv')
		dimensions = ChipParser.read_chip_dimensions('data/gates&netlists/'+chip+'/'+chip+'_size.csv')

		return gatedict,netlist,dimensions,chip

class ShowChip(): 
	''' This function visualizes a 3D grid, showing the position of gates and nets'''
	
	def __init__(self, name, grid_dimensions, gate_dict, networks):
		'''
        Initializes a Visualization instance.
		grid_dimensions	tuple 	(x,y,z)							number of nodes in the dimensions
		gate_dict				dictionary {Nr : (x,y,z), ... }	dictionary showing position of gates in base layer (3D)
		networks    			[[coordinates of net]...] 		List of nets, containing for each a list of tuples containing the 3D coordinates'''

		self.x_dim, self.y_dim, self.z_dim,= grid_dimensions 
		self.gate_dict  = gate_dict 
		self.nets = networks
		self.name = name 
		self.top_visible_layer = self.z_dim -1
		
		self.fig = plt.figure()
		self.ax = self.fig.add_subplot(111, projection='3d', facecolor='black')
		self.title = (f"3D Grid with Numbered Gates (H for help): {self.name}")
		self.ax.set_box_aspect([1, 1, 1])  
		self.fig.patch.set_facecolor('black')
		self.ax.set_facecolor('black')
		self.help_box = None 

		self.build_base_visuals()
		self.fig.canvas.mpl_connect('key_press_event', self.on_key)

	def display(self):
		plt.title(self.title, color='white')
		plt.tight_layout()
		plt.show()

	def build_base_visuals(self):
		self.plot_grid()
		self.plot_gates()
		self.plot_nets()
		
	def on_key(self, event):
		if 	event.key.isdigit():
			self.top_visible_layer = min(7, int(event.key))	
		elif event.key.upper() == 'H':
			self.toggle_help_box()
		elif event.key.upper() == 'Q':
			self.top_visible_layer = 0
		elif event.key.upper() == 'R':
			self.top_visible_layer = 7

		self.update_view()
	
	def toggle_help_box(self):
		if self.help_box is None:
			help_text = (
				"Key Controls:\n"
				"  0   : Show Base layer only\n"
				"  1–7: Show up to indicated layer\n"
				"  R   : Reset to full grid\n"
				"  H   : Toggle this help\n"
				"  Q   : Quit\n"
			)
			self.help_box = self.fig.text(
			0.02, 0.02, help_text,
			fontsize=9, color='white', backgroundcolor='black',
			verticalalignment='bottom', horizontalalignment='left'
			)
		else:
			visible = self.help_box.get_visible()
			self.help_box.set_visible(not visible)

		self.fig.canvas.draw_idle()
	
	def plot_grid(self):
		''' Construct the 3D grid: 
		Note: *points creates individual tuples, that are packed and transposed to create 3 lists xs,ys,zs to plot.'''

		if self.top_visible_layer ==0:
			gridlines = []
		else:
			# calculate points in base layer and grid lines at fixed x,y of length z_dim
			z_start = list(itertools.product(range(self.x_dim), range(self.y_dim)))
			xs, ys = zip(*z_start)
			gridlines = [[(x, y, 0), (x, y, self.top_visible_layer)] for x, y in z_start]

			# calculate grid lines at fixed x,z of length y_dim and add to gridlines
			y_start = list(itertools.product(range(self.x_dim), range(1,self.top_visible_layer+1)))
			xs, zs = zip(*y_start)
			gridlines += [[(x, 0, z), (x, self.y_dim-1, z)] for x, z in y_start]

			# calculate grid lines at fixed y,z of length x_dim and add to gridlines
			x_start = list(itertools.product(range(self.y_dim), range(1,self.top_visible_layer+1)))
			xs, zs = zip(*x_start)
			gridlines += [[(0, y, z), (self.x_dim-1, y, z)] for y, z in x_start]

		baselines = [[(x, 0, 0), (x, self.y_dim-1, 0)] for x in range(self.x_dim)]
		baselines += [[(0, y, 0), (self.x_dim-1, y, 0)] for y in range(self.y_dim)]

		all_lines = gridlines + baselines
		colors = ['gray'] * len(gridlines) + ['yellow'] * len(baselines)

		collection = Line3DCollection(all_lines, colors=colors, linewidths=0.3)
		self.ax.add_collection3d(collection)

		self.set_style()

		# # Draw the contour of the grid
		# self.draw_wireframe()

	def set_style(self):
		self.net_colors = [
			'red', 'blue', 'green', 'orange', 'purple', 'pink', 'cyan', 'magenta',
			'lime', 'teal', 'indigo', 'maroon', 'olive', 'navy', 'coral', 'turquoise',
			'plum', 'brown', 'orchid', 'gold', 'salmon', 'tomato', 'peru', 'khaki',
			'lavender', 'aqua', 'crimson', 'darkblue', 'darkgreen', 'darkred', 'firebrick',
			'seagreen', 'mediumblue', 'mediumvioletred', 'mediumorchid', 'mediumpurple',
			'midnightblue', 'dodgerblue', 'deepskyblue', 'steelblue', 'royalblue',
			'slateblue', 'springgreen', 'lawngreen', 'lightgreen', 'forestgreen',
			'limegreen', 'palegreen', 'darkseagreen', 'lightseagreen', 'mediumseagreen',
			'cadetblue', 'powderblue', 'skyblue', 'lightskyblue', 'lightblue', 'deepskyblue',
			'mediumturquoise', 'darkturquoise', 'lightcoral', 'hotpink', 'deeppink',
			'fuchsia', 'violet', 'mediumslateblue', 'slategray', 'sienna', 'rosybrown',
			'chocolate', 'indianred', 'darkorange', 'orangered', 'lightsalmon',
			'darksalmon', 'mediumaquamarine', 'chartreuse', 'aquamarine', 'mediumspringgreen',
			'#8B008B', '#5F9EA0']

		self.ax.set_xticks(range(self.x_dim))
		self.ax.set_yticks(range(self.y_dim))
		self.ax.set_zticks(range(self.top_visible_layer + 1))

		self.ax.set_xlabel('X', color='white')
		self.ax.set_ylabel('Y', color='white')
		self.ax.set_zlabel('Z', color='white')
		self.ax.tick_params(colors='white')

		self.ax.set_facecolor('black')
		self.ax.set_box_aspect([1, 1, 1])

		self.ax.set_xlim([0, self.x_dim - 1])
		self.ax.set_ylim([0, self.y_dim - 1])
		zmax = self.top_visible_layer + 1
		# if zmax == 0:
		# 	zmax = 0.1  # or 0.01, just to prevent singular transform
		self.ax.set_zlim([0, self.top_visible_layer + 1])

		self.ax.xaxis.pane.set_visible(False)
		self.ax.yaxis.pane.set_visible(False)
		self.ax.zaxis.pane.set_visible(False)
		self.ax.grid(False)

		self.ax.set_title(self.title, color='white')

	def plot_gates(self):
		# Plot yellow gate nodes and label with gate number
		# for node_id, (x, y, z) in self.gate_dict.items():
		# 	self.ax.scatter(x, y, z, color='yellow', s=60)
		# 	self.ax.text(x, y, z, f"{node_id}", color='white', fontsize=8)	

		for node_id, pos in self.gate_dict.items():
			self.draw_cube(pos, size=0.2, color='yellow')
			self.ax.text(pos[0]+0.2, pos[1]+0.2, pos[2], f"{node_id}", color='yellow', fontsize=8)	

	def plot_nets(self):
		# Plot the nets each with their own color but not gray/yellow . 
		# hex: dark magenta, cadet blue (distinct and not gray/yellow)

		for id_color,net in enumerate(self.nets):
			color = self.net_colors[id_color % len(self.net_colors)]

			# complete chip is shown
			if self.top_visible_layer == self.z_dim -1:
				for i in range(len(net)-1):
					x1, y1, z1 = net[i]
					x2, y2, z2 = net[i+1]
					self.ax.plot([x1, x2], [y1, y2], [z1,z2], color=color, linewidth=3)

			# top layers are removed
			else:
				for i in range(len(net)-1):
					x1, y1, z1 = net[i]
					x2, y2, z2 = net[i+1]
					
					# select the edges with at least 1 z-value in the visible range
					min_z = min(z1,z2)
					if min_z <= self.top_visible_layer:

						# reduce transparency of edges in non-top layers
						if min(z1,z2) < self.top_visible_layer:
							self.ax.plot([x1, x2], [y1, y2], [z1, z2], color=color, linewidth=3, alpha=0.5)
						
						# if z1 is in top layer
						if z1 == self.top_visible_layer:
							self.ax.plot([x1, x2], [y1, y2], [z1, z1 + (0.1 * (z2-z1))], color=color, linewidth=5, alpha=1.0)
						elif z2 == self.top_visible_layer:
							self.ax.plot([x1, x2], [y1, y2], [z2, z2 + (0.1 * (z1-z2))], color=color, linewidth=5, alpha=1.0)

	def update_view(self):
		# Clear the 3D axes
		self.ax.cla()

		# Rebuild the grid with only visible layers
		self.plot_grid()

		# Optionally re-plot gates/nets if needed
		self.plot_gates()
		self.plot_nets()

		self.set_style()

		# Redraw canvas
		self.fig.canvas.draw_idle()

	def draw_cube(self, center, size=0.5, color='yellow'):
		"""Draw a cube centered at center (x, y, z) with a given size."""
		x, y, z = center
		s = size / 2  # half-size for centering

		if self.top_visible_layer == 0:
			# if only 1 layer show rectangles
			faces = [[
				[x - s, y - s, 0],
				[x + s, y - s, 0],
				[x + s, y + s, 0],				
				[x - s, y + s, 0]
    		]]
		else:
			# keep aspect ratio in case of fewer layers by adjusting s in z-direction
			zs = s * self.top_visible_layer/7

			# Define 8 corners of the cube
			corners = np.array([
				[x - s, y - s, z - zs],
				[x + s, y - s, z - zs],
				[x - s, y + s, z - zs],
				[x + s, y + s, z - zs],
				[x - s, y - s, z + zs],
				[x + s, y - s, z + zs],
				[x + s, y + s, z + zs],
				[x - s, y + s, z + zs]
			])

			# Define 6 sides of the cube
			faces = [
				[corners[i] for i in [0, 1, 3, 2]],  # bottom
				[corners[i] for i in [4, 5, 6, 7]],  # top
				[corners[i] for i in [0, 1, 5, 4]],  # front
				[corners[i] for i in [2, 3, 6, 7]],  # back
				[corners[i] for i in [1, 3, 6, 5]],  # right
				[corners[i] for i in [0, 2, 7, 4]]   # left
			]

		cube = Poly3DCollection(faces, facecolors=color, edgecolors='yellow', linewidths=0.3)
		self.ax.add_collection3d(cube)