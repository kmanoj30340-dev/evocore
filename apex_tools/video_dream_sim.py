import sys

def render_grid(pos, goal, size=5):
    rows = []
    for r in range(size):
        row = []
        for c in range(size):
            if (r, c) == pos:
                row.append('A')  # Agent
            elif (r, c) == goal:
                row.append('G')  # Goal
            else:
                row.append('.')
        rows.append(''.join(row))
    return '\n'.join(rows)

def next_step(pos, goal):
    pr, pc = pos
    gr, gc = goal
    # Move one step in Manhattan direction towards goal
    if pr < gr:
        pr += 1
    elif pr > gr:
        pr -= 1
    elif pc < gc:
        pc += 1
    elif pc > gc:
        pc -= 1
    return (pr, pc)

def main():
    size = 5
    start = (0, 0)
    goal = (size - 1, size - 1)
    print('Initial Frame:')
    print(render_grid(start, goal, size))
    dreamed = next_step(start, goal)
    print('\nDreamed Next Frame:')
    print(render_grid(dreamed, goal, size))

if __name__ == '__main__':
    main()