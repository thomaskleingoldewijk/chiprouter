import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from mpl_toolkits.mplot3d.art3d import Line3DCollection
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import itertools
import numpy as np

def main():

	# grid dimensions (gridsizes 7x7, 18x13 and 18x17)
	dimensions = (7,7,8)

	# Directory: gate_number → (x, y) coordinate
	gatedict = {0: (1, 2, 0),1: (2, 3, 0),2: (0, 0, 0),3: (3, 1, 0)}

	# custom light blue edges between gate nodes (by number)
	networks = [[(0,1,1),(0,1,2),(1,1,2),(1,2,2),(1,3,2),(1,4,2)],[(0,2,0),(0,3,0),(0,4,0),(0,5,0),(1,5,0),(1,6,0)]]
	
	myPlot = ShowChip(dimensions, gatedict, networks)
	myPlot.display()

	return

class ShowChip(): 
	''' This function visualizes a 3D grid, showing the position of gates and nets'''
	
	def __init__(self, grid_dimensions, gate_dict, networks):
		'''
        Initializes a Visualization instance.
		grid_dimensions	tuple 	(x,y,z)							number of nodes in the dimensions
		gate_dict				directory {Nr : (x,y,z), ... }	directory showing position of gates in base layer (3D)
		networks    			[[coordinates of net]...] 		List of nets, containing for each a list of tuples containing the 3D coordinates'''

		self.x_dim, self.y_dim, self.z_dim,= grid_dimensions 
		self.gate_dict  = gate_dict 
		self.nets = networks

		self.maxdim = max(self.x_dim, self.y_dim, self.z_dim)
		self.top_visible_layer = self.z_dim -1
		
		self.fig = plt.figure()
		self.ax = self.fig.add_subplot(111, projection='3d', facecolor='black')
		self.title = "3D Grid with Numbered Gates (H for help)"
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
		# Plot the nets each with their own ciolor but not gray/yellow . 
		# hex: dark magenta, cadet blue (distinct and not gray/yellow)

		for id_color,net in enumerate(self.nets):
			color = self.net_colors[id_color % len(self.net_colors)]
			for i in range(len(net)-1):
				x1, y1, z1 = net[i]
				x2, y2, z2 = net[i+1]
				if min(z1,z2) <= self.top_visible_layer:
					self.ax.plot([x1, x2], [y1, y2], [z1, z2], color=color, linewidth=3)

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

	def draw_wireframe(self):
		# --- Plot cube contour (wireframe edges) ---
		# 8 corners of the cube
		corners = [(0,0,0), (self.x_dim-1,0,0), (self.x_dim-1,self.y_dim-1,0), (0,self.y_dim-1,0)]
		top_corners = [(x,y,self.z_dim-1) for (x,y,_) in corners]

		for i in range(4):
			# bottom edges
			x1, y1, z1 = corners[i]
			x2, y2, z2 = corners[(i+1)%4]
			self.ax.plot([x1, x2], [y1, y2], [z1, z2], color='white', linewidth=0.5)
			# top edges
			x1, y1, z1 = top_corners[i]
			x2, y2, z2 = top_corners[(i+1)%4]
			self.ax.plot([x1, x2], [y1, y2], [z1, z2], color='white', linewidth=0.5)
			# verticals
			x1, y1, z1 = corners[i]
			x2, y2, z2 = top_corners[i]
			self.ax.plot([x1, x2], [y1, y2], [z1, z2], color='white', linewidth=0.5)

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

if __name__ == "__main__":
    main()