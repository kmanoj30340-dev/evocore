#!/usr/bin/env python3
import sys

def relativistic_correction(Z, n=1):
    # Fine‑structure constant
    alpha = 1 / 137.035999084
    # Rydberg energy in eV
    Ry = 13.605693122994
    # Simple X2C‑inspired scalar relativistic correction (first‑order)
    return - (Z * alpha) ** 2 / (2 * n ** 2) * Ry

def main():
    if len(sys.argv) == 2:
        try:
            Z = int(sys.argv[1])
        except ValueError:
            print("Atomic number must be an integer.", file=sys.stderr)
            sys.exit(1)
    else:
        # Default to hydrogen if no argument is provided
        Z = 1
    correction = relativistic_correction(Z)
    print(f"Relativistic energy correction for Z={Z}, n=1: {correction:.6f} eV")
    sys.exit(0)

if __name__ == "__main__":
    main()