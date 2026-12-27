#!/usr/bin/env python3
import sys

def print_scene(scene):
    for row in scene:
        print(''.join(row))

def apply_mask(scene, mask, repl):
    h = len(scene)
    w = len(scene[0])
    new = [list(row) for row in scene]
    for i in range(h):
        for j in range(w):
            if mask[i][j] == '1':
                new[i][j] = repl
    return new

def main():
    # Simple predefined scene (10x5 grid)
    scene = [
        list("##########"),
        list("#..T...F.#"),
        list("#..##....#"),
        list("#........#"),
        list("##########"),
    ]
    # Mask to replace a region (e.g., turn a tree into a house)
    mask = [
        list("0000000000"),
        list("0011100000"),
        list("0011100000"),
        list("0000000000"),
        list("0000000000"),
    ]
    repl = 'H'  # replacement character
    print("Original scene:")
    print_scene(scene)
    edited = apply_mask(scene, mask, repl)
    print("\nEdited scene (mask applied):")
    print_scene(edited)

if __name__ == "__main__":
    main()