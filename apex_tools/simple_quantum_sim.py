import math

def mat_mul(A, B):
    """Multiply two 2x2 matrices of complex numbers."""
    return [[sum(A[i][k] * B[k][j] for k in range(2)) for j in range(2)] for i in range(2)]

def apply_gate(state, gate):
    """Apply a 2x2 gate matrix to a 2‑element state vector."""
    return [gate[0][0] * state[0] + gate[0][1] * state[1],
            gate[1][0] * state[0] + gate[1][1] * state[1]]

def probabilities(state):
    return [abs(ampl) ** 2 for ampl in state]

# Define common single‑qubit gates
H = [[1 / math.sqrt(2), 1 / math.sqrt(2)],
     [1 / math.sqrt(2), -1 / math.sqrt(2)]]
X = [[0, 1],
     [1, 0]]
Z = [[1, 0],
     [0, -1]]

# Start in |0> state
state = [1 + 0j, 0 + 0j]

for name, gate in [("H", H), ("X", X), ("Z", Z)]:
    state = apply_gate(state, gate)
    print(f"After {name} gate: state = [{state[0]}, {state[1]}]")

probs = probabilities(state)
print(f"Measurement probabilities -> |0>: {probs[0]:.4f}, |1>: {probs[1]:.4f}")