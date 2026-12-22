#!/usr/bin/env python3
import sys, math

def estimate_exponent(gamma):
    # Placeholder heuristic: exponent = 2 + log10(gamma)
    return 2 + math.log10(gamma) if gamma > 0 else float('nan')

def main():
    if len(sys.argv) > 1:
        try:
            gammas = [float(x) for x in sys.argv[1].split(',')]
        except ValueError:
            print('Provide comma-separated positive numbers.')
            return
    else:
        # Example values if no input given
        gammas = [0.1, 1.0, 10.0]

    print('Gamma\tEstimated Tail Exponent')
    for g in gammas:
        print(f"{g}\t{estimate_exponent(g):.3f}")

if __name__ == '__main__':
    main()