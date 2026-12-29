import random, collections

def deterministic_tool():
    return "fixed_result"

def probabilistic_tool():
    return random.choice(["A", "B", "C"])

def run_simulation(iterations=10000):
    results = collections.Counter()
    for _ in range(iterations):
        results[deterministic_tool()] += 1
        results[probabilistic_tool()] += 1
    return results

if __name__ == "__main__":
    stats = run_simulation()
    total = sum(stats.values())
    print(f"Tool call distribution after {total} calls:")
    for outcome, count in stats.items():
        print(f"{outcome}: {count} ({count/total:.2%})")