import math
import random

cities_8 = [
    (5, 90), (35, 95), (80, 90), (95, 55),
    (80, 10), (30, 5), (5, 40), (50, 50)
]

cities_20 = [
    (5, 90), (35, 95), (70, 90), (95, 80),
    (85, 60), (98, 35), (85, 5), (60, 2),
    (35, 15), (8, 5), (2, 40), (18, 60),
    (46, 70), (62, 40), (40, 35), (18, 25),
    (60, 18), (75, 72), (30, 82), (50, 53)
]


def build_distance_matrix(cities):
    return [
        [math.hypot(x1 - x2, y1 - y2) for x2, y2 in cities]
        for x1, y1 in cities
    ]


def route_length(route, distances):
    return sum(
        distances[route[i]][route[(i + 1) % len(route)]]
        for i in range(len(route))
    )
    


def generate_route(n):
    return random.sample(range(n), n)


def validate_route(route, n):
    return len(route) == n and set(route) == set(range(n))
