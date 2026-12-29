#!/usr/bin/env python3
import random

def encode(bits):
    # 3‑bit repetition code for each logical bit
    return [b for bit in bits for b in (bit,)*3]

def introduce_error(encoded, prob=0.1):
    corrupted = encoded[:]
    for i in range(len(corrupted)):
        if random.random() < prob:
            corrupted[i] ^= 1  # flip bit
    return corrupted

def decode(corrupted):
    decoded = []
    for i in range(0, len(corrupted), 3):
        trio = corrupted[i:i+3]
        decoded.append(1 if sum(trio) >= 2 else 0)
    return decoded

def main():
    original = [random.randint(0, 1) for _ in range(5)]
    encoded = encode(original)
    corrupted = introduce_error(encoded, prob=0.2)
    corrected = decode(corrupted)
    print(f"Original bits : {original}")
    print(f"Encoded bits  : {encoded}")
    print(f"Corrupted bits: {corrupted}")
    print(f"Corrected bits: {corrected}")

if __name__ == "__main__":
    main()