import random
import sys

# Grid size
SIZE = 5
# Goal position
GOAL = (SIZE - 1, SIZE - 1)
# Possible actions and their default key labels
ACTIONS = {
    'up': (-1, 0),
    'down': (1, 0),
    'left': (0, -1),
    'right': (0, 1)
}
# Initialize Q‑table: state -> action -> value
Q = {}

def state_key(pos):
    return f"{pos[0]},{pos[1]}"

for i in range(SIZE):
    for j in range(SIZE):
        Q[state_key((i, j))] = {a: 0.0 for a in ACTIONS}

# Hyper‑parameters
alpha = 0.5   # learning rate
gamma = 0.9   # discount factor
epsilon = 0.3 # exploration rate
episodes = 500

def step(pos, action):
    di, dj = ACTIONS[action]
    ni, nj = pos[0] + di, pos[1] + dj
    # keep inside grid
    ni = max(0, min(SIZE - 1, ni))
    nj = max(0, min(SIZE - 1, nj))
    new_pos = (ni, nj)
    reward = 1 if new_pos == GOAL else -0.1
    return new_pos, reward

for ep in range(episodes):
    pos = (0, 0)
    while pos != GOAL:
        s = state_key(pos)
        # ε‑greedy action selection
        if random.random() < epsilon:
            action = random.choice(list(ACTIONS))
        else:
            # choose best Q value
            max_q = max(Q[s].values())
            best_actions = [a for a, q in Q[s].items() if q == max_q]
            action = random.choice(best_actions)
        next_pos, reward = step(pos, action)
        s_next = state_key(next_pos)
        # Q‑learning update
        best_next = max(Q[s_next].values())
        Q[s][action] += alpha * (reward + gamma * best_next - Q[s][action])
        pos = next_pos

# Derive learned policy
policy = {}
for i in range(SIZE):
    for j in range(SIZE):
        s = state_key((i, j))
        best_action = max(Q[s], key=Q[s].get)
        policy[(i, j)] = best_action

print('Learned keybinding policy (grid position -> action):')
for i in range(SIZE):
    row = []
    for j in range(SIZE):
        if (i, j) == GOAL:
            row.append('G')
        else:
            row.append(policy[(i, j)][0].upper())  # first letter of action
    print(' '.join(row))