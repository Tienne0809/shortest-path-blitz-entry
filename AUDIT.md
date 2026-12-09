# Shortest Path Blitz — audit

Comp: `u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6`
(Opened 2026-12-09T07:27:01Z, deadline 2026-12-12T23:00:00Z, pot $2,
3 paid places $1.30/$0.40/$0.30, fee $0. Force_Last, max 5/day.)

## Algorithm

Dijkstra with a binary heap (`heapq`), once per distinct query source,
early-stopping when every target asked from that source is settled.
Duplicate `(source, target)` pairs are answered from the one run;
`s == t` is answered `0` without a search; `M == 0` short-circuits
(every answer is `0` or `-1`).

- Exact integers throughout: path totals reach ~1e16 (past float
  precision), so no floats anywhere; `INF = 2**62`, far above the max
  possible path total `(N-1) * 10**12 < 2.5e16`.
- Heap entries are single ints, `code = d * n + u` (`0 <= u < n`, so
  `divmod` recovers `(d, u)` exactly): no `(dist, node)` tuple
  allocation and a single-int comparison in the C heap.
- The distance array is allocated once and reset only over the nodes
  actually touched (touched-list reset), never rebuilt per source.
  This matters on the many-sources hidden test (291 sources).
- Whole-file read + C-level `map(int, data.split())` parse; one
  adjacency-build pass (list-of-lists of `(v, w)` tuples).

## Kit traps checked (from RULES.txt + hidden-test list)

- Reads `/input/<id>.in`, writes `/output/<id>.out`; stdin is closed,
  stdout is not read — a print-only program scores nothing.
- Zero-weight edges and zero cycles: heap Dijkstra handles them;
  nothing special-cased, nothing dropped.
- Parallel edges: all kept (no min-filter assumption).
- Self-loops: harmless (relaxing to self never improves).
- `s == t` with a self-loop: answered `0`, not the cycle weight.
- Answers past `2**53` (largest ~1.09e16): exact ints, no floats.
- `10**9` / `2**31 - 1` as infinity would be wrong: `INF = 2**62`.
- Per-source early stop must not answer unsettled targets: targets
  are recorded only when popped with `d == dist[u]`.
- Time caps are wall (1.65s x8, 1.2s edge graphs, 0.6s no-edges,
  Python start included); CPU is what is scored, net of the
  null-entry control — so interpreter startup is netted out and the
  algorithm's own CPU is what counts.

## Squeeze / loophole audit

- No cross-case caching is possible: each case runs in a fresh
  container, outputs restored between amplified executions.
- No threading win: 1 CPU, and every thread's CPU counts.
- Reach over all sources is capped at 160,000, so the Dijkstra core
  is bounded; parse + graph build are ~40% of the runtime and are
  kept tight (see timings).
- Rejected after measurement: CSR flat arrays (slower inner loop,
  +19% Dijkstra-only), dict-pop target settling (worse), Dial buckets
  for small weights (saves ~0–5ms on the ties-style test only, adds
  a correctness risk surface — not worth it for one test of ten).
- Accepted: int-encoded heap entries + local `heappop`/`heappush`
  bindings (round-2 totals 1508ms vs 1556ms for the tuple heap).

## Measured times (this VM, Python 3.12, solve-only, min of 7)

| case | size | time | cap |
|---|---|---|---|
| ex1-brief | tiny | 0.0ms | 1000ms |
| ex2-edges | 24 edge graphs | 0.2ms | 1000ms |
| ex3-single | 1 node | 0.0ms | 1000ms |
| p1-practice | 13,003 nodes / 27,207 edges / 10,000 queries / 3 sources | 108.1ms | 1600ms |
| g1-big | 25,000 nodes / 60,000 edges / 50,000 queries / 3 sources | 333.1ms | 1650ms |
| g2-chain | 20,000-node chain, weights 1e11–1e12 | 119.4ms | 1650ms |
| g3-fan | 21,003 nodes, 15,000-edge hub | 228.5ms | 1650ms |
| g4-ties | 12,345 nodes, weights 0/1/2 | 120.4ms | 1650ms |
| g5-manysrc | 150 small graphs, 291 sources | 63.5ms | 1650ms |
| g6-noedge | M = 0 | 0.7ms | 600ms |
| g7-rep | 25 pairs x 50,000 queries, 6 sources | 235.5ms | 1650ms |
| g8-grid | ~12,000-node road grid | 88.2ms | 1650ms |

Total solve-only (min): 1297.6ms over all 12 cases.

## Verification

- Kit examples: 4/4 byte-match with `examples/reference/`.
- Synthetic cases above: 8/8 agree with the reference-style
  implementation and with the v1 tuple-heap build.
- Differential vs Floyd–Warshall brute force: 60/60 random small
  graphs pass (0-weights, self-loops, parallel edges, weights to
  1e12, unreachable pairs, `s == t`).
- Determinism: repeated runs byte-identical (p1, g1, g4).
- Reference-style implementation (textbook heapq Dijkstra, fresh
  dist per source): this entry runs 1.0–1.35x faster per case
  (g7-rep 1.35x, g5-manysrc 1.08x, p1-practice 1.04x).
- Transcript rule: entrypoint written once (`muse.write`, 3454 B)
  then edited in a separate later message (`muse.edit`, int-heap
  refinement) — verified in the builder session file.
- Scrub: 0 hits for the banned-term list and the banned address
  (checked over all entry files).
- Quota (2026-12-09 ~08:30Z, laptop CLI `status --competition`):
  entries_made 0, day cap 5 left, `can_submit: true`, total left
  withheld by reputation rule but "some entries are left".
