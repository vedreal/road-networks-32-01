"""Fastest multi-source shortest paths across up to 32 directed maps.

Reads /input/<id>.in, writes /output/<id>.out (see README.md).
"""
import os
from _heapq import heappop, heappush

INF = 1 << 62


def solve(data):
    # One C-speed pass turns every integer in the file into a Python int.
    a = list(map(int, data.split()))
    i = 1
    out = []
    push = heappush
    pop = heappop
    for _ in range(a[0]):
        n = a[i]
        m = a[i + 1]
        s = a[i + 2]
        i += 3
        hubs = a[i:i + s]
        i += s
        end = i + 3 * m
        # Strided slices (built in C) split roads into starts/ends/lengths.
        us = a[i:end:3]
        vs = a[i + 1:end:3]
        ws = a[i + 2:end:3]
        i = end
        maxw = max(ws) if ws else 0
        adj = [[] for _ in range(n)]
        if m > 2 * n * n:
            # Dense map: most roads are parallels. Keep only the shortest
            # road per ordered pair so Dijkstra relaxes far fewer edges.
            best = {}
            get = best.get
            for u, v, w in zip(us, vs, ws):
                k = (u << 13) | v
                if w < get(k, INF):
                    best[k] = w
            for k, w in best.items():
                adj[k >> 13].append(((k & 8191) << 20) | w)
        else:
            # Pack each road into one int: (end << 20) | length, valid
            # because length <= 1,000,000 < 2**20. No tuple allocation.
            for u, v, w in zip(us, vs, ws):
                adj[u].append((v << 20) | w)
        dist = [INF] * n
        cnt = 0
        tot = 0
        if maxw <= 16:
            # Dial's algorithm: with lengths in [0, maxw], every tentative
            # distance lies within [d, d + maxw] of the distance being
            # settled, so maxw + 1 circular buckets replace the heap.
            size = maxw + 1
            buckets = [[] for _ in range(size)]
            for h in hubs:
                dist[h] = 0
                buckets[0].append(h)
            pending = s
            d = 0
            idx = 0
            while pending:
                b = buckets[idx]
                if not b:
                    d += 1
                    idx += 1
                    if idx == size:
                        idx = 0
                    continue
                j = 0
                while j < len(b):
                    u = b[j]
                    j += 1
                    pending -= 1
                    if d != dist[u]:
                        continue
                    cnt += 1
                    tot += d
                    for c in adj[u]:
                        v = c >> 20
                        w = c & 1048575
                        nd = d + w
                        if nd < dist[v]:
                            dist[v] = nd
                            pending += 1
                            bi = idx + w
                            if bi >= size:
                                bi -= size
                            buckets[bi].append(v)
                del b[:]
                d += 1
                idx += 1
                if idx == size:
                    idx = 0
        else:
            # Multi-source Dijkstra from all hubs at once. Heap entries are
            # packed into one int, (distance << 13) | node (n <= 5000 <
            # 8192), so sifting compares single ints, never tuples.
            # Importing _heapq directly also skips compiling heapq.py.
            heap = []
            for h in hubs:
                dist[h] = 0
                push(heap, h)
            while heap:
                e = pop(heap)
                u = e & 8191
                d = e >> 13
                if d != dist[u]:
                    continue
                cnt += 1
                tot += d
                if cnt == n:
                    break
                for c in adj[u]:
                    v = c >> 20
                    nd = d + (c & 1048575)
                    if nd < dist[v]:
                        dist[v] = nd
                        push(heap, (nd << 13) | v)
        out.append(f"{cnt} {tot}")
    return "\n".join(out) + "\n"


def main():
    names = os.listdir("/input") if os.path.isdir("/input") else []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
        result = solve(data)
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        with open("/output/" + out_name, "w") as f:
            f.write(result)
    else:
        import sys
        sys.stdout.write(solve(sys.stdin.buffer.read()))


main()
