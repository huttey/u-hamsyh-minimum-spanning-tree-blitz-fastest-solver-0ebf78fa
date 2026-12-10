"""Minimum spanning tree total weight (or -1 if disconnected).

Kruskal with union-find by rank. The input format is exact (single
spaces, LF line endings, plain decimal integers), which lets parsing
reuse the C JSON parser: turning every space/newline into a comma and
wrapping in brackets yields a JSON array of ints, and json.loads on
that is much faster than split() + map(int, ...) at these sizes
(up to 100k edges). All arithmetic is exact integer arithmetic, so
weights near 2**62 and totals past 2**63 stay precise.
"""

import json
import os
import sys

# Translation table: space (32) and newline (10) both become comma (44).
_TO_COMMA = bytes.maketrans(b" \n", b",,")


def solve(data):
    # Exact-format bytes -> "[n,m,u0,v0,w0,...]". The final LF becomes a
    # trailing comma, dropped by the slice; guard the no-trailing-LF
    # case (only possible via the local stdin fallback).
    body = data.translate(_TO_COMMA)
    if body[-1:] == b",":
        body = body[:-1]
    a = json.loads(b"[" + body + b"]")

    n = a[0]
    m = a[1]
    if n == 1:
        return 0
    need = n - 1
    if m < need:
        return -1

    parent = list(range(n))
    rank = bytearray(n)
    total = 0
    taken = 0

    if 2 * need > m:
        # Sparse shape (need is a large fraction of m, so Kruskal scans
        # most edges): pack each edge into one int, weight in the high
        # bits (u, v < 50000 < 2**16), and sort plain ints. The scan
        # then unpacks with shifts instead of list indexing.
        # Zip the three strided column slices rather than indexing the
        # flat list by computed offsets: fewer index/arithmetic ops per
        # edge when building the packed list (measured faster on the
        # sparse shapes this branch serves).
        edges = [
            (w << 32) | (u << 16) | v
            for u, v, w in zip(a[2::3], a[3::3], a[4::3])
        ]
        edges.sort()
        for e in edges:
            u = (e >> 16) & 65535
            v = e & 65535
            # Iterative find with path halving (no recursion: a long
            # chain would blow the recursion limit).
            ru = u
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            rv = v
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            if ru == rv:
                continue
            if rank[ru] < rank[rv]:
                parent[ru] = rv
            elif rank[ru] > rank[rv]:
                parent[rv] = ru
            else:
                parent[rv] = ru
                rank[ru] += 1
            total += e >> 32
            taken += 1
            if taken == need:
                break
    else:
        # Denser shape: strided slices split the flat list into
        # per-column lists, and sorting indices by weight through
        # list.__getitem__ avoids building 100k tuples/packed ints.
        us = a[2::3]
        vs = a[3::3]
        ws = a[4::3]
        del a
        for i in sorted(range(m), key=ws.__getitem__):
            ru = us[i]
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            rv = vs[i]
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            if ru == rv:
                continue
            if rank[ru] < rank[rv]:
                parent[ru] = rv
            elif rank[ru] > rank[rv]:
                parent[rv] = ru
            else:
                parent[rv] = ru
                rank[ru] += 1
            total += ws[i]
            taken += 1
            if taken == need:
                break

    return total if taken == need else -1


def main():
    if os.path.isdir("/input"):
        # Grading path: the only file in /input is <id>.in; the answer
        # goes to /output/<id>.out. stdin/stdout are not used.
        name = os.listdir("/input")[0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
        answer = solve(data)
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        with open("/output/" + out_name, "w") as f:
            f.write(str(answer) + "\n")
    else:
        # Local fallback only; never taken when /input exists.
        sys.stdout.write(str(solve(sys.stdin.buffer.read())) + "\n")


if __name__ == "__main__":
    main()
