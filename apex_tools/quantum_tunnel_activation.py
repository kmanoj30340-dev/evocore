import math, random, sys

def tunnel_activation(x, barrier=1.0, mass=1.0, V=1.0, hbar=1.0):
    # If the input energy x exceeds the barrier height V, probability = 1 (full transmission)
    if x >= V:
        return 1.0
    # Compute tunneling probability using the exponential decay formula
    exponent = -2 * barrier * math.sqrt(2 * mass * (V - x)) / hbar
    return math.exp(exponent)

def main():
    random.seed(0)
    inputs = [random.uniform(-1.0, 2.0) for _ in range(10)]
    print('Input\tActivation')
    for x in inputs:
        y = tunnel_activation(x)
        print(f"{x:.3f}\t{y:.5f}")

if __name__ == "__main__":
    main()