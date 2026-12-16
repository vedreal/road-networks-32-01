# 32 Road Networks: Fastest Python Shortest Paths

[![make.fun](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/vedreal/road-networks-32-01/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/vedreal/road-networks-32-01/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

`main.py` reads the single case file in `/input/<id>.in` (up to 32 weighted
directed maps, each with 1-10 dispatch hubs) and writes one line per map to
`/output/<id>.out`: the number of nodes reachable from the nearest hub and
the sum of their shortest distances. Standard library only, Python 3.13.

## Algorithm

- **Parsing:** one `list(map(int, data.split()))` pass converts every integer
  in C. Strided slices then split each map's roads into start/end/length
  lists, also in C.
- **Packed roads:** each road is stored as a single int `(end << 20) | length`
  (length <= 1,000,000 < 2^20), so adjacency building allocates no tuples.
- **Dense maps** (`M > 2*N*N`, mostly parallel roads): only the shortest road
  per ordered pair is kept, so Dijkstra relaxes far fewer edges.
- **Small lengths** (max length <= 16, e.g. zero-length road maps): Dial's
  algorithm with `maxw + 1` circular buckets replaces the heap entirely;
  tentative distances always lie within `[d, d + maxw]` of the distance being
  settled.
- **General case:** multi-source Dijkstra from all hubs at once. Heap entries
  are packed into one int, `(distance << 13) | node` (N <= 5000 < 8192), so
  sifting compares single ints. `from _heapq import ...` imports the C module
  directly and skips compiling `heapq.py` on every run. Stale entries are
  skipped by distance comparison, reachable count and distance sum are
  accumulated as nodes settle, and the search stops once every node settled.
- Zero-length roads, self-loops, parallel roads, disconnected parts and
  distances beyond 2^32 are all handled exactly with Python integers.

## Tests

- All 3 public kit examples pass byte-for-byte (`ex1-brief`, `ex2-edges`,
  `p1-practice`), including through the real `/input` -> `/output` file path
  (verified in a mount namespace).
- 60 randomized trials (1-5 maps each; zero, small, boundary-16 and
  up-to-1,000,000 lengths; self-loops, parallel roads, disconnected nodes,
  dense dedup path) match a brute-force Bellman-Ford oracle exactly.

## Benchmarks

Local synthetic cases sized like the hidden tests (30k-80k roads per case),
whole-process runs of `python3 -P -s main.py` on a shared, throttled VM, so
treat these as rough upper bounds rather than grader timings:

| Case | Shape | Wall time |
|---|---|---|
| Largest maps | 2 maps, 5,000 nodes / 25,000 roads / 10 hubs each | ~0.13 s user |
| Dense parallels | 5 maps, 20-300 nodes, 16,000 roads each | ~0.11 s user |
| Zero-length roads | 15 maps, 2,000 nodes, 5,000 roads, lengths 0-5 | ~0.15 s user |
| 32 mixed maps | 32 maps, 200-1,200 nodes, lengths 0-10 | ~0.11 s user |
| Practice example | kit `p1-practice` (20 maps) | well under the 0.75 s cap |

Variants benchmarked before choosing this design: tuple adjacency, flat
counting-sort arrays, packed roads, packed heap entries, dictionary-bucket
Dial, circular-bucket Dial, parallel-road dedup at several thresholds, and a
settled-flag check. Packed roads + packed heap + circular buckets for small
lengths + dense dedup was the most consistent combination across shapes.
