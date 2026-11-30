import random
from math import exp, hypot
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from numba import njit
from numba.extending import register_jitable
from tqdm import tqdm, trange

from zestaw_1.wczytywanie import read_matrix_file


@register_jitable
def cycle_length(points, cycle):
    length = 0.0
    for i in range(len(cycle)):
        u = cycle[i - 1]
        v = cycle[i]
        x_u, y_u = points[u]
        x_v, y_v = points[v]
        length += hypot(x_u - x_v, y_u - y_v)
    return length


@register_jitable
def two_opt(cycle, i, j):
    new_cycle = cycle.copy()
    segment = cycle[i + 1 : j + 1]
    new_cycle[i + 1 : j + 1] = segment[::-1]
    return new_cycle


@register_jitable
def random_edge_pair(n):
    if n < 4:
        raise ValueError("Cykl musi mieć co najmniej cztery krawędzie.")

    while True:
        i = random.randrange(n)
        j = random.randrange(n)
        if i > j:
            i, j = j, i
        if j - i > 1 and (i, j) != (0, n - 1):
            return i, j


@register_jitable
def propose_move(points, cycle):
    i, j = random_edge_pair(len(cycle))
    candidate = two_opt(cycle, i, j)
    delta = cycle_length(points, candidate) - cycle_length(points, cycle)
    return candidate, delta


@register_jitable
def accept_move(delta, temperature):
    if delta <= 0:
        return True

    probability = exp(-delta / temperature)
    return random.random() < probability


@register_jitable
def try_move(points, cycle, temperature):
    candidate, delta = propose_move(points, cycle)
    if accept_move(delta, temperature):
        return candidate
    return cycle


@njit
def _seed_numba(seed):
    random.seed(seed)


@njit
def _run_moves(points, cycle, temperature, steps):
    for _ in range(steps):
        cycle = try_move(points, cycle, temperature)
    return cycle


def run_with_temp(points, cycle, temperature, steps):
    if steps <= 0:
        return cycle
    if len(cycle) < 4:
        raise ValueError("Cykl musi mieć co najmniej cztery krawędzie.")

    points_array = np.asarray(points, dtype=np.float64)
    cycle_array = np.asarray(cycle, dtype=np.int64)
    _seed_numba(random.getrandbits(32))

    batch_size = 5_000
    for start in range(0, steps, batch_size):
        batch = min(batch_size, steps - start)
        cycle_array = _run_moves(points_array, cycle_array, temperature, batch)

    return cycle_array.tolist()


def simulate(points, steps):
    cycle = list(range(len(points)))
    for i in trange(100, 1, -1):
        temperature = 0.001 * i**2
        cycle = run_with_temp(points, cycle, temperature, steps)
    return cycle


def draw_cycle(points, cycle):
    closed_cycle = cycle + [cycle[0]]
    xs = [points[i][0] for i in closed_cycle]
    ys = [points[i][1] for i in closed_cycle]

    _, ax = plt.subplots()
    ax.plot(xs, ys, marker="o", markersize=3)
    ax.set_aspect("equal")
    ax.set_xlabel("x")
    ax.set_ylabel("y")


if __name__ == "__main__":
    path = Path(__file__).with_name("dane") / "xqf131.dat"
    points = read_matrix_file(path)
    start_cycle = list(range(len(points)))
    cycle = simulate(points, steps=100_000)

    print(f"Długość cyklu startowego: {cycle_length(points, start_cycle):.3f}")
    print(f"Długość znalezionego cyklu: {cycle_length(points, cycle):.3f}")

    draw_cycle(points, cycle)
    plt.show()
