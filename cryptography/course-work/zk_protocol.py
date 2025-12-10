"""
Модуль для реализации протокола доказательства с нулевым знанием
для задачи раскраски графа.
"""

import random
from commitment import CommitmentScheme


class Prover:
    """
    Класс доказывающего (Prover) в протоколе ZK-доказательства.
    Доказывающий знает корректную раскраску графа и должен убедить
    проверяющего в этом, не раскрывая саму раскраску.
    """
    
    def __init__(self, graph, colors):
        """
        Инициализация доказывающего.
        
        Args:
            graph (Graph): Граф для раскраски
            colors (list): Раскраска вершин, colors[i] - цвет вершины i+1
        """
        self.graph = graph
        self.colors = colors.copy()
        self.commitment_scheme = CommitmentScheme()
        self.commitments = []
        self.randomnesses = []
        
        # Проверяем корректность раскраски
        if not graph.is_valid_coloring(colors):
            raise ValueError("Предоставленная раскраска некорректна")
    
    def create_commitments(self):
        """
        Создание коммитментов для цветов всех вершин графа.
        
        Returns:
            tuple: (commitments, randomnesses) - списки коммитментов и случайных значений
        """
        self.commitments, self.randomnesses = self.commitment_scheme.create_commitments(self.colors)
        return self.commitments.copy(), self.randomnesses.copy()
    
    def reveal_edge_colors(self, edge):
        """
        Раскрытие цветов двух вершин заданного ребра.
        
        Args:
            edge (tuple): Ребро (u, v), для которого нужно раскрыть цвета
        
        Returns:
            tuple: (color_u, color_v, randomness_u, randomness_v) - цвета и случайные значения
                   для вершин u и v
        """
        u, v = edge
        
        # Проверяем корректность номера вершины
        if u < 1 or u > self.graph.get_vertex_count():
            raise ValueError(f"Неверный номер вершины: {u}")
        if v < 1 or v > self.graph.get_vertex_count():
            raise ValueError(f"Неверный номер вершины: {v}")
        
        # Возвращаем цвета и случайные значения для вершин u и v
        # Индексы в списках: вершина i имеет индекс i-1
        color_u = self.colors[u - 1]
        color_v = self.colors[v - 1]
        randomness_u = self.randomnesses[u - 1]
        randomness_v = self.randomnesses[v - 1]
        
        return color_u, color_v, randomness_u, randomness_v


class Verifier:
    """
    Класс проверяющего (Verifier) в протоколе ZK-доказательства.
    Проверяющий должен убедиться, что доказывающий знает корректную раскраску,
    не узнавая саму раскраску.
    """
    
    def __init__(self, graph):
        """
        Инициализация проверяющего.
        
        Args:
            graph (Graph): Граф для проверки раскраски
        """
        self.graph = graph
        self.commitment_scheme = CommitmentScheme()
        self.commitments = None
    
    def receive_commitments(self, commitments):
        """
        Получение коммитментов от доказывающего.
        
        Args:
            commitments (list): Список коммитментов для всех вершин
        """
        if len(commitments) != self.graph.get_vertex_count():
            raise ValueError(f"Ожидается {self.graph.get_vertex_count()} коммитментов, "
                           f"получено {len(commitments)}")
        self.commitments = commitments.copy()
    
    def challenge(self):
        """
        Генерация случайного вызова - выбор случайного ребра графа.
        
        Returns:
            tuple: Случайное ребро (u, v) из графа
        """
        edges = self.graph.get_edges()
        if not edges:
            raise ValueError("Граф не содержит рёбер")
        
        return random.choice(edges)
    
    def verify_revelation(self, edge, color_u, color_v, randomness_u, randomness_v):
        """
        Проверка раскрытия цветов для заданного ребра.
        
        Args:
            edge (tuple): Ребро (u, v)
            color_u: Раскрытый цвет вершины u
            color_v: Раскрытый цвет вершины v
            randomness_u (bytes): Случайное значение для вершины u
            randomness_v (bytes): Случайное значение для вершины v
        
        Returns:
            bool: True, если проверка пройдена успешно, False иначе
        """
        u, v = edge
        
        # Проверяем корректность номеров вершин
        if u < 1 or u > self.graph.get_vertex_count():
            return False
        if v < 1 or v > self.graph.get_vertex_count():
            return False
        
        # Проверяем, что цвета различны
        if color_u == color_v:
            return False
        
        # Проверяем корректность коммитментов
        commitment_u = self.commitments[u - 1]
        commitment_v = self.commitments[v - 1]
        
        if not self.commitment_scheme.verify(commitment_u, color_u, randomness_u):
            return False
        
        if not self.commitment_scheme.verify(commitment_v, color_v, randomness_v):
            return False
        
        return True


class ZKGraphColoringProtocol:
    """
    Класс для управления протоколом доказательства с нулевым знанием
    для задачи раскраски графа.
    """
    
    def __init__(self, graph, colors, num_rounds=10):
        """
        Инициализация протокола.
        
        Args:
            graph (Graph): Граф для раскраски
            colors (list): Раскраска вершин
            num_rounds (int): Количество раундов протокола (по умолчанию 10)
        """
        self.graph = graph
        self.prover = Prover(graph, colors)
        self.verifier = Verifier(graph)
        self.num_rounds = num_rounds
        self.current_round = 0
        self.successful_rounds = 0
    
    def run_round(self):
        """
        Выполнение одного раунда протокола.
        
        Returns:
            dict: Результат раунда с информацией о выполнении
        """
        if self.current_round >= self.num_rounds:
            return {"status": "completed", "message": "Все раунды завершены"}
        
        # Шаг 1: Prover создаёт коммитменты (только в первом раунде)
        if self.current_round == 0:
            commitments, _ = self.prover.create_commitments()
            self.verifier.receive_commitments(commitments)
        
        # Шаг 2: Verifier выбирает случайное ребро
        edge = self.verifier.challenge()
        
        # Шаг 3: Prover раскрывает цвета вершин выбранного ребра
        color_u, color_v, randomness_u, randomness_v = self.prover.reveal_edge_colors(edge)
        
        # Шаг 4: Verifier проверяет раскрытие
        is_valid = self.verifier.verify_revelation(
            edge, color_u, color_v, randomness_u, randomness_v
        )
        
        self.current_round += 1
        if is_valid:
            self.successful_rounds += 1
        
        return {
            "round": self.current_round,
            "edge": edge,
            "color_u": color_u,
            "color_v": color_v,
            "is_valid": is_valid,
            "status": "success" if is_valid else "failure"
        }
    
    def run_all_rounds(self):
        """
        Выполнение всех раундов протокола.
        
        Returns:
            bool: True, если все раунды пройдены успешно, False иначе
        """
        for _ in range(self.num_rounds):
            result = self.run_round()
            if not result["is_valid"]:
                return False
        
        return True
    
    def get_statistics(self):
        """
        Получение статистики выполнения протокола.
        
        Returns:
            dict: Статистика с количеством успешных раундов и общим количеством
        """
        return {
            "total_rounds": self.num_rounds,
            "completed_rounds": self.current_round,
            "successful_rounds": self.successful_rounds,
            "success_rate": self.successful_rounds / self.current_round if self.current_round > 0 else 0
        }

