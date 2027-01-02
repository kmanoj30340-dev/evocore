import random

def generate_frame(width=10, height=5):
    return [''.join(random.choice(' .#') for _ in range(width)) for _ in range(height)]

def dream_next(frames):
    # toy rule: if two previous frames have same pixel -> '.' else '#'
    if len(frames) < 2:
        return generate_frame()
    prev, cur = frames[-2], frames[-1]
    new = []
    for y in range(len(cur)):
        line = ''
        for x in range(len(cur[0])):
            line += '.' if prev[y][x] == cur[y][x] else '#'
        new.append(line)
    return new

def main():
    frames = []
    for i in range(5):
        if i < 2:
            frame = generate_frame()
        else:
            frame = dream_next(frames)
        frames.append(frame)
        print(f'Frame {i+1}:')
        for line in frame:
            print(line)
        print()

if __name__ == '__main__':
    main()