# Minimum Vertex Cover — Fast Exact Graph Kernel

Exact minimum vertex cover sizes for batches of up to 64 undirected
graphs of up to 40 vertices, in pure Python 3.13 (standard library
only), written for the make.fun bounty
[Minimum Vertex Cover: Fast Exact Graph Kernel](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd).

![make.fun](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)
![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/basecil/minimum-vertex-cover-fast-exact/rank.svg)
![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/basecil/minimum-vertex-cover-fast-exact/reward.svg)

## Method

- Fast integer parsing of the whole batch; adjacency as Python int
  bitmasks, so duplicate and reversed edges collapse for free.
- Each graph splits into connected components, solved independently;
  isolated vertices never enter a cover.
- Bipartite components (trees, forests, grids, crowns, complete
  bipartite graphs) are solved in polynomial time by Koenig's
  theorem: minimum vertex cover equals maximum matching, found with
  augmenting-path search.
- Non-bipartite components use the identity
  `min vertex cover = |V| - max independent set`, where a maximum
  independent set is a maximum clique of the complement graph,
  found by a Tomita-style branch-and-bound with greedy coloring
  bounds over bitmasks. Dense graphs become sparse complements, so
  the coloring bound prunes hard exactly where naive branching
  explodes.

## I/O contract

Reads the single batch file in `$MAKEFUN_INPUT_DIR` (fallback
`/input`) and writes one integer per graph, in input order, to the
matching `.out` file in `$MAKEFUN_OUTPUT_DIR` (fallback `/output`).
