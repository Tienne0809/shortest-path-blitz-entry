"""Shortest Path Blitz — fastest single-source shortest path solver.

Contract: read one case from /input/<id>.in, write answers to /output/<id>.out.
stdin/stdout are not used. Python 3.13, standard library only.

Algorithm: Dijkstra (binary heap) once per distinct query source, with
early stop as soon as every target asked from that source is settled,
duplicate (source, target) pairs answered from one run, and s == t
answered as 0 without a search. Exact integers throughout (path totals
reach ~1e16, past float precision); INF is 2**62, far above any possible
path total ((N-1) * 10**12 < 2.5e16).

Speed notes (reach over all sources is capped at 160,000, so the Dijkstra
core is small; parse + graph build dominate, and both are kept tight):
- whole-file read + C-level map(int, data.split()) parse;
- one adjacency build pass, list-of-lists of (v, w) tuples;
- the distance array is allocated once and reset only over the nodes
  actually touched (touched-list reset), never rebuilt per source;
- M == 0 short-circuits: every answer is 0 (s == t) or -1.
"""

import os
import sys
from heapq import heappop, heappush

INF = 1 << 62


def solve(in_path, out_path):
    with open(in_path, "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]

    adj = [[] for _ in range(n)]
    idx = 3
    for _ in range(m):
        u = nums[idx]
        v = nums[idx + 1]
        w = nums[idx + 2]
        idx += 3
        adj[u].append((v, w))

    ans = [-1] * q
    # source -> {target: [answer indices]}; s == t answered inline.
    need = {}
    for qi in range(q):
        s = nums[idx]
        t = nums[idx + 1]
        idx += 2
        if s == t:
            ans[qi] = 0
        else:
            d = need.get(s)
            if d is None:
                need[s] = {t: [qi]}
            else:
                lst = d.get(t)
                if lst is None:
                    d[t] = [qi]
                else:
                    lst.append(qi)

    if m and need:
        dist = [INF] * n
        touched = []
        pop = heappop
        push = heappush
        for s, targets in need.items():
            remaining = len(targets)
            dist[s] = 0
            touched.append(s)
            # Heap entries are single ints, code = d * n + u (0 <= u < n, so
            # divmod recovers (d, u) exactly). One int per entry instead of
            # a (dist, node) tuple: no tuple allocation and a single-int
            # comparison in the C heap. Measured ~5% faster than the tuple
            # heap on the same cases (round-2 totals 1508ms vs 1556ms).
            heap = [s]
            while heap and remaining:
                code = pop(heap)
                d, u = divmod(code, n)
                if d != dist[u]:
                    continue
                lst = targets.get(u)
                if lst is not None:
                    for qi in lst:
                        ans[qi] = d
                    remaining -= 1
                    if remaining == 0:
                        break
                for v, w in adj[u]:
                    nd = d + w
                    if nd < dist[v]:
                        if dist[v] == INF:
                            touched.append(v)
                        dist[v] = nd
                        push(heap, nd * n + v)
            for u in touched:
                dist[u] = INF
            touched.clear()

    with open(out_path, "w") as f:
        f.write("\n".join(map(str, ans)))
        f.write("\n")


def main():
    if len(sys.argv) > 2:
        in_path, out_path = sys.argv[1], sys.argv[2]
    else:
        names = os.listdir("/input")
        name = names[0]
        in_path = os.path.join("/input", name)
        out_path = os.path.join("/output", os.path.splitext(name)[0] + ".out")
    solve(in_path, out_path)


if __name__ == "__main__":
    main()
