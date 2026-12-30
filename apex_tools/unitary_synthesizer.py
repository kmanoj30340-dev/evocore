import math

# Simple matrix utilities using nested lists
def mat_mul(A, B):
    n, m, p = len(A), len(A[0]), len(B[0])
    return [[sum(A[i][k] * B[k][j] for k in range(m)) for j in range(p)] for i in range(n)]

def kron(A, B):
    # Tensor product of A (a x b) and B (c x d) => (a*c x b*d)
    rows = []
    for a_row in A:
        for b_row in B:
            rows.append([a_elem * b_elem for a_elem in a_row for b_elem in b_row])
    return rows

def pretty_print(M):
    for row in M:
        print('[' + ', '.join(f"{c.real:.2f}{'+' if c.imag>=0 else '-'}{abs(c.imag):.2f}j" for c in row) + ']')

# Basic single‑qubit gates (2x2)
SQRT2_INV = 1 / math.sqrt(2)
I  = [[1, 0], [0, 1]]
X  = [[0, 1], [1, 0]]
Z  = [[1, 0], [0, -1]]
H  = [[SQRT2_INV, SQRT2_INV], [SQRT2_INV, -SQRT2_INV]]

# 2‑qubit CNOT (control=0, target=1)
CNOT = [
    [1, 0, 0, 0],
    [0, 1, 0, 0],
    [0, 0, 0, 1],
    [0, 0, 1, 0]
]

# Build Bell‑state circuit: (H on q0) -> CNOT
U_h = kron(H, I)          # Apply H on first qubit
U = mat_mul(CNOT, U_h)    # Full unitary

print('Resulting 4x4 unitary for Bell‑state preparation:')
pretty_print(U)