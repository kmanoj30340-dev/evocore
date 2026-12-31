import random, math, itertools, sys

def simulate_photons(num_events=1000, radius=1.0):
    """Generate random photon detection angles (0‑2π) from a uniform circular source."""
    angles = []
    for _ in range(num_events):
        # pick a random point inside the circle
        r = radius * math.sqrt(random.random())
        phi = random.random() * 2 * math.pi
        # direction of emitted photon (far‑field) is approximated by the azimuthal angle of the point
        angles.append(phi)
    return angles

def compute_g2(angles, bin_width=0.05):
    """Compute second‑order correlation g²(θ) as histogram of angular separations.
    Returns list of (theta_center, g2) tuples.
    """
    n = len(angles)
    pair_counts = {}
    total_pairs = n * (n - 1) / 2
    for a, b in itertools.combinations(angles, 2):
        dtheta = abs(a - b)
        dtheta = min(dtheta, 2 * math.pi - dtheta)  # wrap around
        bin_idx = int(dtheta / bin_width)
        pair_counts[bin_idx] = pair_counts.get(bin_idx, 0) + 1
    results = []
    max_bin = int(math.pi / bin_width)  # symmetry up to π
    expected_per_bin = total_pairs * bin_width / math.pi
    for i in range(max_bin + 1):
        theta = (i + 0.5) * bin_width
        observed = pair_counts.get(i, 0)
        g2 = observed / expected_per_bin if expected_per_bin else 0
        results.append((theta, g2))
    return results

def main():
    # Use a modest number of events to keep runtime short
    num_events = 3000
    angles = simulate_photons(num_events)
    g2_data = compute_g2(angles)
    print("θ (rad)\t g²(θ)")
    for theta, g2 in g2_data:
        if theta > 1.0:
            break
        print(f"{theta:.3f}\t{g2:.3f}")

if __name__ == "__main__":
    main()