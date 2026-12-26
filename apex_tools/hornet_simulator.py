import random

def simulate_hornet(hops=5):
    # base latency per hop in ms (random for demo)
    base_lat = [random.randint(5, 15) for _ in range(hops)]
    # encryption overhead per layer in bytes
    enc_overhead = 16  # bytes per layer
    payload = 1024  # initial payload size in bytes
    total_latency = sum(base_lat)
    total_overhead = enc_overhead * hops
    final_size = payload + total_overhead
    path = [f"Node{i+1}" for i in range(hops)]
    print("Path:", " -> ".join(path))
    print("Per‑hop latencies (ms):", base_lat)
    print("Total latency (ms):", total_latency)
    print("Payload size after encryption (bytes):", final_size)

if __name__ == "__main__":
    simulate_hornet()