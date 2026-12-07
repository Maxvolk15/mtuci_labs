import time
import matplotlib.pyplot as plt

from task1 import brute_force
from task2 import genetic_algorithm
from task3 import ant_colony
from task4 import simulated_annealing


def run_experiments(algorithm, distances, seeds=range(10), exact_length=None):
    lengths = []
    times = []
    routes = []

    for seed in seeds:
        start_time = time.perf_counter()
        result = algorithm(distances, seed=seed)
        elapsed = time.perf_counter() - start_time

        routes.append(result[0])
        lengths.append(result[1])
        times.append(elapsed)

    best_index = min(range(len(lengths)), key=lengths.__getitem__)
    best_length = lengths[best_index]
    mean_length = sum(lengths) / len(lengths)
    worst_length = max(lengths)
    mean_time = sum(times) / len(times)

    mean_deviation = None
    if exact_length is not None:
        deviations = [
            (length - exact_length) / exact_length * 100
            for length in lengths
        ]
        mean_deviation = sum(deviations) / len(deviations)

    return (
        best_length,
        mean_length,
        worst_length,
        mean_time,
        mean_deviation,
        routes[best_index]
    )


def plot_best_routes(cities, best_results):
    _, axes = plt.subplots(1, 3, figsize=(15, 5))

    for ax, (name, route, length) in zip(axes, best_results):
        closed_route = route + [route[0]]
        xs = [cities[i][0] for i in closed_route]
        ys = [cities[i][1] for i in closed_route]

        ax.plot(xs, ys, '-o')

        for i, (x, y) in enumerate(cities):
            ax.annotate(str(i), (x + 1, y + 1))

        ax.set_title(f"{name}\nДлина: {length:.4f}")
        ax.set_xlabel("x")
        ax.set_ylabel("y")
        ax.grid(True)

    plt.tight_layout()
    plt.show()


def compare_algorithms(distances_8, distances_20, cities_20):
    algorithms = [
        ("Генетический", genetic_algorithm),
        ("Муравьиный", ant_colony),
        ("Имитация отжига", simulated_annealing)
    ]

    print("\nРезультаты для 8 городов:")

    start_time = time.perf_counter()
    _, exact_length, _ = brute_force(distances_8)
    brute_time = time.perf_counter() - start_time

    print(
        f"\nПолный перебор:"
        f"\nЛучшая длина: {exact_length:.6f}"
        f"\nСредняя длина: {exact_length:.6f}"
        f"\nХудшая длина: {exact_length:.6f}"
        f"\nСреднее время, с: {brute_time:.6f}"
        f"\nСреднее отклонение, %: 0.0000"
    )

    for name, algorithm in algorithms:
        best_length, mean_length, worst_length, mean_time, mean_deviation, _ = (
            run_experiments(algorithm, distances_8, exact_length=exact_length)
        )

        print(
            f"\n{name}:"
            f"\nЛучшая длина: {best_length:.6f}"
            f"\nСредняя длина: {mean_length:.6f}"
            f"\nХудшая длина: {worst_length:.6f}"
            f"\nСреднее время, с: {mean_time:.6f}"
            f"\nСреднее отклонение, %: {mean_deviation:.4f}"
        )

    print("\nРезультаты для 20 городов:")

    best_results_20 = []

    for name, algorithm in algorithms:
        best_length, mean_length, worst_length, mean_time, _, best_route = (
            run_experiments(algorithm, distances_20)
        )

        best_results_20.append((name, best_route, best_length))

        print(
            f"\n{name}:"
            f"\nЛучшая длина: {best_length:.6f}"
            f"\nСредняя длина: {mean_length:.6f}"
            f"\nХудшая длина: {worst_length:.6f}"
            f"\nСреднее время, с: {mean_time:.6f}"
        )

    plot_best_routes(cities_20, best_results_20)