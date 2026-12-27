import sys

def print_grid(grid, title):
    print(f'--- {title} ---')
    for row in grid:
        print(' '.join(row))
    print()

def edit_region(grid, top_left, bottom_right, new_symbol):
    r1, c1 = top_left
    r2, c2 = bottom_right
    for r in range(r1, r2 + 1):
        for c in range(c1, c2 + 1):
            if 0 <= r < len(grid) and 0 <= c < len(grid[0]):
                grid[r][c] = new_symbol
    return grid

def main():
    # Initial scene: 5x5 grid with '.' as empty and 'T' as tree
    scene = [
        ['.', '.', '.', '.', '.'],
        ['.', 'T', 'T', '.', '.'],
        ['.', 'T', 'T', '.', '.'],
        ['.', '.', '.', '.', '.'],
        ['.', '.', '.', '.', '.'],
    ]
    print_grid(scene, 'Original Scene')

    # Define edit: replace a 2x2 region with water 'W'
    edited = edit_region([row[:] for row in scene], (1, 1), (2, 2), 'W')
    print_grid(edited, 'Edited Scene (Training‑Free Edit)')

if __name__ == "__main__":
    main()