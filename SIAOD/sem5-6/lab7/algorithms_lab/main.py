import matplotlib.pyplot as plt

from utils import *

from task1 import brute_force
from task2 import genetic_algorithm
from task3 import ant_colony
from task4 import simulated_annealing
from task5 import compare_algorithms


distances_8 = build_distance_matrix(cities_8)
distances_20 = build_distance_matrix(cities_20)

datasets = [
    ("8 городов", distances_8),
    ("20 городов", distances_20)
]

seed = None


print("\n--- Задание 1 ---")

exact_route_8, exact_length_8, cycles_8 = brute_force(distances_8)

print(
    f"\nПолный цикл для 8 городов: {route_length(list(range(8)), distances_8):.6f}"
    f"\nОптимальный маршрут для 8 городов:"
    f"\nМаршрут: {exact_route_8}"
    f"\nМинимальная длина: {exact_length_8:.6f}"
    f"\nЦиклы: {cycles_8}"
    f"\nПроверка валидности: {validate_route(exact_route_8, 8)}"
)


print("\n--- Задание 2 ---")

for name, distances in datasets:
    best_route, best_length, best_history, mean_history, evaluations = (
        genetic_algorithm(distances, seed=seed)
    )

    print(
        f"\n{name}:"
        f"\nМаршрут: {best_route}"
        f"\nДлина: {best_length:.6f}"
        f"\nПроверка валидности: {validate_route(best_route, len(distances))}"
        f"\nВычислений: {evaluations}"
    )

    if len(distances) == 8:
        deviation = (best_length - exact_length_8) / exact_length_8 * 100
        print(f"Отклонение от оптимума: {deviation:.4f}%")

    plt.figure()
    plt.plot(best_history, label="Лучшая")
    plt.plot(mean_history, label="Средняя")
    plt.title(f"Генетический алгоритм ({name})")
    plt.xlabel("Поколение")
    plt.ylabel("Длина маршрута")
    plt.legend()
    plt.grid(True)
    plt.show()


print("\n--- Задание 3 ---")

for name, distances in datasets:
    best_route, best_length, best_history, evaluations = (
        ant_colony(distances, seed=seed)
    )

    print(
        f"\n{name}:"
        f"\nМаршрут: {best_route}"
        f"\nДлина: {best_length:.6f}"
        f"\nПроверка валидности: {validate_route(best_route, len(distances))}"
        f"\nВычислений: {evaluations}"
    )

    plt.figure()
    plt.plot(best_history, label="Лучшая")
    plt.title(f"Муравьиный алгоритм ({name})")
    plt.xlabel("Итерация")
    plt.ylabel("Длина маршрута")
    plt.legend()
    plt.grid(True)
    plt.show()


print("\n--- Задание 4 ---")

for name, distances in datasets:
    best_route, best_length, current_history, best_history, evaluations = (
        simulated_annealing(distances, seed=seed)
    )

    print(
        f"\n{name}:"
        f"\nМаршрут: {best_route}"
        f"\nДлина: {best_length:.6f}"
        f"\nПроверка валидности: {validate_route(best_route, len(distances))}"
        f"\nВычислений: {evaluations}"
    )

    plt.figure()
    plt.plot(current_history, label="Текущая")
    plt.plot(best_history, label="Лучшая")
    plt.title(f"Имитация отжига ({name})")
    plt.xlabel("Шаг")
    plt.ylabel("Длина маршрута")
    plt.legend()
    plt.grid(True)
    plt.show()


print("\n--- Задание 5 ---")

compare_algorithms(distances_8, distances_20, cities_20)