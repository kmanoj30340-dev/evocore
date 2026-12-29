import random, string

TARGET = "print('Hello, EvoCore!')"
POP_SIZE = 5
MUT_RATE = 0.2
GENS = 10

def random_code():
    length = random.randint(10, len(TARGET) + 5)
    return ''.join(random.choice(string.printable) for _ in range(length))

def fitness(code):
    # +1 for each matching character, penalty for length mismatch
    return sum(1 for a, b in zip(code, TARGET) if a == b) - abs(len(code) - len(TARGET))

def mutate(code):
    code = list(code)
    for i in range(len(code)):
        if random.random() < MUT_RATE:
            code[i] = random.choice(string.printable)
    # occasional insertion
    if random.random() < MUT_RATE:
        code.insert(random.randrange(len(code) + 1), random.choice(string.printable))
    # occasional deletion
    if random.random() < MUT_RATE and len(code) > 0:
        del code[random.randrange(len(code))]
    return ''.join(code)

def main():
    pop = [random_code() for _ in range(POP_SIZE)]
    for gen in range(1, GENS + 1):
        pop.sort(key=fitness, reverse=True)
        best = pop[0]
        print(f"Gen {gen}: best fitness {fitness(best)} code: {best!r}")
        if best == TARGET:
            print("Target reached!")
            break
        # elitism: keep top 2
        next_pop = pop[:2]
        while len(next_pop) < POP_SIZE:
            parent = random.choice(pop[:3])
            child = mutate(parent)
            next_pop.append(child)
        pop = next_pop

if __name__ == "__main__":
    main()