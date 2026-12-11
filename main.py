"""Minimum Spanning Tree Blitz solver.

Reads the single graph file in /input and writes the exact MST total
weight (or -1 when the graph is disconnected) to the matching file in
/output.  Python 3.13, standard library only.

Design notes (why this shape, for a fastest-solver contest in CPython;
every choice below was benchmarked against the alternatives on the kit
practice case and on generated limit-size cases):

* Kruskal, with every bulk operation pushed into a C loop.  The input
  format is guaranteed (plain decimal integers separated by single
  spaces, LF line endings), so translating both separators to commas
  and wrapping in brackets turns the whole file into a JSON array of
  integers, which CPython's C scanner (``_json``, used directly to
  avoid importing the ``json`` package) parses markedly faster than
  ``split()`` + ``int()`` -- measured about 25% faster end to end on
  the practice case.  ``parse_int`` stays Python's exact ``int``, so
  62-bit weights never pass through a float.  Edges are then packed
  by one list
  comprehension over ``zip(it, it, it)`` (the iterator-grouping idiom
  reads the flat number list three at a time with no slicing copies).
* Each edge becomes ONE integer key ``w << 32 | u << 16 | v`` (vertex
  ids are below 50,000, so 16 bits each suffice).  Sorting a list of
  plain ints in C beat sorting (w, u, v) tuples by a wide margin, and
  the weight is decoded (``key >> 32``) only for the n-1 edges the
  tree actually takes, never for rejected edges.
* Ordering adapts to density.  Sparse graphs scan most of the edge
  list before the tree closes, so a full C sort is cheapest.  Dense
  graphs (m >= 16n) close the tree after touching only a small prefix
  of the lightest edges, so ``heapify`` plus repeated ``heappop``
  (both C) avoids ordering the other ~95% of edges entirely.  The
  crossover was measured: heap wins clearly at m/n = 50, ties near
  m/n = 10, and loses on sparse inputs, hence the threshold at 16.
* The union-find scan is the only Python-level loop.  It inlines find
  with path halving, unions by size, binds everything to locals, stops
  the moment the tree has n-1 edges, and quick-rejects an edge whose
  endpoints already share a parent pointer (same component, no find
  needed) or that is a self-loop.  The quick reject is a clear win on
  many-equal-weights inputs, where most scanned edges are rejects.
* Cheap structural exits come first: one vertex answers 0, and fewer
  than n-1 edges can never connect n vertices, so both are answered
  from the header line alone without parsing the edge list at all --
  a disconnected sparse test then costs almost nothing.
* Parallel edges are ordinary edges; weights up to 2**62 - 1 and
  totals past 2**63 stay exact because Python integers are unbounded.
"""

import heapq
from _json import make_scanner
from os import _exit, listdir


class _ScannerContext:
    """The attribute bundle _json.make_scanner reads; ints stay exact."""

    object_hook = None
    object_pairs_hook = None
    parse_float = float
    parse_int = int
    parse_constant = staticmethod(lambda _name: None)
    strict = True


_scan = make_scanner(_ScannerContext())
_SEPARATORS = bytes.maketrans(b" \n", b",,")


def solve(data):
    # Header first: two cheap exits need nothing else.
    nl = data.find(b"\n")
    head = data[:nl].split()
    n = int(head[0])
    if n == 1:
        return 0
    m = int(head[1])
    if m < n - 1:
        return -1

    if data.endswith(b"\n"):
        data = data[:-1]
    nums = _scan("[" + data.translate(_SEPARATORS).decode() + "]", 0)[0]
    it = iter(nums)
    next(it)
    next(it)
    edges = [w << 32 | u << 16 | v for u, v, w in zip(it, it, it)]
    del nums, it

    parent = list(range(n))
    size = [1] * n
    need = n - 1
    taken = 0
    total = 0

    if m >= 16 * n:
        # Dense: heapify in C, pop only until the tree closes.
        heapq.heapify(edges)
        pop = heapq.heappop
        while edges:
            e = pop(edges)
            uv = e & 4294967295
            u = uv >> 16
            v = uv & 65535
            if u == v:
                continue
            x = parent[u]
            y = parent[v]
            if x == y:
                continue
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            while parent[y] != y:
                parent[y] = parent[parent[y]]
                y = parent[y]
            if x != y:
                if size[x] < size[y]:
                    x, y = y, x
                parent[y] = x
                size[x] += size[y]
                total += e >> 32
                taken += 1
                if taken == need:
                    return total
        return -1

    # Sparse: full C sort of the packed keys, then one scan.
    edges.sort()
    for e in edges:
        uv = e & 4294967295
        u = uv >> 16
        v = uv & 65535
        if u == v:
            continue
        x = parent[u]
        y = parent[v]
        if x == y:
            continue
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        while parent[y] != y:
            parent[y] = parent[parent[y]]
            y = parent[y]
        if x != y:
            if size[x] < size[y]:
                x, y = y, x
            parent[y] = x
            size[x] += size[y]
            total += e >> 32
            taken += 1
            if taken == need:
                return total
    return -1


def main():
    name = listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()
    answer = solve(data)
    stem = name[:-3] if name.endswith(".in") else name
    with open("/output/" + stem + ".out", "w") as f:
        f.write(str(answer) + "\n")
    # The answer is flushed and closed; skip interpreter teardown,
    # which is part of the timed run.
    _exit(0)


if __name__ == "__main__":
    main()
