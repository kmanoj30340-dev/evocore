import random, math, collections

def quantum_tunnel_activation(x, barrier=1.0, temperature=0.1):
    """Return 1 with tunneling probability if x < barrier, else 1."""
    if x >= barrier:
        return 1.0
    prob = math.exp(-(barrier - x) / temperature)
    return 1.0 if random.random() < prob else 0.0

def main():
    N = 10000
    # generate inputs uniformly in a range covering below and above the barrier
    inputs = [random.uniform(-2, 2) for _ in range(N)]
    outputs = [quantum_tunnel_activation(x) for x in inputs]
    mean_out = sum(outputs) / N
    hist = collections.Counter(int(o) for o in outputs)
    print(f"Mean activation: {mean_out:.4f}")
    print(f"Histogram (0s, 1s): {hist}")

if __name__ == "__main__":
    main()