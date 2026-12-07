import random
from utils import route_length


def build_ant_route(distances, pheromone, alpha, beta):
    n = len(distances)

    start = random.randrange(n)
    route = [start]
    visited = {start}

    for _ in range(n - 1):
        current = route[-1]

        candidates = [j for j in range(n) if j not in visited]

        weights = [
            pheromone[current][j] ** alpha / distances[current][j] ** beta
            for j in candidates
        ]

        next_city = random.choices(candidates, weights=weights)[0]

        route.append(next_city)
        visited.add(next_city)

    return route


def ant_colony(
    distances, ants=20, iterations=200, alpha=1, beta=2, rho=0.3, q=100, seed=None
):
    if seed is not None:
        random.seed(seed)

    n = len(distances)

    pheromone = [
        [0.0 if i == j else 1.0 for j in range(n)]
        for i in range(n)
    ]

    best_route = None
    best_length = float('inf')
    best_history = []
    evaluations = 0

    for _ in range(iterations):
        routes = [
            build_ant_route(distances, pheromone, alpha, beta)
            for _ in range(ants)
        ]

        lengths = [route_length(route, distances) for route in routes]

        evaluations += ants

        best_index = min(range(ants), key=lengths.__getitem__)

        if lengths[best_index] < best_length:
            best_route = routes[best_index].copy()
            best_length = lengths[best_index]

        best_history.append(best_length)

        for i in range(n):
            for j in range(n):
                if i != j:
                    pheromone[i][j] *= 1 - rho

        for route, length in zip(routes, lengths):
            deposit = q / length

            for i in range(n):
                city1 = route[i]
                city2 = route[(i + 1) % n]

                pheromone[city1][city2] += deposit
                pheromone[city2][city1] += deposit

    return best_route, best_length, best_history, evaluations