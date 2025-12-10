"""
Модуль для парсинга файлов с описанием графа и раскраски вершин.
Поддерживает формат варианта 1: граф + цвета вершин.
"""

from graph import Graph


def parse_graph_file(filename):
    """
    Парсинг файла с описанием графа и раскраской вершин (вариант 1).
    
    Формат файла:
    - Первая строка: n m (количество вершин и рёбер)
    - Следующие m строк: u v (рёбра графа)
    - Последняя строка: c1 c2 ... cn (цвета вершин 1..n)
    
    Args:
        filename (str): Путь к файлу с описанием графа
        
    Returns:
        tuple: (Graph, list) - объект графа и список цветов вершин
               colors[i] - цвет вершины i+1
        
    Raises:
        FileNotFoundError: Если файл не найден
        ValueError: Если формат файла некорректен
    """
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            lines = [line.strip() for line in f.readlines() if line.strip()]
    except FileNotFoundError:
        raise FileNotFoundError(f"Файл '{filename}' не найден")
    
    if len(lines) < 2:
        raise ValueError("Файл должен содержать как минимум 2 строки")
    
    # Парсинг первой строки: n m
    try:
        n, m = map(int, lines[0].split())
    except ValueError:
        raise ValueError("Первая строка должна содержать два целых числа: n m")
    
    if n < 1 or n >= 1001:
        raise ValueError(f"Количество вершин n должно быть от 1 до 1000, получено: {n}")
    
    if m < 0 or m > n * n:
        raise ValueError(f"Количество рёбер m должно быть от 0 до {n*n}, получено: {m}")
    
    if len(lines) < m + 2:
        raise ValueError(f"Файл должен содержать {m + 2} строк (n m, m рёбер, цвета), "
                        f"получено: {len(lines)}")
    
    # Создание графа
    graph = Graph(n)
    
    # Парсинг рёбер
    for i in range(1, m + 1):
        try:
            parts = lines[i].split()
            if len(parts) != 2:
                raise ValueError(f"Строка {i+1} должна содержать два числа")
            u, v = map(int, parts)
            graph.add_edge(u, v)
        except ValueError as e:
            raise ValueError(f"Ошибка при парсинге ребра в строке {i+1}: {e}")
    
    # Парсинг цветов вершин (последняя строка)
    try:
        color_parts = lines[m + 1].split()
        if len(color_parts) != n:
            raise ValueError(f"Ожидается {n} цветов, получено {len(color_parts)}")
        colors = [int(c) for c in color_parts]
    except ValueError as e:
        raise ValueError(f"Ошибка при парсинге цветов вершин: {e}")
    
    # Проверка корректности раскраски
    if not graph.is_valid_coloring(colors):
        raise ValueError("Раскраска графа некорректна: найдены смежные вершины с одинаковым цветом")
    
    return graph, colors

