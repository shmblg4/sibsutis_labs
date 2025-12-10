"""
Модуль для графической визуализации протокола доказательства с нулевым знанием.
Использует tkinter для GUI и matplotlib для визуализации графа.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.patches as mpatches
import networkx as nx

from file_parser import parse_graph_file
from zk_protocol import ZKGraphColoringProtocol


class ZKProtocolVisualizer:
    """
    Класс для визуализации протокола ZK-доказательства раскраски графа.
    """
    
    def __init__(self, root):
        """
        Инициализация визуализатора.
        
        Args:
            root: Корневое окно tkinter
        """
        self.root = root
        self.root.title("ZK-Доказательство раскраски графа")
        self.root.geometry("1200x800")
        
        self.graph = None
        self.colors = None
        self.protocol = None
        self.current_round_result = None
        
        # Цвета для визуализации (максимум 10 цветов)
        self.color_palette = [
            '#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8',
            '#F7DC6F', '#BB8FCE', '#85C1E2', '#F8B739', '#52BE80'
        ]
        
        self.setup_ui()
    
    def setup_ui(self):
        """Создание пользовательского интерфейса."""
        # Основной контейнер
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # Панель управления (слева)
        control_frame = ttk.LabelFrame(main_frame, text="Управление", padding="10")
        control_frame.grid(row=0, column=0, rowspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        
        # Кнопка загрузки файла
        ttk.Button(control_frame, text="Загрузить граф из файла", 
                  command=self.load_graph).pack(fill=tk.X, pady=5)
        
        # Информация о графе
        self.info_label = ttk.Label(control_frame, text="Граф не загружен", 
                                   wraplength=200, justify=tk.LEFT)
        self.info_label.pack(pady=10, fill=tk.X)
        
        # Настройки протокола
        settings_frame = ttk.LabelFrame(control_frame, text="Настройки протокола", padding="5")
        settings_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(settings_frame, text="Количество раундов:").pack(anchor=tk.W)
        self.rounds_var = tk.IntVar(value=10)
        rounds_spinbox = ttk.Spinbox(settings_frame, from_=1, to=100, 
                                    textvariable=self.rounds_var, width=10)
        rounds_spinbox.pack(anchor=tk.W, pady=5)
        
        # Кнопки управления протоколом
        self.start_button = ttk.Button(control_frame, text="Начать протокол", 
                                       command=self.start_protocol, state=tk.DISABLED)
        self.start_button.pack(fill=tk.X, pady=5)
        
        self.next_round_button = ttk.Button(control_frame, text="Следующий раунд", 
                                           command=self.next_round, state=tk.DISABLED)
        self.next_round_button.pack(fill=tk.X, pady=5)
        
        self.run_all_button = ttk.Button(control_frame, text="Запустить все раунды", 
                                        command=self.run_all_rounds, state=tk.DISABLED)
        self.run_all_button.pack(fill=tk.X, pady=5)
        
        # Информация о текущем раунде
        self.round_info_label = ttk.Label(control_frame, text="", 
                                          wraplength=200, justify=tk.LEFT)
        self.round_info_label.pack(pady=10, fill=tk.X)
        
        # Статистика
        self.stats_label = ttk.Label(control_frame, text="", 
                                     wraplength=200, justify=tk.LEFT)
        self.stats_label.pack(pady=10, fill=tk.X)
        
        # Область визуализации графа (справа)
        viz_frame = ttk.Frame(main_frame)
        viz_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        viz_frame.columnconfigure(0, weight=1)
        viz_frame.rowconfigure(0, weight=1)
        
        # Создаём фигуру matplotlib
        self.fig, self.ax = plt.subplots(figsize=(10, 8))
        self.canvas = FigureCanvasTkAgg(self.fig, viz_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Инициализируем пустой граф
        self.draw_empty_graph()
    
    def draw_empty_graph(self):
        """Отрисовка пустого графа при инициализации."""
        self.ax.clear()
        self.ax.text(0.5, 0.5, "Загрузите граф из файла", 
                    ha='center', va='center', fontsize=16, 
                    transform=self.ax.transAxes)
        self.ax.set_xticks([])
        self.ax.set_yticks([])
        self.canvas.draw()
    
    def load_graph(self):
        """Загрузка графа из файла."""
        filename = filedialog.askopenfilename(
            title="Выберите файл с графом",
            filetypes=[("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")]
        )
        
        if not filename:
            return
        
        try:
            self.graph, self.colors = parse_graph_file(filename)
            self.protocol = None
            self.current_round_result = None
            
            # Обновляем информацию
            n = self.graph.get_vertex_count()
            m = self.graph.get_edge_count()
            k = len(set(self.colors))
            self.info_label.config(
                text=f"Граф загружен:\n"
                     f"Вершин: {n}\n"
                     f"Рёбер: {m}\n"
                     f"Цветов: {k}"
            )
            
            # Включаем кнопки
            self.start_button.config(state=tk.NORMAL)
            self.next_round_button.config(state=tk.DISABLED)
            self.run_all_button.config(state=tk.NORMAL)
            
            # Отрисовываем граф
            self.draw_graph()
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить граф:\n{str(e)}")
    
    def draw_graph(self, highlighted_edge=None):
        """
        Отрисовка графа с раскраской вершин.
        
        Args:
            highlighted_edge (tuple, optional): Ребро для выделения (u, v)
        """
        self.ax.clear()
        
        if self.graph is None:
            self.draw_empty_graph()
            return
        
        # Создаём граф networkx для визуализации
        G = nx.Graph()
        n = self.graph.get_vertex_count()
        
        # Добавляем вершины
        G.add_nodes_from(range(1, n + 1))
        
        # Добавляем рёбра
        for u, v in self.graph.get_edges():
            G.add_edge(u, v)
        
        # Вычисляем позиции вершин
        if n <= 20:
            # Для малых графов используем circular layout
            pos = nx.circular_layout(G)
        else:
            # Для больших графов используем spring layout
            pos = nx.spring_layout(G, k=2, iterations=50)
        
        # Определяем цвета вершин
        node_colors = []
        for i in range(1, n + 1):
            color_idx = (self.colors[i - 1] - 1) % len(self.color_palette)
            node_colors.append(self.color_palette[color_idx])
        
        # Рисуем рёбра
        edge_colors = []
        edge_widths = []
        for u, v in G.edges():
            if highlighted_edge and (u, v) == highlighted_edge:
                edge_colors.append('red')
                edge_widths.append(3)
            elif highlighted_edge and (v, u) == highlighted_edge:
                edge_colors.append('red')
                edge_widths.append(3)
            else:
                edge_colors.append('gray')
                edge_widths.append(1)
        
        nx.draw_networkx_edges(G, pos, ax=self.ax, edge_color=edge_colors, 
                              width=edge_widths, alpha=0.6)
        
        # Рисуем вершины
        nx.draw_networkx_nodes(G, pos, ax=self.ax, node_color=node_colors, 
                              node_size=500, alpha=0.9)
        
        # Подписи вершин
        labels = {i: str(i) for i in range(1, n + 1)}
        nx.draw_networkx_labels(G, pos, labels, ax=self.ax, font_size=10, font_weight='bold')
        
        # Легенда цветов
        unique_colors = sorted(set(self.colors))
        legend_elements = []
        for color_val in unique_colors:
            color_idx = (color_val - 1) % len(self.color_palette)
            legend_elements.append(
                mpatches.Patch(facecolor=self.color_palette[color_idx], 
                             label=f'Цвет {color_val}')
            )
        self.ax.legend(handles=legend_elements, loc='upper right', fontsize=8)
        
        self.ax.set_title("Граф с раскраской вершин", fontsize=14, fontweight='bold')
        self.ax.axis('off')
        
        self.canvas.draw()
    
    def start_protocol(self):
        """Начало выполнения протокола."""
        if self.graph is None or self.colors is None:
            messagebox.showerror("Ошибка", "Сначала загрузите граф")
            return
        
        num_rounds = self.rounds_var.get()
        self.protocol = ZKGraphColoringProtocol(self.graph, self.colors, num_rounds)
        
        # Обновляем UI
        self.start_button.config(state=tk.DISABLED)
        self.next_round_button.config(state=tk.NORMAL)
        self.run_all_button.config(state=tk.NORMAL)
        
        self.round_info_label.config(text="Протокол инициализирован. Нажмите 'Следующий раунд'")
        self.stats_label.config(text="")
        
        # Отрисовываем граф без выделения
        self.draw_graph()
    
    def next_round(self):
        """Выполнение следующего раунда протокола."""
        if self.protocol is None:
            messagebox.showerror("Ошибка", "Сначала начните протокол")
            return
        
        result = self.protocol.run_round()
        self.current_round_result = result
        
        # Обновляем информацию о раунде
        if result["status"] == "completed":
            self.round_info_label.config(text="Все раунды завершены")
            self.next_round_button.config(state=tk.DISABLED)
        else:
            edge = result["edge"]
            color_u = result["color_u"]
            color_v = result["color_v"]
            is_valid = result["is_valid"]
            
            status_text = f"Раунд {result['round']}/{self.protocol.num_rounds}\n"
            status_text += f"Выбранное ребро: {edge[0]}-{edge[1]}\n"
            status_text += f"Цвет вершины {edge[0]}: {color_u}\n"
            status_text += f"Цвет вершины {edge[1]}: {color_v}\n"
            status_text += f"Результат: {'✓ Успешно' if is_valid else '✗ Ошибка'}"
            
            self.round_info_label.config(text=status_text)
            
            # Отрисовываем граф с выделенным ребром
            self.draw_graph(highlighted_edge=edge)
        
        # Обновляем статистику
        stats = self.protocol.get_statistics()
        stats_text = f"Статистика:\n"
        stats_text += f"Успешных раундов: {stats['successful_rounds']}/{stats['completed_rounds']}\n"
        if stats['completed_rounds'] > 0:
            stats_text += f"Успешность: {stats['success_rate']*100:.1f}%"
        self.stats_label.config(text=stats_text)
        
        # Если раунд неудачен, показываем предупреждение
        if result["status"] == "failure":
            messagebox.showwarning("Ошибка проверки", 
                                 f"Раунд {result['round']} не пройден!\n"
                                 f"Раскрытие для ребра {edge} некорректно.")
    
    def run_all_rounds(self):
        """Запуск всех раундов протокола автоматически."""
        if self.protocol is None:
            self.start_protocol()
        
        if self.protocol is None:
            return
        
        # Отключаем кнопки во время выполнения
        self.next_round_button.config(state=tk.DISABLED)
        self.run_all_button.config(state=tk.DISABLED)
        
        # Выполняем все раунды
        success = self.protocol.run_all_rounds()
        
        # Обновляем статистику
        stats = self.protocol.get_statistics()
        stats_text = f"Статистика:\n"
        stats_text += f"Успешных раундов: {stats['successful_rounds']}/{stats['completed_rounds']}\n"
        if stats['completed_rounds'] > 0:
            stats_text += f"Успешность: {stats['success_rate']*100:.1f}%"
        self.stats_label.config(text=stats_text)
        
        # Показываем результат
        if success:
            messagebox.showinfo("Успех", 
                              f"Все {stats['completed_rounds']} раундов пройдены успешно!\n"
                              f"Доказывающий успешно доказал знание корректной раскраски.")
        else:
            messagebox.showerror("Ошибка", 
                               "Протокол завершился с ошибкой.\n"
                               "Раскраска может быть некорректной.")
        
        # Включаем кнопки обратно
        self.next_round_button.config(state=tk.NORMAL)
        self.run_all_button.config(state=tk.NORMAL)
        
        # Отрисовываем граф без выделения
        self.draw_graph()


def main():
    """Главная функция для запуска визуализатора."""
    root = tk.Tk()
    app = ZKProtocolVisualizer(root)
    root.mainloop()


if __name__ == "__main__":
    main()

