"""
Модуль для представления графа и работы с раскраской вершин.
"""


class Graph:
    """
    Класс для представления неориентированного графа.
    Поддерживает добавление рёбер и проверку корректности раскраски.
    """
    
    def __init__(self, n):
        """
        Инициализация графа с n вершинами.
        
        Args:
            n (int): Количество вершин в графе (вершины нумеруются от 1 до n)
        """
        self.n = n
        self.adjacency_list = {i: [] for i in range(1, n + 1)}
        self.edges = []
    
    def add_edge(self, u, v):
        """
        Добавление неориентированного ребра между вершинами u и v.
        
        Args:
            u (int): Номер первой вершины
            v (int): Номер второй вершины
            
        Raises:
            ValueError: Если номера вершин выходят за допустимые границы
        """
        if u < 1 or u > self.n or v < 1 or v > self.n:
            raise ValueError(f"Номера вершин должны быть от 1 до {self.n}")
        
        if u == v:
            raise ValueError("Петли не допускаются")
        
        # Добавляем ребро в список смежности обеих вершин
        if v not in self.adjacency_list[u]:
            self.adjacency_list[u].append(v)
        if u not in self.adjacency_list[v]:
            self.adjacency_list[v].append(u)
        
        # Добавляем ребро в список рёбер (храним в отсортированном виде)
        edge = tuple(sorted([u, v]))
        if edge not in self.edges:
            self.edges.append(edge)
    
    def get_edges(self):
        """
        Получение списка всех рёбер графа.
        
        Returns:
            list: Список кортежей (u, v), где u < v
        """
        return self.edges.copy()
    
    def get_neighbors(self, vertex):
        """
        Получение списка соседей заданной вершины.
        
        Args:
            vertex (int): Номер вершины
            
        Returns:
            list: Список номеров соседних вершин
        """
        if vertex < 1 or vertex > self.n:
            raise ValueError(f"Номер вершины должен быть от 1 до {self.n}")
        
        return self.adjacency_list[vertex].copy()
    
    def is_valid_coloring(self, colors):
        """
        Проверка корректности раскраски графа.
        Раскраска считается корректной, если никакие две смежные вершины
        не имеют одинакового цвета.
        
        Args:
            colors (dict or list): Раскраска вершин.
                Если dict: ключи - номера вершин (1..n), значения - цвета
                Если list: colors[i] - цвет вершины i+1
        
        Returns:
            bool: True, если раскраска корректна, False иначе
        """
        # Преобразуем список в словарь для единообразной обработки
        if isinstance(colors, list):
            if len(colors) != self.n:
                return False
            color_dict = {i + 1: colors[i] for i in range(self.n)}
        else:
            color_dict = colors
        
        # Проверяем, что все вершины имеют цвет
        if len(color_dict) != self.n:
            return False
        
        # Проверяем каждое ребро
        for u, v in self.edges:
            if color_dict[u] == color_dict[v]:
                return False
        
        return True
    
    def get_vertex_count(self):
        """
        Получение количества вершин в графе.
        
        Returns:
            int: Количество вершин
        """
        return self.n
    
    def get_edge_count(self):
        """
        Получение количества рёбер в графе.
        
        Returns:
            int: Количество рёбер
        """
        return len(self.edges)

