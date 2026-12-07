import random
from utils import generate_route, route_length


def order_crossover(parent1, parent2):
    n = len(parent1)
    a, b = sorted(random.sample(range(n), 2))

    child = [None] * n
    child[a:b + 1] = parent1[a:b + 1]

    used = set(child[a:b + 1])

    fill = [
        city for city in parent2[b + 1:] + parent2[:b + 1]
        if city not in used
    ]

    positions = list(range(b + 1, n)) + list(range(a))

    for index, city in zip(positions, fill):
        child[index] = city

    return child


def genetic_algorithm(
    distances, size=40, generations=99, p_c=0.9, p_m=0.2, k=3, elite=2, seed=None
):
    if seed is not None:
        random.seed(seed)

    n = len(distances)

    population = [generate_route(n) for _ in range(size)]
    lengths = [route_length(route, distances) for route in population]

    evaluations = size

    best_index = min(range(size), key=lengths.__getitem__)
    best_route = population[best_index].copy()
    best_length = lengths[best_index]

    best_history = [best_length]
    mean_history = [sum(lengths) / size]

    for _ in range(generations):
        order = sorted(range(size), key=lengths.__getitem__)

        next_population = [
            population[i].copy() for i in order[:elite]
        ]

        while len(next_population) < size:
            parent1 = population[
                min(random.sample(range(size), k), key=lengths.__getitem__)
            ]

            parent2 = population[
                min(random.sample(range(size), k), key=lengths.__getitem__)
            ]

            child = (
                order_crossover(parent1, parent2)
                if random.random() < p_c
                else parent1.copy()
            )

            if random.random() < p_m:
                i, j = random.sample(range(n), 2)
                child[i], child[j] = child[j], child[i]

            next_population.append(child)

        population = next_population
        lengths = [route_length(route, distances) for route in population]

        evaluations += size

        best_index = min(range(size), key=lengths.__getitem__)

        if lengths[best_index] < best_length:
            best_route = population[best_index].copy()
            best_length = lengths[best_index]

        best_history.append(lengths[best_index])
        mean_history.append(sum(lengths) / size)

    return best_route, best_length, best_history, mean_history, evaluations