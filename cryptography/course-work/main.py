"""
Главный модуль программы для демонстрации протокола доказательства
с нулевым знанием для задачи раскраски графа.

Программа может работать в двух режимах:
1. Графический режим (GUI) - по умолчанию
2. Консольный режим - при передаче аргумента командной строки
"""

import sys
import argparse
from file_parser import parse_graph_file
from zk_protocol import ZKGraphColoringProtocol
from visualization import ZKProtocolVisualizer
import tkinter as tk


def run_console_mode(filename, num_rounds=10):
    """
    Запуск программы в консольном режиме.
    
    Args:
        filename (str): Путь к файлу с графом
        num_rounds (int): Количество раундов протокола
    """
    print("=" * 60)
    print("Протокол доказательства с нулевым знанием для раскраски графа")
    print("=" * 60)
    print()
    
    try:
        # Загрузка графа
        print(f"Загрузка графа из файла: {filename}")
        graph, colors = parse_graph_file(filename)
        
        n = graph.get_vertex_count()
        m = graph.get_edge_count()
        k = len(set(colors))
        
        print(f"Граф успешно загружен:")
        print(f"  - Количество вершин: {n}")
        print(f"  - Количество рёбер: {m}")
        print(f"  - Количество цветов: {k}")
        print()
        
        # Инициализация протокола
        print(f"Инициализация протокола с {num_rounds} раундами...")
        protocol = ZKGraphColoringProtocol(graph, colors, num_rounds)
        print("Протокол инициализирован.")
        print()
        
        # Выполнение раундов
        print("Выполнение протокола:")
        print("-" * 60)
        
        for round_num in range(1, num_rounds + 1):
            result = protocol.run_round()
            
            if result["status"] == "completed":
                break
            
            edge = result["edge"]
            color_u = result["color_u"]
            color_v = result["color_v"]
            is_valid = result["is_valid"]
            
            print(f"Раунд {round_num}/{num_rounds}:")
            print(f"  Выбранное ребро: ({edge[0]}, {edge[1]})")
            print(f"  Раскрытые цвета: вершина {edge[0]} = {color_u}, "
                  f"вершина {edge[1]} = {color_v}")
            print(f"  Результат проверки: {'✓ Успешно' if is_valid else '✗ Ошибка'}")
            
            if not is_valid:
                print(f"\nОШИБКА: Раунд {round_num} не пройден!")
                print("Протокол прерван.")
                return False
            
            print()
        
        # Статистика
        stats = protocol.get_statistics()
        print("-" * 60)
        print("Результаты протокола:")
        print(f"  Всего раундов: {stats['total_rounds']}")
        print(f"  Успешных раундов: {stats['successful_rounds']}")
        print(f"  Успешность: {stats['success_rate']*100:.1f}%")
        print()
        
        if stats['successful_rounds'] == stats['total_rounds']:
            print("✓ Протокол завершён успешно!")
            print("Доказывающий успешно доказал знание корректной раскраски графа.")
            return True
        else:
            print("✗ Протокол завершился с ошибками.")
            return False
        
    except FileNotFoundError as e:
        print(f"Ошибка: Файл не найден - {e}")
        return False
    except ValueError as e:
        print(f"Ошибка: Некорректные данные - {e}")
        return False
    except Exception as e:
        print(f"Неожиданная ошибка: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_gui_mode():
    """Запуск программы в графическом режиме."""
    root = tk.Tk()
    app = ZKProtocolVisualizer(root)
    root.mainloop()


def main():
    """Главная функция программы."""
    parser = argparse.ArgumentParser(
        description="Протокол доказательства с нулевым знанием для раскраски графа"
    )
    parser.add_argument(
        '--file', '-f',
        type=str,
        help='Путь к файлу с графом (для консольного режима)'
    )
    parser.add_argument(
        '--rounds', '-r',
        type=int,
        default=10,
        help='Количество раундов протокола (по умолчанию 10)'
    )
    parser.add_argument(
        '--console', '-c',
        action='store_true',
        help='Запуск в консольном режиме вместо GUI'
    )
    
    args = parser.parse_args()
    
    # Если указан файл или консольный режим, запускаем консольный режим
    if args.console or args.file:
        if not args.file:
            print("Ошибка: для консольного режима необходимо указать файл с графом (--file)")
            sys.exit(1)
        success = run_console_mode(args.file, args.rounds)
        sys.exit(0 if success else 1)
    else:
        # По умолчанию запускаем GUI
        run_gui_mode()


if __name__ == "__main__":
    main()

