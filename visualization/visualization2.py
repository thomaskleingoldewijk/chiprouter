import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import itertools

def main():

	# grid dimensions (gridsizes 7x7, 18x13 and 18x17)
	dimensions = (7,7,8)

	# Directory: gate_number → (x, y) coordinate
	gatedict = {0: (1, 2, 0),1: (2, 3, 0),2: (0, 0, 0),3: (3, 1, 0)}

	# custom light blue edges between gate nodes (by number)
	networks = [[(0,1,1),(0,1,2),(1,1,2),(1,2,2),(1,3,2),(1,4,2)],[(0,2,0),(0,3,0),(0,4,0),(0,5,0),(1,5,0),(1,6,0)]]
	
	myPlot = ShowChip(dimensions, gatedict, networks)
	myPlot.plotchip(dimensions, gatedict, networks)

	return

class ShowChip: 
	''' This function visualizes a 3D grid, showing the position of gates and nets'''
	
	def __init__(self, grid_dimensions, gate_dict, networks):
		'''
        Initializes a Visualization instance.
		grid_dimensions	tuple 	(x,y,z)							number of nodes in the dimensions
		gate_dict				directory {Nr : (x,y,z), ... }	directory showing position of gates in base layer (3D)
		networks    			[[coordinates of net]...] 		List of nets, containing for each a list of 3D coordinates'''

		self.grid_dimensions = grid_dimensions 
		self.gate_dict  = gate_dict 
		self.networks = networks

	def plotchip(self, grid_dimensions, gate_dict, networks):
		# Grid dimensions with equal representation of length in all dimensions
		x_dim, y_dim, z_dim = grid_dimensions
		maxdim = max(x_dim, y_dim, z_dim)

		# Constructs all 3D grid points using itertools
		points = list(itertools.product(range(x_dim), range(y_dim), range(z_dim)))

		# Start plotting with equal distances between x, y and z (example gridsizes 7x7, 18x13 and 18x17)
		fig = plt.figure()
		ax = fig.add_subplot(111, projection='3d', facecolor='black')
		ax.set_box_aspect([1, 1, 1])  
		fig.patch.set_facecolor('black')
		ax.set_facecolor('black')

		# Plot all grid points: *points creates individual tuples, that are packed and transposed to create 3 lists xs,ys,zs to plot.
		xs, ys, zs = zip(*points)
		ax.scatter(xs, ys, zs, color='gray', s=10)
		ax.scatter(xs, ys, 0, color='yellow', s=5)

		# Plot grid edges
		for x, y, z in points:
			for delta_x, delta_y, delta_z in [(1,0,0), (0,1,0), (0,0,1)]:
				nx, ny, nz = x+delta_x, y+delta_y, z+delta_z
				if (nx, ny, nz) in points:
					ax.plot([x, nx], [y, ny], [z, nz], color='gray', linewidth=0.5)

		# Plot yellow gate nodes and label with gate number
		for node_id, (x, y, z) in gate_dict.items():
			ax.scatter(x, y, z, color='yellow', s=60)
			ax.text(x, y, z, f"{node_id}", color='white', fontsize=8)

		# Plot the networks 
		for net in networks:
			for i in range(len(net)-1):
				x1, y1, z1 = net[i]
				x2, y2, z2 = net[i+1]
				ax.plot([x1, x2], [y1, y2], [z1, z2], color='blue', linewidth=2)

		# Axis ticks, labels, limits
		ax.set_xticks(range(x_dim))
		ax.set_yticks(range(y_dim))
		ax.set_zticks(range(z_dim))
		ax.set_xlabel('X', color='white')
		ax.set_ylabel('Y', color='white')
		ax.set_zlabel('Z', color='white')
		ax.tick_params(colors='white')

		ax.set_xlim([0, maxdim - 1])
		ax.set_ylim([0, maxdim - 1])
		ax.set_zlim([0, maxdim - 1])

		# Clean look
		ax.xaxis.pane.set_visible(False)
		ax.yaxis.pane.set_visible(False)
		ax.zaxis.pane.set_visible(False)
		ax.grid(False)

		plt.title("3D Grid with Numbered Gates (Base Layer)", color='white')
		plt.tight_layout()
		plt.show()

		return


if __name__ == "__main__":
    main()