import math, json, sys

def generate_gait(step_count=20, amplitude=0.5, frequency=1.0):
    gait = []
    for i in range(step_count):
        t = i / step_count * 2 * math.pi
        x = t
        y = amplitude * math.sin(frequency * t)
        gait.append((round(x, 3), round(y, 3)))
    return gait

if __name__ == "__main__":
    gait = generate_gait()
    print(json.dumps(gait))