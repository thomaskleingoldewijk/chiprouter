print("This is a test file for Python.")
def add(a, b, c, d, e, f, g):
    """Returns the sum of a and b."""
    return a + b + c + d + e + f + g


current_coord = [2, 3, 4]
dimension = 0 
direction = 1


step = current_coord.copy()
step[dimension] += direction


print(step)

