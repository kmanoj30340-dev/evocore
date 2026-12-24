import math

def qt_activation(x, alpha=0.5, eps=1e-6):
    """Quantum tunneling inspired activation.
    f(x) = x * exp(-alpha / (x^2 + eps))
    """
    return x * math.exp(-alpha / (x * x + eps))

def main():
    xs = [i / 10 for i in range(-50, 51)]  # -5.0 to 5.0 step 0.1
    print("x\tqt_activation(x)")
    for x in xs:
        print(f"{x:.2f}\t{qt_activation(x):.6f}")

if __name__ == "__main__":
    main()