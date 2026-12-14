import os


def max_clique(adj, verts):
    # Tomita MCQ on the graph given by adjacency bitmasks `adj`,
    # restricted to the vertex list `verts`. Returns clique size.
    best = [0]

    def color_sort(p):
        # Greedy coloring of candidate bitmask p.
        # Returns (order, bounds): vertices in coloring order and,
        # for each position, the color class number (an upper bound
        # on any clique using only vertices up to that position).
        order = []
        bounds = []
        color = 0
        rest = p
        while rest:
            color += 1
            avail = rest
            while avail:
                lsb = avail & -avail
                v = lsb.bit_length() - 1
                order.append(v)
                bounds.append(color)
                rest &= ~lsb
                avail &= ~lsb
                avail &= ~adj[v]
        return order, bounds

    def expand(size, p):
        order, bounds = color_sort(p)
        for i in range(len(order) - 1, -1, -1):
            if size + bounds[i] <= best[0]:
                return
            v = order[i]
            new_p = p & adj[v]
            if new_p:
                expand(size + 1, new_p)
            elif size + 1 > best[0]:
                best[0] = size + 1
            p &= ~(1 << v)

    p = 0
    for v in verts:
        p |= 1 << v
    if p:
        # Greedy clique first: a strong lower bound prunes the search.
        rest = p
        greedy = 0
        while rest:
            pick = (rest & -rest).bit_length() - 1
            greedy += 1
            rest &= adj[pick]
        best[0] = greedy
        expand(0, p)
    return best[0]


def bipartite_cover(adj, comp, color):
    # Konig: minimum vertex cover of a bipartite graph equals the
    # size of a maximum matching. Kuhn's augmenting-path search.
    size = max(comp) + 1
    match_r = [-1] * size

    def try_augment(u, seen):
        nbrs = adj[u]
        while nbrs:
            lsb = nbrs & -nbrs
            w = lsb.bit_length() - 1
            nbrs &= ~lsb
            if seen[w]:
                continue
            seen[w] = True
            if match_r[w] < 0 or try_augment(match_r[w], seen):
                match_r[w] = u
                return True
        return False

    # Greedy matching first; augmenting paths only for free vertices.
    matched_left = [False] * size
    matching = 0
    for v in comp:
        if color[v] == 0:
            nbrs = adj[v]
            while nbrs:
                lsb = nbrs & -nbrs
                w = lsb.bit_length() - 1
                nbrs &= ~lsb
                if match_r[w] < 0:
                    match_r[w] = v
                    matched_left[v] = True
                    matching += 1
                    break
    for v in comp:
        if color[v] == 0 and not matched_left[v]:
            if try_augment(v, [False] * size):
                matching += 1
    return matching


def solve_graph(n, adj):
    # Leaf kernel: for a leaf v with neighbour u, some minimum cover
    # contains u (swapping v for u never uncovers an edge), so take u
    # and delete it. Repeat while leaves exist.
    degrees = [a.bit_count() for a in adj]
    if 1 in degrees:
        adj = adj[:]
        taken = 0
        changed = True
        while changed:
            changed = False
            for v in range(n):
                if adj[v] and not (adj[v] & (adj[v] - 1)):
                    u = adj[v].bit_length() - 1
                    taken += 1
                    nbrs = adj[u]
                    while nbrs:
                        lsb = nbrs & -nbrs
                        adj[lsb.bit_length() - 1] &= ~(1 << u)
                        nbrs &= ~lsb
                    adj[u] = 0
                    changed = True
        return taken + solve_graph(n, adj)
    # Split into connected components; isolated vertices need no cover.
    seen = [False] * n
    total = 0
    for start in range(n):
        if seen[start] or adj[start] == 0:
            seen[start] = True
            continue
        comp = []
        color = {start: 0}
        stack = [start]
        seen[start] = True
        bipartite = True
        while stack:
            v = stack.pop()
            comp.append(v)
            nbrs = adj[v]
            while nbrs:
                lsb = nbrs & -nbrs
                w = lsb.bit_length() - 1
                nbrs &= ~lsb
                if w not in color:
                    color[w] = color[v] ^ 1
                    seen[w] = True
                    stack.append(w)
                elif color[w] == color[v]:
                    bipartite = False
        if bipartite:
            total += bipartite_cover(adj, comp, color)
        else:
            # Minimum vertex cover = |V| - maximum independent set,
            # and a maximum independent set is a maximum clique of
            # the complement graph.
            comp_mask = 0
            for v in comp:
                comp_mask |= 1 << v
            comp_adj = [0] * n
            for v in comp:
                comp_adj[v] = comp_mask & ~adj[v] & ~(1 << v)
            # If the complement splits, this graph is a join of the
            # parts and its independence number is the largest part's,
            # which turns multipartite graphs into trivial cliques.
            alpha = 0
            unseen = comp_mask
            while unseen:
                seed = (unseen & -unseen).bit_length() - 1
                part = []
                frontier = 1 << seed
                unseen &= ~frontier
                while frontier:
                    lsb = frontier & -frontier
                    v = lsb.bit_length() - 1
                    frontier &= ~lsb
                    part.append(v)
                    reached = comp_adj[v] & unseen
                    unseen &= ~reached
                    frontier |= reached
                got = max_clique(comp_adj, part)
                if got > alpha:
                    alpha = got
            total += len(comp) - alpha
    return total


def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), 'rb') as f:
        data = f.read()
    nums = list(map(int, data.split()))
    pos = 0
    t = nums[pos]
    pos += 1
    answers = []
    for _ in range(t):
        n = nums[pos]
        m = nums[pos + 1]
        pos += 2
        adj = [0] * n
        for _ in range(m):
            u = nums[pos]
            v = nums[pos + 1]
            pos += 2
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        answers.append(str(solve_graph(n, adj)))
    out_name = name.rsplit('.', 1)[0] + '.out'
    with open(os.path.join(out_dir, out_name), 'w') as f:
        f.write('\n'.join(answers) + '\n')


main()
