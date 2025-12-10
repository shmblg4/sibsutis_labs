"""
Модуль для генерации тестовых графов с валидной раскраской.
Используется для создания примеров входных файлов.
"""

import random
from graph import Graph


def generate_test_graph(n, k, filename, edge_probability=0.3):
    """
    Генерация тестового графа с валидной k-раскраской.
    
    Создаёт граф с n вершинами и случайными рёбрами, затем генерирует
    валидную k-раскраску, гарантируя, что смежные вершины имеют разные цвета.
    
    Args:
        n (int): Количество вершин (должно быть >= k)
        k (int): Количество цветов для раскраски
        filename (str): Имя файла для сохранения графа
        edge_probability (float): Вероятность добавления ребра между двумя вершинами
                                 (по умолчанию 0.3)
    
    Raises:
        ValueError: Если n < k или другие некорректные параметры
    """
    if n < k:
        raise ValueError(f"Количество вершин ({n}) должно быть >= количества цветов ({k})")
    
    if n < 1 or n >= 1001:
        raise ValueError(f"Количество вершин должно быть от 1 до 1000")
    
    if k < 1:
        raise ValueError("Количество цветов должно быть >= 1")
    
    # Создаём граф
    graph = Graph(n)
    
    # Генерируем рёбра случайным образом
    # Для каждой пары вершин добавляем ребро с вероятностью edge_probability
    edges_added = 0
    for u in range(1, n + 1):
        for v in range(u + 1, n + 1):
            if random.random() < edge_probability:
                graph.add_edge(u, v)
                edges_added += 1
    
    # Генерируем валидную k-раскраску
    # Используем жадный алгоритм: для каждой вершины выбираем минимальный цвет,
    # который не используется соседями
    colors = [0] * n
    adjacency_list = {i: [] for i in range(1, n + 1)}
    
    # Строим список смежности
    for u, v in graph.get_edges():
        adjacency_list[u].append(v)
        adjacency_list[v].append(u)
    
    # Раскрашиваем вершины
    for vertex in range(1, n + 1):
        # Находим цвета, используемые соседями
        used_colors = set()
        for neighbor in adjacency_list[vertex]:
            if colors[neighbor - 1] != 0:  # Если сосед уже раскрашен
                used_colors.add(colors[neighbor - 1])
        
        # Выбираем минимальный доступный цвет
        for color in range(1, k + 1):
            if color not in used_colors:
                colors[vertex - 1] = color
                break
        
        # Если не удалось найти цвет (не должно произойти при правильных параметрах)
        if colors[vertex - 1] == 0:
            # Используем случайный цвет из доступных
            available_colors = [c for c in range(1, k + 1) if c not in used_colors]
            if available_colors:
                colors[vertex - 1] = random.choice(available_colors)
            else:
                # Если нет доступных цветов, используем цвет по модулю k
                colors[vertex - 1] = ((vertex - 1) % k) + 1
    
    # Проверяем корректность раскраски
    if not graph.is_valid_coloring(colors):
        # Если раскраска некорректна, пытаемся исправить
        # Используем более простой подход: равномерное распределение цветов
        colors = [((i - 1) % k) + 1 for i in range(1, n + 1)]
        
        # Если и это не работает, создаём граф без рёбер между вершинами одного цвета
        # Пересоздаём граф с учётом раскраски
        graph = Graph(n)
        for u in range(1, n + 1):
            for v in range(u + 1, n + 1):
                if colors[u - 1] != colors[v - 1] and random.random() < edge_probability:
                    graph.add_edge(u, v)
    
    # Сохраняем граф в файл
    with open(filename, 'w', encoding='utf-8') as f:
        # Первая строка: n m
        m = graph.get_edge_count()
        f.write(f"{n} {m}\n")
        
        # Рёбра графа
        for u, v in graph.get_edges():
            f.write(f"{u} {v}\n")
        
        # Цвета вершин
        color_str = ' '.join(str(c) for c in colors)
        f.write(f"{color_str}\n")
    
    print(f"Граф успешно сгенерирован и сохранён в '{filename}'")
    print(f"Параметры: {n} вершин, {m} рёбер, {k} цветов")


def generate_simple_example():
    """
    Генерация простого примера графа для демонстрации.
    Создаёт треугольник (3 вершины, 3 ребра) с 3-раскраской.
    """
    generate_test_graph(3, 3, "example_simple.txt", edge_probability=1.0)


def generate_medium_example():
    """
    Генерация среднего примера графа.
    Создаёт граф с 10 вершинами и 3-раскраской.
    """
    generate_test_graph(10, 3, "example_medium.txt", edge_probability=0.4)


if __name__ == "__main__":
    # Генерируем примеры при запуске модуля
    print("Генерация примеров графов...")
    generate_simple_example()
    generate_medium_example()
    print("Готово!")

