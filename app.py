from tkinter import *
import tkinter.messagebox as mb
from unittest import result
from warnings import catch_warnings
import customtkinter
import numpy as np
import matplotlib.pyplot as plt
import networkx as nx
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from simulator import DialogSimulator

customtkinter.set_appearance_mode("System")
customtkinter.set_default_color_theme("blue")


class EditableTable(customtkinter.CTkFrame):
    def __init__(
        self, master, title, initial_rows=3, initial_cols=1, lock=None, allow_float=True
    ):
        super().__init__(master)
        self.allow_float = allow_float
        self.cells = []

        self.title_label = customtkinter.CTkLabel(
            self, text=title, font=("Arial", 14, "bold")
        )
        self.title_label.grid(row=0, column=0, padx=10,
                              pady=(10, 5), sticky="w")

        button_frame = customtkinter.CTkFrame(self)
        button_frame.grid(row=1, column=0, padx=10, pady=5, sticky="w")

        self.add_row_btn = customtkinter.CTkButton(
            button_frame, text="+ Строка", width=80, command=self.add_row
        )
        self.add_row_btn.grid(row=0, column=0, padx=5)

        self.remove_row_btn = customtkinter.CTkButton(
            button_frame, text="- Строка", width=80, command=self.remove_row
        )
        self.remove_row_btn.grid(row=0, column=1, padx=5)
        if lock != "col":
            self.add_col_btn = customtkinter.CTkButton(
                button_frame, text="+ Колонка", width=80, command=self.add_column
            )
            self.add_col_btn.grid(row=0, column=2, padx=5)
            self.remove_col_btn = customtkinter.CTkButton(
                button_frame, text="- Колонка", width=80, command=self.remove_column
            )
            self.remove_col_btn.grid(row=0, column=3, padx=5)

        self.scroll_frame = customtkinter.CTkScrollableFrame(
            self, orientation="horizontal"
        )
        self.scroll_frame.grid(row=2, column=0, padx=10,
                               pady=10, sticky="nsew")
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Внутренний фрейм для таблицы (будет шире, чем видимая область при необходимости)
        self.table_frame = customtkinter.CTkScrollableFrame(self.scroll_frame)
        self.table_frame.pack(fill="both", expand=True)

        # Инициализация таблицы
        self.rows = initial_rows
        self.cols = initial_cols
        self.create_table()

    def validate_input(self, value):
        """Валидация ввода - только цифры (и точка/запятая для дробных)"""
        if value == "":
            return True
        if self.allow_float:
            cleaned = "".join(c for c in value if c.isdigit() or c in ".,-")
            try:
                cleaned = cleaned.replace(",", ".")
                if cleaned.count(".") <= 1:
                    return True
            except:
                pass
            return False
        else:
            return value.isdigit()

    def on_key_release(self, event):
        """Фильтрация ввода при вводе"""
        widget = event.widget
        current_text = widget.get()

        if self.allow_float:
            filtered = "".join(
                c for c in current_text if c.isdigit() or c in ".,-")
            filtered = filtered.replace(",", ".")
            if filtered.count(".") > 1:
                parts = filtered.split(".")
                filtered = parts[0] + "." + "".join(parts[1:])
        else:
            filtered = "".join(c for c in current_text if c.isdigit())

        if filtered != current_text:
            cursor_pos = widget.index("insert")
            widget.delete(0, "end")
            widget.insert(0, filtered)
            try:
                widget.icursor(min(cursor_pos - 1, len(filtered)))
            except:
                pass

    def create_table(self):
        """Создание таблицы"""
        # Очистка предыдущей таблицы
        for widget in self.table_frame.winfo_children():
            widget.destroy()
        self.cells = []

        # Заголовки колонок
        for col in range(self.cols):
            header = customtkinter.CTkLabel(
                self.table_frame,
                text=str(col + 1),
                font=("Arial", 12, "bold"),
                width=60,
                height=30,
            )
            header.grid(row=0, column=col + 1, padx=2, pady=2, sticky="nsew")

        # Строки данных
        for row in range(self.rows):
            # Номер строки
            row_label = customtkinter.CTkLabel(
                self.table_frame,
                text=str(row + 1),
                font=("Arial", 11),
                width=30,
                height=30,
            )
            row_label.grid(row=row + 1, column=0,
                           padx=2, pady=2, sticky="nsew")

            # Ячейки данных
            row_cells = []
            for col in range(self.cols):
                entry = customtkinter.CTkEntry(
                    self.table_frame, width=60, height=30)
                entry.grid(row=row + 1, column=col + 1,
                           padx=2, pady=2, sticky="nsew")
                entry.bind("<KeyRelease>", self.on_key_release)
                row_cells.append(entry)
            self.cells.append(row_cells)

        self.table_frame.grid_columnconfigure(0, minsize=30)
        for col in range(1, self.cols + 1):
            self.table_frame.grid_columnconfigure(
                col, minsize=60, weight=0
            )

        self.update_scroll_region()

    def update_scroll_region(self):
        """Обновляет область прокрутки после изменения размера таблицы"""
        self.table_frame.update_idletasks()
        # Устанавливаем минимальную ширину внутреннего фрейма
        min_width = 30 + (
            self.cols * 64
        )  # 30 для номера строки + 64 (60+2*2) для каждой колонки
        self.table_frame.configure(width=max(min_width, 400))

    def add_row(self):
        """Добавить строку"""
        self.rows += 1
        self.create_table()

    def remove_row(self):
        """Удалить строку"""
        if self.rows > 1:
            self.rows -= 1
            self.create_table()
        else:
            tkinter.messagebox.showwarning(
                "Предупреждение", "Нельзя удалить последнюю строку"
            )

    def add_column(self):
        """Добавить колонку"""
        self.cols += 1
        self.create_table()

    def remove_column(self):
        """Удалить колонку"""
        if self.cols > 1:
            self.cols -= 1
            self.create_table()
        else:
            tkinter.messagebox.showwarning(
                "Предупреждение", "Нельзя удалить последнюю колонку"
            )

    def get_data(self):
        """Получить данные из таблицы в виде списка списков"""
        data = []
        for row in self.cells:
            row_data = []
            for entry in row:
                value = entry.get()
                row_data.append(value if value else "0")
            data.append(row_data)
        return np.array(data)


class MyInputField(customtkinter.CTkFrame):
    def __init__(self, master, title):
        super().__init__(master)
        self.grid_columnconfigure(0, minsize=200)
        self.grid_columnconfigure(1, weight=1, minsize=50)

        self.title = customtkinter.CTkLabel(self, text=title)
        self.title.grid(row=0, column=0, padx=10, pady=10, sticky="w")

        self.input_field = customtkinter.CTkEntry(self, width=70)
        self.input_field.grid(row=0, column=1, padx=10, pady=10, sticky="e")
        self.input_field.bind("<KeyRelease>", self.on_key_release)

    def on_key_release(self, event):
        """Фильтрация ввода - только цифры"""
        widget = event.widget
        current_text = widget.get()
        filtered = "".join(
            c for c in current_text if c.isdigit() or c in ".,-")
        if filtered != current_text:
            widget.delete(0, "end")
            widget.insert(0, filtered)

    def get(self):
        return float(self.input_field.get())


class StepLengthTable(customtkinter.CTkScrollableFrame):
    def __init__(self, master):
        super().__init__(master)

        label = customtkinter.CTkLabel(
            self, text="Длина шагов", font=("Arial", 14, "bold"))
        label.grid(row=0, column=0, columnspan=3, pady=(5, 10))

        headers = ["a", "б", "Закон"]
        for j, text in enumerate(headers):
            header = customtkinter.CTkLabel(
                self, text=text, fg_color="#2b2b2b", corner_radius=6)
            header.grid(row=1, column=j, padx=5, pady=5, sticky="nsew")

        self.rows = []
        self.row_start = 2

        self.add_button = customtkinter.CTkButton(
            self, text="+ Добавить строку", command=self.add_row)
        self.remove_button = customtkinter.CTkButton(
            self, text="- Удалить строку", command=self.remove_row)

        self.add_row()
        self.add_button.grid(
            row=999, column=0, columnspan=2, pady=10, sticky="ew")
        self.remove_button.grid(row=999, column=2, pady=10, sticky="ew")

        for i in range(3):
            self.grid_columnconfigure(i, weight=1)

    def add_row(self):
        row_index = self.row_start + len(self.rows)

        entry_a = customtkinter.CTkEntry(self, width=70)
        entry_a.grid(row=row_index, column=0, padx=5, pady=5)

        entry_b = customtkinter.CTkEntry(self, width=70)
        entry_b.grid(row=row_index, column=1, padx=5, pady=5)

        combo = customtkinter.CTkOptionMenu(
            self, values=["Константа", "Равномерный"], width=120)
        combo.grid(row=row_index, column=2, padx=5, pady=5)

        self.rows.append((entry_a, entry_b, combo))

        self._move_buttons()

    def remove_row(self):
        if len(self.rows) <= 1:
            return
        entry_a, entry_b, combo = self.rows.pop()
        entry_a.destroy()
        entry_b.destroy()
        combo.destroy()
        self._move_buttons()

    def _move_buttons(self):
        row_index = self.row_start + len(self.rows)
        self.add_button.grid(row=row_index, column=0,
                             columnspan=2, pady=10, sticky="ew")
        self.remove_button.grid(row=row_index, column=2, pady=10, sticky="ew")

    def get_data(self):
        data = []
        for entry_a, entry_b, combo in self.rows:
            try:
                a = float(entry_a.get().strip()
                          ) if entry_a.get().strip() else 0.0
            except ValueError:
                a = 0.0
            try:
                b = float(entry_b.get().strip()
                          ) if entry_b.get().strip() else 0.0
            except ValueError:
                b = 0.0
            law = combo.get()
            data.append((a, b, law))
        return data

    def on_key_release(self, event):
        widget = event.widget
        current_text = widget.get()
        filtered = "".join(
            c for c in current_text if c.isdigit() or c in ".,-")
        if filtered != current_text:
            widget.delete(0, "end")
            widget.insert(0, filtered)


class App(customtkinter.CTk):
    def __init__(self):
        super().__init__()

        self.title("Тест")
        self.geometry(f"{1200}x{700}")

        self.grid_columnconfigure(0, weight=0, minsize=400)
        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure(2, weight=0, minsize=400)
        self.grid_rowconfigure((0, 1, 2), weight=1)

        self.sidebar_frame_left = customtkinter.CTkScrollableFrame(
            self, width=400, corner_radius=0, border_width=2
        )
        self.sidebar_frame_left.grid(row=0, column=0, rowspan=3, sticky="nsew")
        self.sidebar_frame_left.grid_columnconfigure(0, weight=1)

        self.sidebar_frame_right = customtkinter.CTkScrollableFrame(
            self, width=400, corner_radius=0, border_width=2
        )
        self.sidebar_frame_right.grid(
            row=0, column=2, rowspan=3, sticky="nsew")
        self.sidebar_frame_right.grid_columnconfigure(0, weight=1)

        self.center_frame = customtkinter.CTkFrame(
            self, corner_radius=0, border_width=2
        )
        self.center_frame.grid(row=0, column=1, sticky="nsew")
        self.center_frame.grid_columnconfigure(0, weight=1)
        self.center_frame.grid_rowconfigure(0, weight=1)

        self.bot_frame = customtkinter.CTkFrame(
            self, corner_radius=0, border_width=2)
        self.bot_frame.grid(row=1, column=1, sticky="nsew")
        self.bot_frame.grid_columnconfigure(0, weight=1)
        self.bot_frame.grid_rowconfigure(0, weight=1)

        self.grid_rowconfigure(0, weight=3)
        self.grid_rowconfigure(1, weight=1)

        self.probability_matrix = EditableTable(
            self.sidebar_frame_left,
            "Вероятность выбора маршрута",
            initial_rows=1,
            initial_cols=1,
            allow_float=True,
            lock="col",
        )
        self.probability_matrix.grid(
            row=0, column=0, padx=10, pady=10, sticky="ew")

        self.route_matrix_1 = EditableTable(
            self.sidebar_frame_left,
            "Подтема 1 (G1)",
            initial_rows=1,
            initial_cols=1,
            allow_float=False,
        )
        self.route_matrix_1.grid(
            row=1, column=0, padx=10, pady=10, sticky="ew")

        self.route_matrix_2 = EditableTable(
            self.sidebar_frame_left,
            "Подтема 2 (G2)",
            initial_rows=1,
            initial_cols=1,
            allow_float=False,
        )
        self.route_matrix_2.grid(
            row=2, column=0, padx=10, pady=10, sticky="ew")

        self.vertical_table2 = StepLengthTable(self.sidebar_frame_right)
        self.vertical_table2.grid(
            row=1, column=0, padx=10, pady=10, sticky="ew")

        self.error_probability = MyInputField(
            self.sidebar_frame_right, "Вероятность ошибки"
        )
        self.error_probability.grid(
            row=2, column=0, padx=10, pady=10, sticky="ew")

        self.runtime = MyInputField(
            self.sidebar_frame_right, "Время выполнения")
        self.runtime.grid(row=3, column=0, padx=10, pady=10, sticky="ew")

        self.pG1 = MyInputField(self.sidebar_frame_right,
                                "Вероятность подтемы 1")
        self.pG1.grid(row=4, column=0, padx=10, pady=10, sticky="ew")

        self.pG2 = MyInputField(self.sidebar_frame_right,
                                "Вероятность подтемы 2")
        self.pG2.grid(row=5, column=0, padx=10, pady=10, sticky="ew")
        self.error_label = customtkinter.CTkLabel(
            self.sidebar_frame_right, text='Обработка ошибки'
            )

        self.error_label.grid(row=6, column=0, padx=10, pady=10, sticky="w")

        self.error_handling = customtkinter.CTkOptionMenu(
            self.sidebar_frame_right,
            values=["Начало маршрута", "Предыдущий шаг", "Повтор текущего шага"]
            )
        self.error_handling.grid(
            row=7, column=0, padx=10, pady=10, sticky="ew")

        self.Niterations = MyInputField(
            self.sidebar_frame_right, "Количество итераций")
        self.Niterations.grid(row=8, column=0, padx=10, pady=10, sticky="ew")

        self.button = customtkinter.CTkButton(
            self.sidebar_frame_right, text="Готово", command=self.start_simulation
        )
        self.button.grid(row=9, column=0, padx=10, pady=10, sticky="ew")

    def g(self):
        for widget in self.center_frame.winfo_children():
            widget.destroy()

        G = nx.DiGraph()
        root = "root"
        G.add_node(root)

        matrix1 = self.route_matrix_1.get_data()
        matrix2 = self.route_matrix_2.get_data()

        for path in matrix1:
            prev = root
            for node in path:
                node = node.strip()
                if node == "0" or node == "":
                    break
                G.add_edge(prev, node)
                prev = node
                G.add_node(node)
        for path in matrix2:
            prev = root
            for node in path:
                node = node.strip()
                if node == "0" or node == "":
                    break
                node_prime = f"{node}'"
                G.add_edge(prev, node_prime)
                prev = node_prime
                G.add_node(node_prime)

        if len(G.edges) == 0:
            print("⚠️ Нет рёбер для отображения")
            return

        fig, ax = plt.subplots(figsize=(7, 5))
        pos = nx.spring_layout(G)

        nodes_1 = [n for n in G.nodes if not n.endswith("'") and n != root]
        nodes_2 = [n for n in G.nodes if n.endswith("'")]

        nx.draw_networkx_nodes(
            G, pos, nodelist=[root], node_color="lightgray", node_size=1000, ax=ax
        )
        nx.draw_networkx_nodes(
            G,
            pos,
            nodelist=nodes_1,
            node_color="skyblue",
            node_size=1000,
            ax=ax,
            label="Подтема 1",
        )
        nx.draw_networkx_nodes(
            G,
            pos,
            nodelist=nodes_2,
            node_color="lightgreen",
            node_size=1000,
            ax=ax,
            label="Подтема 2",
        )

        nx.draw_networkx_edges(
            G,
            pos,
            ax=ax,
            arrows=True,
            arrowsize=15,
            min_source_margin=25,
            min_target_margin=25,
        )
        nx.draw_networkx_labels(
            G, pos, ax=ax, font_size=10, font_weight="bold")

        ax.set_title("Граф маршрутов (G1 и G2)")
        ax.legend()
        canvas = FigureCanvasTkAgg(fig, master=self.center_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        plt.close(fig)

    def start_simulation(self):
        if not np.isclose(self.pG1.get() + self.pG2.get(), 1.0):
            mb.showerror(
                "Ошибка", 
                "Сумма вероятностей подтем должна быть равна 1."
            )
            return

        vertical_probs = [
            float(row[0]) if row[0] else 0.0 
            for row in self.probability_matrix.get_data()
        ]
        if not np.isclose(sum(vertical_probs), 1.0):
            mb.showerror(
                "Ошибка", 
                "Сумма вероятностей маршрута должна быть равна 1."
            )
            return

        step_lengths = self.vertical_table2.get_data()
        self.g()
        ds = DialogSimulator(
            vertical_probs,
            self.route_matrix_1.get_data(),
            self.route_matrix_2.get_data(),
            self.error_probability.get(),
            self.runtime.get(),
            self.pG1.get(),
            self.pG2.get(),
            vertical_probs,
            self.Niterations.get(),
            step_lengths,
            self.error_handling.get()
        )
        results = ds.run()
        self.plot_hist(results)
        
    
    def plot_hist(self, results):
        for widget in self.bot_frame.winfo_children():
            widget.destroy()

        if not results:
            return

        fig, ax = plt.subplots(figsize=(7, 4))
        ax.hist(results, bins=20, color='skyblue', edgecolor='black')
        ax.set_title("Гистограмма времени выполнения")
        ax.set_xlabel("Время")
        ax.set_ylabel("Количество итераций")

        canvas = FigureCanvasTkAgg(fig, master=self.bot_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        plt.close(fig)
        avg_time = np.mean(results)
        min_time = np.min(results)
        max_time = np.max(results)
        self.text = customtkinter.CTkTextbox(self.sidebar_frame_right, width=400, height=120)
        self.text.grid(row=10, column=0, padx=10, pady=10, sticky="nsew")

        avg_time = np.mean(results)
        min_time = np.min(results)
        max_time = np.max(results)

        output_text = (
            f"Среднее время: {avg_time:.2f}\n"
            f"Минимальное время: {min_time:.2f}\n"
            f"Максимальное время: {max_time:.2f}"
        )

        self.text.delete("1.0", "end") 
        self.text.insert("end", output_text)
        print(f"Среднее время: {avg_time:.2f}, Минимальное: {min_time:.2f}, Максимальное: {max_time:.2f}")

