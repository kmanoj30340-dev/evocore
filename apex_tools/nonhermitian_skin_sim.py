#!/usr/bin/env python3
import cmath

def eigenvalues(t1, t2, onsite=0+0j):
    """Return the two eigenvalues of a 2x2 Hamiltonian
    H = [[onsite, t1], [t2, onsite]]
    where t1 (right hop) and t2 (left hop) can be complex.
    """
    a = onsite
    b = t1
    c = t2
    # Characteristic equation: λ^2 - 2*a*λ + (a*a - b*c) = 0
    # Discriminant simplifies to 4*b*c
    disc = 4 * b * c
    sqrt_disc = cmath.sqrt(disc)
    lam1 = a + sqrt_disc / 2
    lam2 = a - sqrt_disc / 2
    return lam1, lam2

def main():
    # Example parameters illustrating non‑Hermitian skin effect
    t1 = 1.0            # right‑direction hopping (real)
    t2 = 0.5 + 0.2j     # left‑direction hopping (complex -> non‑Hermitian)
    onsite = 0.0        # no defect on the sites
    ev1, ev2 = eigenvalues(t1, t2, onsite)
    print("Hamiltonian parameters:")
    print(f"  t1 (→) = {t1}")
    print(f"  t2 (←) = {t2}")
    print(f"  onsite potential = {onsite}\n")
    print("Eigenvalues (showing skin effect):")
    print(f"  λ1 = {ev1}")
    print(f"  λ2 = {ev2}")

if __name__ == "__main__":
    main()