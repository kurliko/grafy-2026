import random
import sys

import matplotlib.pyplot as plt

from zestaw_1.zadanie_3 import possible_edges
from zestaw_4.digraph import Digraph, draw_digraph

N = 3

def random_layers(n=N):
    if n < 2:
        raise ValueError("liczba warstw pośrednich musi wynosić co najmniej 2")

    layers = [[0]] # źrodlo
    next_vertex = 1
    for _ in range(n):
        size = random.randint(2, n)
        layers.append(list(range(next_vertex, next_vertex + size)))
        next_vertex += size
    layers.append([next_vertex]) # ujscie
    return layers


def connect_layers(layers):
    n = sum(len(layer) for layer in layers)
    adjacency_list = [[] for _ in range(n)]

    for left, right in zip(layers, layers[1:]):
        reached = set()
        for u in left:
            v = random.choice(right)
            adjacency_list[u].append(v)
            reached.add(v)

        for v in right:
            if v not in reached:
                u = random.choice(left)
                adjacency_list[u].append(v)

    return Digraph(adjacency_list)


def add_random_arcs(g, count=2*N):
    n = len(g.adjacency_list)
    s, t = 0, n - 1
    edges = set(g.edges())
    pairs = []
    for u, v in possible_edges(n):
        if (u, v) not in edges and (v, u) not in edges:
            pairs.append((u, v))

    for u, v in random.sample(pairs, count):
        if u != s and v != t and random.choice([False, True]): # jesli nie jest zrodlem/ujsciem to losujemy czy zamienic kierunek
            u, v = v, u
        g.adjacency_list[u].append(v)


def random_flow_network(n):
    layers = random_layers(n)
    g = connect_layers(layers)
    add_random_arcs(g, 2 * n)

    size = len(g.adjacency_list)
    c = [[0] * size for _ in range(size)]
    for u, v in g.edges():
        c[u][v] = random.randint(1, 10)
    return g, c, layers


def draw_flow_network(g, c, layers):
    positions = [None] * len(g.adjacency_list)
    for x, layer in enumerate(layers):
        center = (len(layer) - 1) / 2
        for i, u in enumerate(layer):
            positions[u] = (x, center - i)
    return draw_digraph(g, c, positions=positions)

if __name__ == "__main__":
    if len(sys.argv) > 2:
        sys.exit("Podaj N (liczbę warstw pośrednich).")
    try:
        n = int(sys.argv[1]) if len(sys.argv) == 2 else N
        g, c, layers = random_flow_network(n)
    except ValueError as error:
        sys.exit(str(error))

    draw_flow_network(g, c, layers)
    plt.show()
