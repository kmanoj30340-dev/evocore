#!/usr/bin/env python3
"""
Simple DSL to QASM converter.
Supported commands:
  qubit N          # declare N qubits
  H q              # Hadamard on qubit q
  X q
  Y q
  Z q
  RX q angle
  CNOT control target
"""

def main():
    dsl = """
qubit 2
H 0
RX 1 0.5
CNOT 0 1
"""
    lines = [l.strip() for l in dsl.strip().splitlines() if l.strip()]
    qasm = ["OPENQASM 2.0;", "include \"qelib1.inc\";"]
    num_qubits = 0
    for line in lines:
        parts = line.split()
        cmd = parts[0].lower()
        if cmd == "qubit":
            num_qubits = int(parts[1])
            qasm.append(f"qreg q[{num_qubits}];")
        elif cmd == "h":
            qasm.append(f"h q[{parts[1]}];")
        elif cmd == "x":
            qasm.append(f"x q[{parts[1]}];")
        elif cmd == "y":
            qasm.append(f"y q[{parts[1]}];")
        elif cmd == "z":
            qasm.append(f"z q[{parts[1]}];")
        elif cmd == "rx":
            theta = parts[2]
            qasm.append(f"rx({theta}) q[{parts[1]}];")
        elif cmd == "cnot":
            qasm.append(f"cx q[{parts[1]}], q[{parts[2]}];")
        else:
            # Unknown command – ignore
            pass
    print("\n".join(qasm))

if __name__ == "__main__":
    main()