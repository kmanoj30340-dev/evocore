import random
import time

def simulate_dream(num_steps=10):
    actions = [
        "move_forward",
        "turn_left",
        "turn_right",
        "pick_object",
        "place_object",
        "idle"
    ]
    print("--- Video‑Only Dreaming Simulation Start ---")
    for step in range(1, num_steps + 1):
        # Fake a dreamed frame ID
        frame_id = f"frame_{step:03d}"
        # Randomly pick an action for this imagined frame
        action = random.choice(actions)
        # Fake a simple reward estimate (higher for purposeful actions)
        reward = 1 if action != "idle" else 0
        print(f"Step {step:02d}: {frame_id} | imagined action -> {action} | reward_estimate = {reward}")
        time.sleep(0.2)  # simulate thinking time
    print("--- Simulation End ---")

if __name__ == "__main__":
    simulate_dream()