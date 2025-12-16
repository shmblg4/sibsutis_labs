import hashlib
import random
import os
import glob
import tkinter as tk
from tkinter import ttk, messagebox
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# ==========================================
# 1. ЛОГИКА ZKP (КРИПТОГРАФИЯ)
# ==========================================

def generate_commitment(color, nonce):
    """H(color || nonce)"""
    data = f"{color}{nonce}".encode('utf-8')
    return hashlib.sha256(data).hexdigest()

def verify_commitment(commitment, color, nonce):
    return generate_commitment(color, nonce) == commitment

class Prover:
    def __init__(self, vertices, edges, coloring):
        self.vertices = vertices
        self.edges = edges
        self.coloring = coloring
        self.visual_color_map = {}
        # Палитра для отрисовки
        self.base_palette = [
            'red', 'green', 'blue', 'orange', 'purple', 
            'cyan', 'magenta', 'lime', 'pink', 'brown', 'gold', 'teal'
        ]

    def get_visual_color(self, color_int):
        """Возвращает название цвета по числу (для фин. отрисовки)"""
        idx = (color_int - 1) % len(self.base_palette)
        return self.base_palette[idx]

    def commit_round(self):
        # 1. Перемешиваем цвета
        unique_colors = sorted(list(set(self.coloring)))
        permuted_colors = list(unique_colors)
        random.shuffle(permuted_colors)
        
        mapping = {original: new for original, new in zip(unique_colors, permuted_colors)}
        
        commitments = []
        self.current_permutation = {}
        self.current_nonces = {}
        self.visual_color_map = {}

        for i in range(self.vertices):
            original = self.coloring[i]
            permuted = mapping[original]
            nonce = os.urandom(16).hex()
            
            # Хеш
            comm = generate_commitment(permuted, nonce)
            commitments.append(comm)
            
            # Сохраняем данные
            self.current_permutation[i] = permuted
            self.current_nonces[i] = nonce
            
            # Запоминаем визуальный цвет перестановки для GUI
            self.visual_color_map[i] = self.get_visual_color(permuted)
            
        return commitments

    def reveal(self, u, v):
        color_u = self.current_permutation[u]
        nonce_u = self.current_nonces[u]
        color_v = self.current_permutation[v]
        nonce_v = self.current_nonces[v]
        
        vis_u = self.visual_color_map[u]
        vis_v = self.visual_color_map[v]
        
        return ((color_u, nonce_u), (color_v, nonce_v)), (vis_u, vis_v)

class Verifier:
    def __init__(self, vertices, edges):
        self.vertices = vertices
        self.edges = edges

    def choose_challenge(self):
        return random.choice(self.edges)

    def verify_round(self, edge, commitments, revealed_data):
        u, v = edge
        (color_u, nonce_u), (color_v, nonce_v) = revealed_data
        
        # Проверка 1: Обязательства
        if not verify_commitment(commitments[u], color_u, nonce_u):
            return False, "Нарушено обязательство (хеш не совпал)"
        if not verify_commitment(commitments[v], color_v, nonce_v):
            return False, "Нарушено обязательство (хеш не совпал)"
        
        # Проверка 2: Раскраска
        if color_u == color_v:
            return False, f"Конфликт: вершины {u} и {v} одного цвета!"
            
        return True, "OK"

# ==========================================
# 2. РАБОТА С ФАЙЛАМИ
# ==========================================

def create_example_files():
    """Создает файлы примеров, если их нет."""
    files = {
        "graph_1_triangle.txt": "3 3\n0 1\n1 2\n2 0\n1 2 3",
        "graph_2_house.txt": "5 6\n0 1\n0 2\n1 2\n1 3\n2 4\n3 4\n1 2 3 3 2",
        "graph_3_bipartite.txt": "4 4\n0 1\n1 2\n2 3\n3 0\n1 2 1 2"
    }
    for fname, content in files.items():
        if not os.path.exists(fname):
            with open(fname, "w") as f:
                f.write(content)

def get_txt_files():
    return glob.glob("graph_*.txt")

def read_graph(filename):
    try:
        with open(filename, 'r') as f:
            lines = [l.strip() for l in f if l.strip()]
        
        n, m = map(int, lines[0].split())
        edges = []
        curr = 1
        for _ in range(m):
            parts = list(map(int, lines[curr].split()))
            edges.append((parts[0], parts[1]))
            curr += 1
            
        color_str = " ".join(lines[curr:])
        colors = list(map(int, color_str.split()))
        
        if len(colors) != n:
            return None
        return n, edges, colors
    except:
        return None

# ==========================================
# 3. GUI ПРИЛОЖЕНИЕ
# ==========================================

class ZKPApp:
    def __init__(self, root):
        self.root = root
        self.root.title("РГР: ZKP Раскраска графа")
        self.root.geometry("900x750")

        # Переменные
        self.round_num = 0
        self.max_rounds = 20
        self.success_count = 0
        self.auto_running = False
        self.N = 0
        self.edges = []
        self.colors = []
        
        # Объекты
        self.peggy = None
        self.victor = None
        self.G = None
        self.pos = None

        # --- GUI Layout ---
        
        # 1. Верхняя панель (выбор файла)
        top_frame = tk.Frame(root, bg="#f0f0f0", pady=10)
        top_frame.pack(side=tk.TOP, fill=tk.X)
        
        tk.Label(top_frame, text="Файл графа:", bg="#f0f0f0").pack(side=tk.LEFT, padx=10)
        self.file_combo = ttk.Combobox(top_frame, values=get_txt_files(), state="readonly", width=25)
        self.file_combo.pack(side=tk.LEFT)
        if self.file_combo['values']: self.file_combo.current(0)
            
        tk.Button(top_frame, text="Загрузить новый граф", command=self.load_graph, bg="#b3e5fc").pack(side=tk.LEFT, padx=10)

        # 2. Статистика
        self.info_frame = tk.Frame(root)
        self.info_frame.pack(side=tk.TOP, fill=tk.X, padx=10)
        
        self.lbl_status = tk.Label(self.info_frame, text="Ожидание...", font=("Arial", 14, "bold"), fg="gray")
        self.lbl_status.pack(side=tk.LEFT)
        
        self.lbl_round = tk.Label(self.info_frame, text="Раунд: 0/20", font=("Arial", 12))
        self.lbl_round.pack(side=tk.RIGHT)

        # 3. Canvas
        self.fig, self.ax = plt.subplots(figsize=(6, 5))
        self.canvas = FigureCanvasTkAgg(self.fig, master=root)
        self.canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # 4. Кнопки управления
        ctrl_frame = tk.Frame(root, pady=15)
        ctrl_frame.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.btn_next = tk.Button(ctrl_frame, text="Сделать шаг (Space)", command=self.run_step, bg="#e0e0e0", font=("Arial", 11))
        self.btn_next.pack(side=tk.LEFT, padx=30)
        
        self.btn_auto = tk.Button(ctrl_frame, text="Авто-проверка", command=self.toggle_auto, bg="#e0e0e0", font=("Arial", 11))
        self.btn_auto.pack(side=tk.LEFT, padx=10)

        tk.Button(ctrl_frame, text="Выход", command=root.quit, bg="#ffcccc").pack(side=tk.RIGHT, padx=30)
        
        self.root.bind('<space>', lambda e: self.run_step())
        
        # Старт
        self.load_graph()

    def load_graph(self):
        self.auto_running = False
        self.btn_auto.config(text="Авто-проверка")
        
        fname = self.file_combo.get()
        if not fname: return
        
        data = read_graph(fname)
        if not data:
            messagebox.showerror("Ошибка", "Некорректный файл")
            return
            
        self.N, self.edges, self.colors = data
        
        self.peggy = Prover(self.N, self.edges, self.colors)
        self.victor = Verifier(self.N, self.edges)
        
        self.round_num = 0
        self.success_count = 0
        self.lbl_round.config(text=f"Раунд: 0/{self.max_rounds}")
        self.lbl_status.config(text="Граф скрыт", fg="black")
        
        self.G = nx.Graph()
        self.G.add_nodes_from(range(self.N))
        self.G.add_edges_from(self.edges)
        self.pos = nx.spring_layout(self.G, seed=42)
        
        self.draw_graph_state(mode="hidden")
        print(f"\n--- ЗАГРУЖЕН {fname} ---")

    def draw_graph_state(self, mode="hidden", highlight_edge=None, revealed_nodes=None, final_colors=None):
        """
        mode: 
          'hidden' - всё серое
          'check' - показывает 2 узла
          'final' - показывает всё
        """
        self.ax.clear()
        
        # Базовые настройки
        node_colors = ['#dddddd'] * self.N
        edge_colors = ['#555555'] * len(self.edges)
        width = [1.0] * len(self.edges)
        title = "Граф скрыт"

        if mode == "check" and revealed_nodes:
            # Красим только 2 узла
            u, col_u = revealed_nodes[0]
            v, col_v = revealed_nodes[1]
            node_colors[u] = col_u
            node_colors[v] = col_v
            title = f"Проверка ребра {highlight_edge}"
            
            # Подсветка ребра
            if highlight_edge:
                u, v = highlight_edge
                edges_list = list(self.G.edges())
                try:
                    idx = edges_list.index((u, v)) if (u,v) in edges_list else edges_list.index((v, u))
                    edge_colors[idx] = 'red'
                    width[idx] = 4.0
                except: pass

        elif mode == "final":
            # Красим все узлы в ИСХОДНЫЕ цвета
            title = "ДОКАЗАТЕЛЬСТВО ПРИНЯТО. ИСХОДНЫЙ ГРАФ."
            # Генерируем цвета на основе self.colors
            for i in range(self.N):
                c_int = self.colors[i]
                node_colors[i] = self.peggy.get_visual_color(c_int)
        
        nx.draw(self.G, self.pos, ax=self.ax, with_labels=True, 
                node_color=node_colors, edge_color=edge_colors, width=width,
                node_size=800, font_weight='bold', edgecolors='black')
        
        self.ax.set_title(title, fontsize=12)
        self.canvas.draw()

    def run_step(self):
        # Если уже всё закончено, ничего не делаем
        if self.success_count >= self.max_rounds:
            return

        self.round_num += 1
        
        # 1. Peggy
        commitments = self.peggy.commit_round()
        # 2. Victor
        edge = self.victor.choose_challenge()
        # 3. Reveal
        crypto, vis_colors = self.peggy.reveal(*edge)
        # 4. Verify
        valid, msg = self.victor.verify_round(edge, commitments, crypto)
        
        print(f"Раунд {self.round_num}: {msg}")
        
        if valid:
            self.success_count += 1
            self.lbl_status.config(text="Проверка OK", fg="green")
            self.lbl_round.config(text=f"Раунд: {self.round_num}/{self.max_rounds}")
            
            # Отрисовка текущего шага
            self.draw_graph_state(mode="check", highlight_edge=edge, 
                                  revealed_nodes=[(edge[0], vis_colors[0]), (edge[1], vis_colors[1])])
            
            # ПРОВЕРКА НА ФИНАЛ
            if self.success_count == self.max_rounds:
                self.auto_running = False
                self.btn_auto.config(text="Готово")
                # Запускаем финальную отрисовку через небольшую паузу
                self.root.after(1000, self.show_final_victory)
                
        else:
            self.lbl_status.config(text=f"ОШИБКА: {msg}", fg="red")
            self.auto_running = False
            messagebox.showerror("Провал", f"Обман обнаружен!\n{msg}")

        if self.auto_running:
            self.root.after(600, self.run_step)

    def show_final_victory(self):
        self.lbl_status.config(text="УСПЕХ! ГРАФ ОКРАШЕН ВЕРНО.", fg="blue")
        self.draw_graph_state(mode="final")
        messagebox.showinfo("Победа", "Все проверки пройдены!\nСейчас будет показана истинная раскраска графа.")

    def toggle_auto(self):
        if self.success_count >= self.max_rounds: return
        self.auto_running = not self.auto_running
        if self.auto_running:
            self.btn_auto.config(text="Стоп")
            self.run_step()
        else:
            self.btn_auto.config(text="Авто-проверка")

if __name__ == "__main__":
    create_example_files()
    root = tk.Tk()
    app = ZKPApp(root)
    root.mainloop()
