import sys
from collections import deque
from pathlib import Path

import matplotlib.pyplot as plt

from zestaw_1.wczytywanie import read_matrix_file
from zestaw_3.zadanie_2 import init, path_to
from zestaw_4.digraph import Digraph
from zestaw_5.zadanie_1 import draw_flow_network, random_flow_network


def residual_network(g, c, f):
    n = len(g.adjacency_list)
    cf = [[0] * n for _ in range(n)]
    adjacency_list = [[] for _ in range(n)]

    for u, v in g.edges():
        cf[u][v] = c[u][v] - f[u][v]
        cf[v][u] = f[u][v]
        if cf[u][v] > 0:
            adjacency_list[u].append(v)
        if cf[v][u] > 0:
            adjacency_list[v].append(u)

    return Digraph(adjacency_list), cf


def bfs(gf, s, t):
    ds, ps = init(gf, s)
    queue = deque([s])

    while queue:
        u = queue.popleft()
        for v in gf.adjacency_list[u]:
            if ds[v] == float("inf"):
                ds[v] = ds[u] + 1
                ps[v] = u
                if v == t:
                    return path_to(ps, s, t)
                queue.append(v)
    return None


def augment_flow(c, f, cf, path):
    path_arcs = list(zip(path, path[1:]))
    delta = min(cf[u][v] for u, v in path_arcs)

    for u, v in path_arcs:
        if c[u][v] > 0:
            f[u][v] += delta
        else:
            f[v][u] -= delta

    return delta


def ford_fulkerson(g, c, s, t):
    n = len(g.adjacency_list)
    f = [[0] * n for _ in range(n)]
    value = 0

    while True:
        gf, cf = residual_network(g, c, f)
        path = bfs(gf, s, t)
        if path is None:
            return f, value
        value += augment_flow(c, f, cf, path)


def read_flow_network(path):
    rows = read_matrix_file(path)
    if not rows:
        raise ValueError("Plik z siecią jest pusty.")

    sizes, *c = rows
    n = sum(sizes)
    if len(sizes) < 2 or sizes[0] != 1 or sizes[-1] != 1 or min(sizes) < 1:
        raise ValueError("Podaj dodatnie rozmiary warstw, po jednym wierzchołku na obu końcach.")
    if len(c) != n or any(len(row) != n for row in c):
        raise ValueError(f"Macierz przepustowości musi mieć rozmiar {n} × {n}.")
    if any(capacity < 0 for row in c for capacity in row):
        raise ValueError("Przepustowości muszą być nieujemne.")

    g = Digraph.from_adjacency_matrix([[int(capacity > 0) for capacity in row] for row in c])
    if any(u == v or v == 0 or u == n - 1 or c[v][u] for u, v in g.edges()):
        raise ValueError("Sieć zawiera pętlę, łuk o złym zwrocie przy źródle lub ujściu albo dwa przeciwne łuki.")

    layers = []
    start = 0
    for size in sizes:
        layers.append(list(range(start, start + size)))
        start += size
    return g, c, layers


if __name__ == "__main__":
    if len(sys.argv) > 2:
        sys.exit("Podaj opcjonalnie N (liczbę warstw pośrednich).")
    try:
        if len(sys.argv) == 1:
            path = Path(__file__).with_name("dane") / "siec.txt"
            g, c, layers = read_flow_network(path)
        else:
            g, c, layers = random_flow_network(int(sys.argv[1]))
    except (OSError, ValueError) as error:
        sys.exit(str(error))

    s = layers[0][0]
    t = layers[-1][0]
    f, value = ford_fulkerson(g, c, s, t)
    print(f"Maksymalny przepływ = {value}")

    labels = [[""] * len(c) for _ in c]
    for u, v in g.edges():
        labels[u][v] = f"{f[u][v]}/{c[u][v]}"
    draw_flow_network(g, labels, layers)
    plt.show()
