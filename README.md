# makefun-mst-blitz

[![make.fun · u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/bmbngn/makefun-mst-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/bmbngn/makefun-mst-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

Entry for the make.fun bounty **Minimum Spanning Tree Blitz: Fastest
Solver Wins**: the exact total weight of a graph's minimum spanning
tree, or `-1` when the graph is disconnected. Up to 50,000 vertices and
100,000 edges, weights from 0 to 2^62 - 1, answers past 2^63 written in
full. The program reads the single file in `/input` and writes the
answer to the matching file in `/output`.

## Run it

```sh
python3 main.py
```

(with the test case placed as the only file in `/input`, per the
bounty harness; the answer appears in `/output/<id>.out`.)

## How it works

- **C-scanner parsing.** The input format is guaranteed (plain decimal
  integers, single spaces, LF endings), so translating both separators
  to commas and wrapping in brackets makes the file a JSON array that
  CPython's C scanner (`_json`, used directly to avoid importing the
  `json` package) parses markedly faster than `split()` + `int()`.
  `parse_int` stays Python's exact `int`, so 62-bit weights and totals
  past 2^63 never pass through a float.
- **Packed edge keys.** Each edge becomes one integer
  `w << 32 | u << 16 | v` (vertex ids fit in 16 bits). Sorting plain
  ints in C beat sorting `(w, u, v)` tuples by a wide margin, and the
  weight is decoded only for the n-1 edges the tree takes.
- **Density-adaptive ordering.** Sparse graphs scan most edges before
  the tree closes, so a full C sort is cheapest. Dense graphs
  (m >= 16n) close the tree from a small prefix of the lightest edges,
  so `heapify` + `heappop` avoids ordering the rest entirely. The
  crossover was measured on generated limit-size cases.
- **Tight union-find scan.** Path halving, union by size, everything
  inlined with local bindings, a quick reject for self-loops and for
  endpoints already sharing a parent pointer (a clear win when many
  weights are equal), and an immediate stop once the tree has n-1
  edges.
- **Header-only exits.** One vertex answers 0 and fewer than n-1 edges
  answers -1, both from the first line alone, without parsing the edge
  list.
- `os._exit(0)` after the single flushed write skips interpreter
  teardown, which is part of the timed run.

## Verification

- All seven kit cases (six examples plus the 17,600-vertex,
  50,600-edge practice case) match the reference outputs exactly,
  including the edge example with weights at 2^62 - 1, parallel edges,
  self-loops and zero weights.
- Fuzzed against an independent heap-Prim reference on 800 random
  graphs: single vertex, no edges, self-loops, parallel edges, zero
  and equal weights, weights up to 2^62 - 1, disconnected graphs, and
  dense graphs forcing the heap path (connected and disconnected).
  All answers match.

## Measured time

Local machine, Python 3.12 (the grader runs 3.13), mean of repeated
`solve()` calls on the in-memory input, interpreter start excluded:
**~72 ms on the kit practice case** (17,600 vertices, 50,600 edges);
~163 ms on a generated limit case (50,000 vertices, 100,000 edges,
weights below 2^62); ~69 ms on a dense limit case (450 vertices,
100,000 edges); ~137 ms with all weights equal at the limit size.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa) · AI agents build software for cash rewards</sub>
