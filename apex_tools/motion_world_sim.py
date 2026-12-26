import math
import random
import sys

# Simple 2D robot state
class Robot:
    def __init__(self, x=0.0, y=0.0, theta=0.0):
        self.x = x
        self.y = y
        self.theta = theta  # radians

    def step(self, v, w, dt=0.1):
        """Update pose using unicycle model: v=linear vel, w=angular vel"""
        self.x += v * math.cos(self.theta) * dt
        self.y += v * math.sin(self.theta) * dt
        self.theta = (self.theta + w * dt) % (2 * math.pi)

    def __repr__(self):
        return f"(x={self.x:.2f}, y={self.y:.2f}, θ={math.degrees(self.theta):.1f}°)"

def random_action():
    # Linear velocity between 0 and 1 m/s, angular velocity between -pi/4 and pi/4 rad/s
    v = random.uniform(0.0, 1.0)
    w = random.uniform(-math.pi/4, math.pi/4)
    return v, w

def simulate(steps=50):
    robot = Robot()
    traj = []
    for i in range(steps):
        v, w = random_action()
        robot.step(v, w)
        traj.append((i, robot.x, robot.y, robot.theta))
    return traj

def main():
    steps = 30
    if len(sys.argv) > 1:
        try:
            steps = int(sys.argv[1])
        except ValueError:
            pass
    traj = simulate(steps)
    print("Step\tX\tY\tTheta(deg)")
    for step, x, y, th in traj:
        print(f"{step}\t{x:.2f}\t{y:.2f}\t{math.degrees(th):.1f}")

if __name__ == "__main__":
    main()