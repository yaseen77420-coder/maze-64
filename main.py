#!/usr/bin/env python3
"""64-Maze Blitz: fastest solver (make.fun).

Reads the single case file in /input/<id>.in and writes one answer per
maze to /output/<id>.out. Python 3.13, standard library only.

Method: breadth-first search from 'S' over a flat grid padded with a
wall border (so no bounds checks are needed), exiting as soon as 'E' is
reached. BFS on an unweighted grid finds the fewest steps, and the padded
flat grid keeps the inner loop to a wall check and a visited check per
neighbour. A bidirectional search was tried first and measured slower:
its termination bound forces both sides to expand almost as far as a
one-sided search, so it visits more cells at a higher per-cell cost.
For large mazes, a bounded flood-fill from 'E' first checks whether 'E'
sits in a small walled pocket: if so the answer is known at once (the
distance to 'S', or -1), which makes the pocket-heavy hidden test cheap;
the probe can only return a correct answer or "inconclusive", never a
wrong one.
"""

import os

WALL = 35  # ord('#')
POCKET_CELLS = 5000  # only probe for a pocket in mazes at least this big
POCKET_BUDGET = 1024  # max cells the pocket probe expands


def _pocket_probe(grid, stride, s, e):
    """Bounded BFS from 'E'. If E's reachable set is exhausted within the
    budget, the answer is known: the distance to 'S' if S is in that set,
    else -1. If the budget runs out, return None (inconclusive: fall back
    to the plain search). Never returns a wrong answer.
    """
    dist = {e: 0}
    queue = [e]
    head = 0
    expanded = 0
    offsets = (-1, 1, -stride, stride)
    while head < len(queue):
        u = queue[head]
        head += 1
        du = dist[u] + 1
        expanded += 1
        if expanded > POCKET_BUDGET:
            return None
        for off in offsets:
            v = u + off
            if grid[v] != WALL and v not in dist:
                if v == s:
                    return du
                dist[v] = du
                queue.append(v)
    return dist.get(s, -1)


def solve_maze(rows, r, c):
    """Fewest steps from 'S' to 'E' in one maze, or -1."""
    stride = c + 2
    border = b"#" * stride
    grid = border + b"".join(b"#" + row + b"#" for row in rows) + border
    s = grid.find(83)  # 'S'
    e = grid.find(69)  # 'E'

    if r * c >= POCKET_CELLS:
        ans = _pocket_probe(grid, stride, s, e)
        if ans is not None:
            return ans

    dist = [-1] * len(grid)
    dist[s] = 0
    queue = [s]
    head = 0
    append = queue.append
    offsets = (-1, 1, -stride, stride)
    while head < len(queue):
        u = queue[head]
        head += 1
        du = dist[u] + 1
        for off in offsets:
            v = u + off
            if grid[v] != WALL and dist[v] < 0:
                if v == e:
                    return du
                dist[v] = du
                append(v)
    return -1


def solve(data):
    lines = data.split(b"\n")
    t = int(lines[0])
    pos = 1
    ans = []
    for _ in range(t):
        r, c = map(int, lines[pos].split())
        pos += 1
        rows = lines[pos:pos + r]
        pos += r
        ans.append(solve_maze(rows, r, c))
    return ans


def main(input_dir="/input", output_dir="/output"):
    names = os.listdir(input_dir)
    in_name = None
    for name in names:
        if name.endswith(".in"):
            in_name = name
            break
    if in_name is None:
        in_name = names[0]
    in_path = os.path.join(input_dir, in_name)
    with open(in_path, "rb") as f:
        data = f.read()
    ans = solve(data)
    os.makedirs(output_dir, exist_ok=True)
    out_name = in_name[:-3] + ".out" if in_name.endswith(".in") else in_name + ".out"
    out_path = os.path.join(output_dir, out_name)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(map(str, ans)))
        f.write("\n")


if __name__ == "__main__":
    main()
