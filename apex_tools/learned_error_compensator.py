import math, random

def apply_gate(state, gate):
    # state: list of 4 complex numbers, gate: 4x4 matrix (list of lists)
    new_state = [0j, 0j, 0j, 0j]
    for i in range(4):
        acc = 0j
        for j in range(4):
            acc += gate[i][j] * state[j]
        new_state[i] = acc
    return new_state

def fidelity(state1, state2):
    # |<ψ1|ψ2>|^2
    inner = sum((a.conjugate() * b) for a, b in zip(state1, state2))
    return abs(inner) ** 2

def rotation_x(theta):
    c = math.cos(theta/2)
    s = -1j * math.sin(theta/2)
    return [[c, s, 0, 0],
            [s, c, 0, 0],
            [0, 0, c, s],
            [0, 0, s, c]]

def identity():
    return [[1 if i==j else 0 for j in range(4)] for i in range(4)]

# Ideal circuit: apply Rx(pi/2) on first qubit
ideal_gate = rotation_x(math.pi/2)
ideal_state = apply_gate([1+0j,0j,0j,0j], ideal_gate)

# Noisy gate: over‑rotate by 5% error
error = 0.05 * math.pi/2
noisy_gate = rotation_x(math.pi/2 + error)
noisy_state = apply_gate([1+0j,0j,0j,0j], noisy_gate)

# Learned compensator (pre‑computed inverse of the error rotation)
compensator = rotation_x(-error)
corrected_state = apply_gate(noisy_state, compensator)

print("Fidelity without correction : {:.4f}".format(fidelity(ideal_state, noisy_state)))
print("Fidelity with correction    : {:.4f}".format(fidelity(ideal_state, corrected_state)))