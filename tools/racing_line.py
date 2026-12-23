"""Compute a racing line for tools/driver.py from a memory dump (PS2_DUMP) taken during a race on that course.

The line stays between the two road edges the game stores and bends as little as possible. Each output row holds
x, z and the speed in metres per frame that the given grip, acceleration and braking allow there.
The rows are course data: keep them under local/. Addresses are those of SLPM-65268 version 1.01."""
import argparse
import math
from pathlib import Path
import struct

import numpy as np

COURSE = 0x2D7ECC


def road(memory):
    word = lambda a: struct.unpack_from("<I", memory, a)[0]
    half = lambda a: struct.unpack_from("<h", memory, a)[0]
    course = word(COURSE)
    count = half(course + 0x34 + 0x14)
    paths = [np.frombuffer(memory, "<f4", count * 3, word(course + 0x34 + 4 * i)).reshape(-1, 3)[:, [0, 2]].astype(float)
             for i in range(3)]
    if memory[course + 0x1D6]:
        paths = [p[::-1] for p in paths]
    return paths, half(course + 0x1A8), half(course + 0x1AA), bool(memory[course + 0x34 + 0x16])


def line(centre, edges, margin, step, rounds=60):
    """Offsets across the road that minimise the change of direction, by an active-set solve in one go."""
    index = np.arange(0, len(centre), step)
    across = edges[1][index] - edges[0][index]
    width = np.linalg.norm(across, axis=1)
    across /= width[:, None]
    base = (edges[0][index] + edges[1][index]) / 2
    room = np.maximum(width / 2 - margin, 0.2)
    n = len(index)
    second = np.zeros((n - 2, n))
    rows = np.arange(n - 2)
    second[rows, rows], second[rows, rows + 1], second[rows, rows + 2] = 1, -2, 1
    ax, az = second * across[:, 0], second * across[:, 1]
    matrix = ax.T @ ax + az.T @ az + 1e-7 * np.eye(n)
    right = -(ax.T @ (second @ base[:, 0]) + az.T @ (second @ base[:, 1]))
    offset, fixed = np.zeros(n), np.zeros(n, int)
    for _ in range(rounds):
        free = fixed == 0
        offset = np.where(fixed > 0, room, np.where(fixed < 0, -room, 0.0))
        offset[free] = np.linalg.solve(matrix[np.ix_(free, free)], right[free] - matrix[np.ix_(free, ~free)] @ offset[~free])
        gradient = matrix @ offset - right
        new = np.where(offset > room, 1, np.where(offset < -room, -1, fixed))
        new = np.where((fixed > 0) & (gradient > 0) | (fixed < 0) & (gradient < 0), 0, new)
        if (new == fixed).all():
            break
        fixed = new
    offset = np.clip(offset, -room, room)
    return base + across * offset[:, None]


def speeds(points, grip, gain, brake, top):
    gaps = np.linalg.norm(np.diff(points, axis=0), axis=1)
    angle = np.arctan2(*np.diff(points, axis=0).T)
    turn = np.abs([math.remainder(b - a, 2 * math.pi) for a, b in zip(angle, angle[1:])]) / ((gaps[:-1] + gaps[1:]) / 2)
    turn = np.concatenate([[0], turn, [0]])
    turn = np.convolve(np.pad(turn, 1, mode="edge"), [0.25, 0.5, 0.25], mode="valid")
    v = np.minimum(top, np.sqrt(grip / np.maximum(turn, 1e-6)))
    for i in range(1, len(v)):
        v[i] = min(v[i], math.sqrt(v[i - 1] ** 2 + 2 * gain * gaps[i - 1]))
    for i in range(len(v) - 2, -1, -1):
        v[i] = min(v[i], math.sqrt(v[i + 1] ** 2 + 2 * brake * gaps[i]))
    return v, gaps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dump", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--grip", type=float, default=0.0055, help="sideways, metres per frame squared")
    parser.add_argument("--gain", type=float, default=0.0010)
    parser.add_argument("--brake", type=float, default=0.0025)
    parser.add_argument("--top", type=float, default=0.85)
    parser.add_argument("--laps", type=int, default=5, help="on a circuit: how many laps the line covers")
    parser.add_argument("--margin", type=float, default=5.2, help="distance to keep from the edge of the road")
    args = parser.parse_args()
    (centre, *edges), start, goal, loop = road(args.dump.read_bytes())
    count = len(centre)
    if loop:  # one lap solved with a lap before and after it, then repeated
        three = line(np.tile(centre, (3, 1)), [np.tile(e, (3, 1)) for e in edges], args.margin, 3)
        points = np.tile(three[count // 3:count // 3 + count // 3], (args.laps, 1))
    else:
        points = line(centre, edges, args.margin, 3)
    v, gaps = speeds(points, args.grip, args.gain, args.brake, args.top)
    a, b = sorted((start // 3, goal // 3))
    if loop:
        a, b = 0, count // 3
    print(f"{len(points)} points, {'one lap' if loop else 'start to goal'} about {np.sum(gaps[a:b] / v[a:b]) / 60:.0f} s")
    args.output.write_text("".join(f"{x:.3f} {z:.3f} {s:.4f}\n" for (x, z), s in zip(points, v)))


if __name__ == "__main__":
    main()
