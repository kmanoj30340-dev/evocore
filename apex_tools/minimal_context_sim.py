import random, sys

responses = {
    0: ["Hello!", "Hi there.", "Greetings!"],
    1: ["Sure, here's info.", "Okay, noted.", "Got it."],
    2: ["Interesting point.", "I see what you mean.", "That's insightful."],
    3: ["Let's dive deeper.", "Consider this angle.", "Further analysis follows."]
}

def simulate(context: str) -> str:
    token_count = len(context.split())
    bucket = min(token_count, max(responses.keys()))
    # deterministic seed per context
    random.seed(hash(context) & 0xffffffff)
    return random.choice(responses[bucket])

if __name__ == "__main__":
    ctx = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else ""
    print(f"Context: '{ctx}'")
    print("LLM reply:", simulate(ctx))