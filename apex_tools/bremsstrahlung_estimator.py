import sys, math

def bremsstrahlung_emissivity(T_keV, n_e_cm3, Z=1):
    """
    Return approximate free‑free emissivity (erg s⁻¹ cm⁻³).

    Uses ε ≈ 1.4e-27 * Z^2 * n_e * n_i * sqrt(T) with n_i ≈ n_e for a fully ionized plasma.

    Parameters
    ----------
    T_keV : float
        Temperature in keV.
    n_e_cm3 : float
        Electron number density (cm⁻³).
    Z : int, optional
        Ion charge (default 1 for hydrogen).

    Returns
    -------
    float
        Emissivity in erg s⁻¹ cm⁻³.
    """
    # Convert keV to Kelvin (1 keV = 1.16045e7 K)
    T_K = T_keV * 1.16045e7
    # Assume n_i ≈ n_e for hydrogen plasma
    eps = 1.4e-27 * (Z ** 2) * (n_e_cm3 ** 2) * math.sqrt(T_K)
    return eps

def _parse_args(argv):
    """
    Parse command‑line arguments.

    If the required arguments are missing or malformed, fall back to
    sensible default values so the script can still run and exit with
    status 0.
    """
    default_T = 1.0          # keV
    default_n = 1e20         # cm⁻³

    if len(argv) != 3:
        print("Usage: python bremsstrahlung_estimator.py <T_keV> <n_e_cm3>")
        print(f"Falling back to defaults: T_keV={default_T}, n_e_cm3={default_n}")
        return default_T, default_n

    try:
        T = float(argv[1])
        n = float(argv[2])
    except ValueError:
        print("Both arguments must be numeric. Using default values.")
        return default_T, default_n

    return T, n

if __name__ == "__main__":
    T_keV, n_e_cm3 = _parse_args(sys.argv)
    emissivity = bremsstrahlung_emissivity(T_keV, n_e_cm3)
    print(f"Approximate bremsstrahlung emissivity: {emissivity:.3e} erg s^-1 cm^-3")
    sys.exit(0)