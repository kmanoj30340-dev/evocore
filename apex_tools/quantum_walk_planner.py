import random

def quantum_walk(grid, start, goal, steps=1000):
    x, y = start
    for _ in range(steps):
        moves = [(x+1, y), (x-1, y), (x, y+1), (x, y-1)]
        moves = [(mx, my) for mx, my in moves if 0 <= mx < grid[0] and 0 <= my < grid[1]]
        probs = []
        for mx, my in moves:
            dist = abs(mx - goal[0]) + abs(my - goal[1])
            probs.append(1 / (dist + 1))
        total = sum(probs)
        probs = [p / total for p in probs]
        r = random.random()
        cum = 0
        for (mx, my), p in zip(moves, probs):
            cum += p
            if r <= cum:
                x, y = mx, my
                break
        if (x, y) == goal:
            return True
    return False

def main():
    grid = (10, 10)
    start = (0, 0)
    goal = (9, 9)
    success = quantum_walk(grid, start, goal)
    print("Reached goal:", success)

if __name__ == "__main__":
    main()