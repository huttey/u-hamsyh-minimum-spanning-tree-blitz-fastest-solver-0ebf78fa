# Minimum Spanning Tree Blitz: Fastest Solver Wins

Reads the graph from the only file in `/input` (`<id>.in`) and writes the
exact minimum spanning tree total weight — or `-1` if the graph is
disconnected — to `/output/<id>.out`. A stdin/stdout fallback exists for
local runs only, when `/input` does not exist.

## Approach

Kruskal's algorithm with union-find by rank (rank in a `bytearray`),
iterative find with path halving (no recursion, so a long chain cannot
blow the recursion limit), and an early stop once `n - 1` edges are
taken. All arithmetic is exact integer arithmetic: weights up to
`2**62 - 1` and totals past `2**63` print in full, never through float.

Two details carry the speed:

- **Parsing via the C JSON parser.** The input format is exact (single
  spaces, LF endings, plain decimal integers), so translating every
  space/newline to a comma and wrapping in brackets turns the file into
  a JSON array of ints. `json.loads` on that beats `split()` +
  `map(int, ...)` clearly at these sizes: on the practice test
  (17,600 vertices, 50,600 edges) parsing measured a median of about
  19.8 ms vs about 29.4 ms for split+map (local Python 3.12).
- **Hybrid edge ordering, chosen by shape.** When `2 * (n - 1) > m`
  (sparse: Kruskal scans most edges, e.g. chain/star shapes), each edge
  is packed into one int `(w << 32) | (u << 16) | v` — valid since
  `u, v < 50000 < 2**16` — and plain ints are sorted; the scan unpacks
  with shifts. Otherwise (denser shapes, repeated weights), the flat
  parsed list is split into per-column lists by strided slices and
  indices are sorted by weight via `sorted(range(m), key=ws.__getitem__)`,
  avoiding 100k tuple/packed-int constructions. The packed list is
  built by zipping the three column slices, which measured faster than
  indexing the flat list by computed offsets on sparse shapes.

Loops never enter the tree (both ends find the same root), repeated
edges are all considered, zero weights are kept, `n = 1` answers `0`,
and fewer than `n - 1` taken edges answers `-1`.

## Local verification

- All 7 public examples match their reference outputs exactly, both via
  the stdin fallback and via a simulated `/input` → `/output` file run.
- 3,000 random small graphs (loops, repeated edges, zero weights,
  weights near `2**62`, disconnected graphs, `n = 1`, `m = 0`) match a
  reference Kruskal implementation.
- Practice test: median about 74.9 ms in-process for `solve()` and
  about 111.8 ms per full subprocess run including interpreter start
  (local Python 3.12; grading runs Python 3.13).

Referral: https://make.fun/r/rsq9xkyh

[![make.fun](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/huttey/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/huttey/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
