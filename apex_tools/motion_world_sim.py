#!/usr/bin/env python3
import argparse

def simulate(pos, vel, acc, dt, steps):
    trajectory = []
    for _ in range(steps):
        # update velocity and position
        vel = (vel[0] + acc[0]*dt, vel[1] + acc[1]*dt)
        pos = (pos[0] + vel[0]*dt, pos[1] + vel[1]*dt)
        trajectory.append(pos)
    return trajectory

def main():
    parser = argparse.ArgumentParser(description="Simple 2D motion world simulator")
    parser.add_argument("--pos", type=float, nargs=2, default=[0.0, 0.0], help="Initial x y position")
    parser.add_argument("--vel", type=float, nargs=2, default=[0.0, 0.0], help="Initial x y velocity")
    parser.add_argument("--acc", type=float, nargs=2, default=[0.0, 0.0], help="Constant x y acceleration")
    parser.add_argument("--dt", type=float, default=0.1, help="Time step size")
    parser.add_argument("--steps", type=int, default=10, help="Number of simulation steps")
    args = parser.parse_args()

    traj = simulate(tuple(args.pos), tuple(args.vel), tuple(args.acc), args.dt, args.steps)
    for i, p in enumerate(traj, 1):
        print(f"Step {i}: x={p[0]:.3f}, y={p[1]:.3f}")

if __name__ == "__main__":
    main()