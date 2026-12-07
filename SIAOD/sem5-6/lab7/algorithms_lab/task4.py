import math
import random
from utils import generate_route, route_length


def two_opt(route):
    n = len(route)

    while True:
        a, b = sorted(random.sample(range(n), 2))

        if b - a < n - 2:
            break

    candidate = route.copy()
    candidate[a:b + 1] = reversed(candidate[a:b + 1])

    return candidate


def simulated_annealing(distances, t0=50, alpha=0.998, steps=3999, seed=None):
    if seed is not None:
        random.seed(seed)

    n = len(distances)

    current_route = generate_route(n)
    current_length = route_length(current_route, distances)

    best_route = current_route.copy()
    best_length = current_length

    current_history = [current_length]
    best_history = [best_length]

    temperature = t0
    evaluations = 1

    for _ in range(steps):
        candidate = two_opt(current_route)
        new_length = route_length(candidate, distances)

        evaluations += 1

        delta = new_length - current_length

        if delta <= 0 or random.random() < math.exp(-delta / temperature):
            current_route = candidate
            current_length = new_length

            if current_length < best_length:
                best_route = current_route.copy()
                best_length = current_length

        temperature *= alpha

        current_history.append(current_length)
        best_history.append(best_length)

    return best_route, best_length, current_history, best_history, evaluations