import math, sys

def bremsstrahlung_spectrum(E_e, Z, E_min=0.1, E_max=None, steps=10):
    if E_max is None:
        E_max = E_e
    dE = (E_max - E_min) / steps
    print(f"Bremsstrahlung spectrum for electron KE={E_e} MeV, Z={Z}")
    print("E_photon (MeV)\tIntensity (arb)")
    for i in range(steps + 1):
        E = E_min + i * dE
        if E <= 0:
            continue
        intensity = Z**2 * (1 / E) * math.log(2 * E_e / E)
        print(f"{E:.3f}\t{intensity:.3e}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python bremsstrahlung_spectrum.py <electron_MeV> <Z>")
    else:
        E = float(sys.argv[1])
        Z = int(sys.argv[2])
        bremsstrahlung_spectrum(E, Z)