import math

def siteswap_to_heights(pattern):
    heights = []
    for ch in pattern:
        if ch.isdigit():
            heights.append(int(ch))
        else:
            # A=10, B=11, ... for higher throws
            heights.append(ord(ch.upper()) - ord('A') + 10)
    return heights

def entropy(heights):
    total = len(heights)
    freq = {}
    for h in heights:
        freq[h] = freq.get(h, 0) + 1
    return -sum((c/total) * math.log2(c/total) for c in freq.values())

def main():
    pattern = "3"  # simple cascade
    heights = siteswap_to_heights(pattern)
    avg_height = sum(heights) / len(heights)
    ent = entropy(heights)
    # Number of balls is average throw height (since period = len(pattern))
    balls = round(avg_height)
    print(f"Pattern: {pattern}")
    print(f"Estimated number of balls: {balls}")
    print(f"Average throw height: {avg_height:.2f}")
    print(f"Shannon entropy of throws: {ent:.4f} bits")

if __name__ == "__main__":
    main()