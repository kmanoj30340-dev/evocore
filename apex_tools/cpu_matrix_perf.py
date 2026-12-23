import time, random, sys

def mul(A, B):
    n = len(A)
    m = len(B[0])
    p = len(B)
    C = [[0]*m for _ in range(n)]
    for i in range(n):
        for k in range(p):
            aik = A[i][k]
            for j in range(m):
                C[i][j] += aik * B[k][j]
    return C

def random_matrix(r, c):
    return [[random.random() for _ in range(c)] for _ in range(r)]

def main():
    size = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    A = random_matrix(size, size)
    B = random_matrix(size, size)
    start = time.time()
    mul(A, B)
    elapsed = time.time() - start
    print(f"Size: {size}x{size}, time: {elapsed:.3f}s")

if __name__ == "__main__":
    main()