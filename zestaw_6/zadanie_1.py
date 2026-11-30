import random
from pathlib import Path

from zestaw_4.digraph import digraph_from_encoding


D = 0.15


def pagerank_random_walk(g, steps):
    adjacency_list = g.adjacency_list
    n = len(adjacency_list)
    if not n or not all(adjacency_list):
        raise ValueError("Digraf musi mieć co najmniej jeden wierzchołek, a każdy wierzchołek musi mieć łuk wyjściowy.")
    if steps < 1:
        raise ValueError("Liczba kroków musi być dodatnia.")

    visits = [0] * n
    v = 0

    for _ in range(steps):
        if random.random() < D:
            v = random.randrange(n)
        else:
            v = random.choice(adjacency_list[v])
        visits[v] += 1

    return [count / steps for count in visits]


def transition_matrix(g):
    adjacency_list = g.adjacency_list
    n = len(adjacency_list)
    if not n or not all(adjacency_list):
        raise ValueError(
            "Digraf musi mieć co najmniej jeden wierzchołek, "
            "a każdy wierzchołek musi mieć łuk wyjściowy."
        )

    teleport_probability = D / n
    P = [[teleport_probability] * n for _ in range(n)]
    for i, neighbors in enumerate(adjacency_list):
        for j in neighbors:
            P[i][j] += (1 - D) / len(neighbors)

    return P


def one_step(p, P):
    n = len(p)
    p_next = [0.0] * n
    for j in range(n):
        for i in range(n):
            p_next[j] += p[i] * P[i][j]
    return p_next


def pagerank_power(g):
    P = transition_matrix(g)
    n = len(P)
    p = [1 / n] * n

    while True:
        p_next = one_step(p, P)
        difference = sum(abs(p_next[i] - p[i]) for i in range(n))
        if difference < 1e-8:
            return p_next
        p = p_next


if __name__ == "__main__":
    path = Path(__file__).with_name("dane") / "lista.txt"
    g = digraph_from_encoding("lista", str(path))
    walk_scores = pagerank_random_walk(g, 1_000_000)
    power_scores = pagerank_power(g)

    for title, scores in [("Błądzenie przypadkowe", walk_scores), ("Metoda potęgowa", power_scores)]:
        print(title)
        ranking = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
        for i in ranking:
            print(f"{i + 1} ==> PageRank = {scores[i]:.6f}")
        print()

    max_difference = max(abs(walk - power) for walk, power in zip(walk_scores, power_scores))
    print(f"Największa różnica PageRank: {max_difference:.6f}")
