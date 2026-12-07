import itertools
from utils import route_length


def brute_force(distances):
    n = len(distances)
    best_route = None
    best_length = float('inf')
    cycles = 0

    for tail in itertools.permutations(range(1, n)):
        route = [0, *tail]

        if route[1] < route[-1]:
            cycles += 1
            length = route_length(route, distances)

            if length < best_length:
                best_route = route
                best_length = length

    return best_route, best_length, cycles