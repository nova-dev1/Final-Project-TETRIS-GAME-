# grid.py
# Handles game grid, collision detection, locking pieces, and line clearing

from copy import deepcopy

# Constants
ROWS = 20
COLS = 10

def create_grid():

    return [[None for _ in range(COLS)] for _ in range(ROWS)]

def valid_position(tetromino, grid):

    for x, y in tetromino.get_cells():
        if x < 0 or x >= COLS or y < 0 or y >= ROWS:
            return False  # Out of bounds
        if grid[y][x] is not None:
            return False  # Collision with existing block
    return True

def lock_piece(tetromino, grid):
    for x, y in tetromino.get_cells():
        if 0 <= y < ROWS and 0 <= x < COLS:
            grid[y][x] = tetromino.color

def clear_full_rows(grid):
    cleared_rows = 0
    new_grid = []

    for row in grid:
        if None not in row:  
            cleared_rows += 1
        else:
            new_grid.append(row)

    # Add empty rows at the top for each cleared row
    for _ in range(cleared_rows):
        new_grid.insert(0, [None for _ in range(COLS)])

    # Copy new_grid back into grid
    for r in range(ROWS):
        grid[r] = new_grid[r]

    return cleared_rows

def draw_grid(surface, grid, cell_size):

    import pygame
    for r in range(ROWS):
        for c in range(COLS):
            color = grid[r][c]
            rect = pygame.Rect(c*cell_size, r*cell_size, cell_size, cell_size)
            if color:
                pygame.draw.rect(surface, color, rect)
            pygame.draw.rect(surface, (50,50,50), rect, 1)  # grid lines

def print_grid(grid):

    for row in grid:
        print("".join(["X" if cell else "." for cell in row]))