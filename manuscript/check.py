"""Exact checks for the first log-concavity failure. Python 3.10+."""
from itertools import combinations
from math import comb


def canonical(g, cells):
    """Refine an ordered partition, then individualize in the first tie."""
    while True:
        refined = []
        for cell in cells:
            groups = {}
            for v in cell:
                sig = tuple(len(g[v].intersection(c)) for c in cells)
                groups.setdefault(sig, []).append(v)
            refined.extend(tuple(groups[s]) for s in sorted(groups))
        if len(refined) == len(cells):
            break
        cells = refined
    for i, cell in enumerate(cells):
        if len(cell) > 1:
            return min(canonical(g, cells[:i] + [(v,), tuple(w for w in cell if w != v)]
                                 + cells[i+1:]) for v in cell)
    order = [c[0] for c in cells]
    return tuple(sum(1 << i for i, v in enumerate(order) if v in g[w]) for w in order)


def grow(graphs):
    seen = {}
    for g in graphs:
        m = len(g)
        available = [v for v in range(m) if len(g[v]) < 3]
        for degree in (1, 2, 3):
            for nbrs in combinations(available, degree):
                h = [row | {m} if v in nbrs else row for v, row in enumerate(g)]
                h.append(set(nbrs))
                seen.setdefault(canonical(h, [tuple(range(m+1))]), h)
    return list(seen.values())


def profile(g):
    """Internal successful triples, quadruples, extendible pairs and triples."""
    V = set(range(len(g)))
    good = {frozenset([v]) for v in V}
    sizes, residues = [], []
    for k in (2, 3, 4):
        prev, good = good, set()
        for vertices in combinations(V, k):
            W = frozenset(vertices)
            for u in V - W:
                R = W.intersection(g[u])
                if len(R) == k - 1 and R in prev:
                    good.add(W)
                    break
        sizes.append(len(good))
        if k < 4:
            residues.append(sum(any(W <= N for N in g) for W in good))
    return (*sizes[1:], *residues)


def arithmetic():
    count = 0
    for n in range(11, 36):
        for t in range(1, n+1):
            s = (3*t+1)//2
            q = max(s, 9 + (3*t+3)//4)
            lower = max((n-9)*q + 4*t, 10*t if n == 11 else (n-12)*s + 13*t)
            assert lower**2 >= comb(n, 2)*(n-4)*t, (n, t)
            count += 1
    print("Large-component inequalities:", count)


def components():
    graphs = [[set()]]
    tests = 0
    exceptions = []
    special = []
    expected = [1, 1, 2, 6, 10, 29, 64, 194, 531, 1733]
    for m in range(1, 11):
        if m > 1:
            graphs = grow(graphs)
        print("Order", m, "connected types", len(graphs))
        assert len(graphs) == expected[m-1]
        for g in graphs:
            a, b, q, t = profile(g)
            assert q*q >= 18*t
            if (a+(35-m)*q)**2 < 18*32**2*t:
                special.append((m,a,b,q,t))
            for n in range(max(5, m), 36):
                x, y = a+(n-m)*q, b+(n-m)*t
                tests += 1
                if x*x < comb(n, 2)*y:
                    assert (n, m, b, q, t, y) == (35, 6, 4, 6, 2, 62)
                    exceptions.append((a, x, canonical(g, [tuple(range(6))])))
    square = [{1,3,4}, {0,2,5}, {1,3}, {0,2}, {0}, {1}]
    cycle = [{1,5,3}, {0,2}, {1,3}, {2,4,0}, {3,5}, {4,0}]
    assert sorted(exceptions) == [(16, 190, canonical(square, [tuple(range(6))])),
                                  (18, 192, canonical(cycle, [tuple(range(6))]))]
    assert tests == 68173
    assert sorted(special) == [(6,16,4,6,2), (8,56,26,12,8)]
    print("Profiles below the stronger bound at 35:", sorted(special))
    print("Small-component inequalities:", tests)
    print("Exceptions at n = 35: square with adjacent leaves, hexagon with a diameter")


def completions():
    # Order and twin pairs in each nontrivial component with no eligible edge.
    pieces = [(k, comb(k, 2)) for k in range(2, 5)]
    pieces += [(a+b, comb(a, 2)+comb(b, 2)) for a in range(1, 4)
               for b in range(max(a, 2), 4)]

    def costs(order, start=0):
        yield comb(order, 2)  # remaining vertices are isolated
        for i in range(start, len(pieces)):
            size, cost = pieces[i]
            if size <= order:
                for rest in costs(order-size, i):
                    yield cost + rest

    all_costs = list(costs(29))
    assert [all_costs.count(d) for d in (10, 11, 12)] == [4, 9, 25]
    print("Types with 10, 11 and 12 twin pairs:", 4, 9, 25)
    assert min(all_costs) == 10 and sum(c <= 12 for c in all_costs) == 38
    for loss in all_costs:
        assert 192**2 >= (595-loss)*62
        assert (190**2 < (595-loss)*62) == (loss <= 12)
    print("Minimum twin loss:", min(all_costs))
    print("Failing isomorphism types:", sum(c <= 12 for c in all_costs))



def maximizers(limit=150):
    """Minimize the twin count by exterior order, counting all ties."""
    # Distinct nontrivial types, each available with arbitrary multiplicity.
    pieces = [(k, comb(k, 2)) for k in range(2, 5)]
    pieces += [(a+b, comb(a, 2)+comb(b, 2)) for a in range(1, 4)
               for b in range(max(a, 2), 4)]
    # Before adding any nontrivial component the only choice is all isolates.
    best = [(comb(k, 2), 1) for k in range(limit-5)]
    for size, cost in pieces:
        for k in range(size, len(best)):
            low, count = best[k]
            base, ways = best[k-size]
            if base + cost < low:
                best[k] = (base + cost, ways)
            elif base + cost == low:
                best[k] = (low, count + ways)
    for n in range(35, limit+1):
        assert best[n-6] == ((n-5)//3, (2, 1, 4)[n % 3]), (n, best[n-6])


def witness():
    g = [set() for _ in range(35)]
    edges = [(0,1),(1,2),(2,3),(3,0),(0,4),(1,5),(33,34)]
    for i in range(6, 33, 3):
        edges.extend([(i,i+1),(i+1,i+2)])
    for u, v in edges:
        g[u].add(v)
        g[v].add(u)
    assert max(map(len, g)) == 3
    V = set(range(35))
    counts = []
    for k in range(5):
        total = 0
        for W in combinations(V, k):
            white = set(W)
            while white:
                for v in V - white:
                    targets = white - g[v]
                    if len(targets) == 1:
                        white -= targets
                        break
                else:
                    break
            total += not white
        counts.append(total)
    assert counts == [1, 35, 585, 190, 62]
    print("Witness:", counts)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable Python assertions.")
    arithmetic()
    components()
    completions()
    maximizers()
    witness()
