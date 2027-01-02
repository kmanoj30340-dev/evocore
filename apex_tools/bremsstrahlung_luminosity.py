import math
import json
import sys

def bremsstrahlung_power(T, n_e, n_i, Z, radius):
    """Calculate total bremsstrahlung luminosity (erg/s) for a uniform sphere.

    Parameters
    ----------
    T : float
        Temperature in Kelvin.
    n_e : float
        Electron number density (cm⁻³).
    n_i : float
        Ion number density (cm⁻³).
    Z : int
        Ion charge number.
    radius : float
        Radius in cm.

    Returns
    -------
    float
        Total power in erg s⁻¹.
    """
    # Non‑relativistic free‑free emissivity (per volume) from Rybicki & Lightman
    epsilon = 1.4e-27 * (Z ** 2) * n_e * n_i * math.sqrt(T)  # erg cm⁻³ s⁻¹
    volume = (4.0 / 3.0) * math.pi * radius ** 3
    return epsilon * volume

def parse_args(argv):
    """Parse command‑line arguments, falling back to sensible defaults."""
    defaults = {
        "T": 1e7,               # Kelvin
        "n_e": 1e14,            # cm⁻³
        "n_i": 1e14,            # cm⁻³
        "Z": 1,                 # dimensionless
        "radius": 1e9           # cm
    }

    if len(argv) == 6:
        try:
            return {
                "T": float(argv[1]),
                "n_e": float(argv[2]),
                "n_i": float(argv[3]),
                "Z": int(argv[4]),
                "radius": float(argv[5])
            }
        except (ValueError, TypeError):
            # If conversion fails, fall back to defaults
            pass

    # Either wrong number of arguments or conversion error → use defaults
    return defaults

if __name__ == "__main__":
    params = parse_args(sys.argv)
    power = bremsstrahlung_power(
        params["T"],
        params["n_e"],
        params["n_i"],
        params["Z"],
        params["radius"]
    )
    result = {
        "temperature_K": params["T"],
        "electron_density_cm3": params["n_e"],
        "ion_density_cm3": params["n_i"],
        "ion_charge": params["Z"],
        "radius_cm": params["radius"],
        "bremsstrahlung_luminosity_erg_s": power
    }
    print(json.dumps(result, indent=2))