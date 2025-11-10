import sys
import random
import numpy as np
import matplotlib.pyplot as plt

from PyQt5.QtWidgets import (
    QApplication, QWidget, QMainWindow, QTableWidget, QTableWidgetItem,
    QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QLineEdit, QPushButton,
    QComboBox, QMessageBox, QSpinBox
)
from PyQt5.QtCore import Qt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


class HistogramCanvas(FigureCanvas):
    def __init__(self, parent=None, width=10, height=10, dpi=100):
        fig = Figure(figsize=(width, height), dpi=dpi)
        self.axes = fig.add_subplot(111)
        super(HistogramCanvas, self).__init__(fig)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Приложение на PyQt")
        self.setGeometry(100, 100, 1200, 600)

        main_widget = QWidget()
        self.setCentralWidget(main_widget)

        main_layout = QHBoxLayout()
        main_widget.setLayout(main_layout)

        # Левая часть
        left_layout = QVBoxLayout()

        # Вертикальная таблица
        self.vertical_table = QTableWidget(1, 1)
        left_layout.addWidget(QLabel("Вероятность выбора маршрута"))
        left_layout.addWidget(self.vertical_table)
        self.vertical_table.setMaximumSize(150, 200)



        # Матрицы
        self.matrix1 = QTableWidget(1, 1)
        self.matrix2 = QTableWidget(1, 1)
        self.step_length_matrix = QTableWidget(1, 1)  # Новая матрица для длины шагов

        left_layout.addWidget(QLabel("Подтема 1"))
        left_layout.addWidget(self.matrix1)
        left_layout.addWidget(QLabel("Подтема 2"))
        left_layout.addWidget(self.matrix2)

        # Кнопки для изменения размеров
        size_buttons_layout = QHBoxLayout()
        self.btn_add_row = QPushButton("Добавить строку")
        self.btn_remove_row = QPushButton("Удалить строку")
        self.btn_add_col = QPushButton("Добавить столбец")
        self.btn_remove_col = QPushButton("Удалить столбец")
        size_buttons_layout.addWidget(self.btn_add_row)
        size_buttons_layout.addWidget(self.btn_remove_row)
        size_buttons_layout.addWidget(self.btn_add_col)
        size_buttons_layout.addWidget(self.btn_remove_col)
        left_layout.addLayout(size_buttons_layout)

        # Соединение кнопок с функциями
        self.btn_add_row.clicked.connect(self.add_row)
        self.btn_remove_row.clicked.connect(self.remove_row)
        self.btn_add_col.clicked.connect(self.add_col)
        self.btn_remove_col.clicked.connect(self.remove_col)

        main_layout.addLayout(left_layout)

        # Правая часть
        right_layout = QVBoxLayout()
        form_layout = QFormLayout()

        self.prob_error_input = QLineEdit()

        self.lost1 = QLineEdit()
        self.lost2 = QLineEdit()
        self.call = QLineEdit()
        self.refuse = QLineEdit()

        self.iterations_input = QSpinBox()
        self.iterations_input.setRange(1, 1000000)
        self.iterations_input.setValue(1000)

        # Типы обработки ошибок
        self.error_handling = QComboBox()
        self.error_handling.addItems(["Задача 1"])

        # form_layout.addRow("Вероятность подтемы 1:", self.prob_sub1_input)
        # form_layout.addRow("Вероятность подтемы 2:", self.prob_sub2_input)

        form_layout.addRow("Вероятность ошибки:", self.prob_error_input)
        form_layout.addRow("R1:", self.lost1)
        form_layout.addRow("R2:", self.lost2)
        form_layout.addRow("Интенсивность потока заявок:", self.call)
        form_layout.addRow("Интенсивность потока отказов:", self.refuse)
        form_layout.addRow("Обработка ошибок:", self.error_handling)

        form_layout.addRow("Количество итераций:", self.iterations_input)

        right_layout.addLayout(form_layout)

        self.run_button = QPushButton("Запустить симуляцию")
        self.run_button.clicked.connect(self.run_simulation)
        right_layout.addWidget(self.run_button)

        # # Выбор количества интервалов для гистограммы
        # self.bins_input = QSpinBox()
        # self.bins_input.setRange(1, 100)
        # self.bins_input.setValue(20)
        # right_layout.addWidget(QLabel("Количество интервалов гистограммы:"))
        # right_layout.addWidget(self.bins_input)

        # # Результаты
        # self.results_label = QLabel("Результаты:")
        self.work_time = QLabel("Время работы: ")
        self.efficiency = QLabel("Эффективность: ")
        # self.min_time_label = QLabel("Минимальное время выполнения: ")
        # self.max_time_label = QLabel("Максимальное время выполнения: ")
        #
        # right_layout.addWidget(self.results_label)
        # right_layout.addWidget(self.avg_time_label)
        # right_layout.addWidget(self.min_time_label)
        # right_layout.addWidget(self.max_time_label)
        right_layout.addWidget(self.work_time)
        right_layout.addWidget(self.efficiency)

        # Гистограмма
        # self.hist_canvas = HistogramCanvas(self, width=5, height=4)
        # right_layout.addWidget(self.hist_canvas)

        main_layout.addLayout(right_layout)

        # Инициализация таблиц
        self.initialize_tables()

    def initialize_tables(self):
        # Инициализация вертикальной таблицы с одной строкой и одним столбцом
        self.vertical_table.setRowCount(1)
        self.vertical_table.setColumnCount(1)
        self.vertical_table.setItem(0, 0, QTableWidgetItem("0.5"))

        # Инициализация матриц с одной строкой и одним столбцом
        self.matrix1.setRowCount(1)
        self.matrix1.setColumnCount(1)
        self.matrix1.setItem(0, 0, QTableWidgetItem("1"))

        self.matrix2.setRowCount(1)
        self.matrix2.setColumnCount(1)
        self.matrix2.setItem(0, 0, QTableWidgetItem("1"))

    def add_row(self):
        sender = self.sender()
        if sender:
            for table in [self.vertical_table, self.matrix1, self.matrix2]:
                current_rows = table.rowCount()
                if current_rows < 10:
                    table.insertRow(current_rows)



                    # Инициализация ячеек в остальных таблицах
                    for col in range(table.columnCount()):
                        if not table.cellWidget(current_rows, col):
                            table.setItem(current_rows, col, QTableWidgetItem("0"))
                else:
                    QMessageBox.warning(self, "Внимание", "Максимальное количество строк: 10")

    # def update_visibility(self, row, selection):
    #     """Скрыть или показать столбец 'б' в таблице vertical_table2 в зависимости от выбора 'Константа' или 'Равномерный'"""
    #     # Если выбрана "Константа", скрываем ячейку в столбце 'б' (индекс 1) для текущей строки
    #     if selection == "Константа":
    #         self.vertical_table2.item(row, 1).setFlags(Qt.NoItemFlags)  # Скрыть редактирование в столбце 'б'
    #     else:
    #         self.vertical_table2.item(row, 1).setFlags(
    #             Qt.ItemIsSelectable | Qt.ItemIsEditable)  # Восстановить редактирование

    def remove_row(self):
        sender = self.sender()
        if sender:
            for table in [self.vertical_table, self.matrix1, self.matrix2, self.step_length_matrix]:
                current_rows = table.rowCount()
                if current_rows > 1:
                    table.removeRow(current_rows - 1)

    def add_col(self):
        sender = self.sender()
        if sender:
            for table in [self.matrix1, self.matrix2, self.step_length_matrix]:
                current_cols = table.columnCount()
                if current_cols < 10:
                    table.insertColumn(current_cols)
                    for row in range(table.rowCount()):
                        table.setItem(row, current_cols, QTableWidgetItem("0"))
                else:
                    QMessageBox.warning(self, "Внимание", "Максимальное количество столбцов: 10")

    def remove_col(self):
        sender = self.sender()
        if sender:
            for table in [self.matrix1, self.matrix2, self.step_length_matrix]:
                current_cols = table.columnCount()
                if current_cols > 1:
                    table.removeColumn(current_cols - 1)



    def run_simulation(self):
        try:
            # Получение параметров

            # prob_sub1 = float(self.prob_sub1_input.text())
            # prob_sub2 = float(self.prob_sub2_input.text())
            # # Проверка вероятностей подтем
            # if not np.isclose(prob_sub1 + prob_sub2, 1.0):
            #     QMessageBox.warning(self, "Ошибка", "Сумма вероятностей подтем должна быть равна 1.")
            #     return

            prob_error = float(self.prob_error_input.text())
            refuses = float(self.refuse.text())
            calls = float(self.call.text())
            R1 = float(self.lost1.text())
            R2 = float(self.lost2.text())
            iterations = self.iterations_input.value()


            # Получение матриц выбора маршрута и длины шагов
            vertical_probs = [float(self.vertical_table.item(row, 0).text()) for row in
                              range(self.vertical_table.rowCount())]
            if not np.isclose(sum(vertical_probs), 1.0):
                QMessageBox.warning(self, "Ошибка", "Сумма вероятностей маршрута должна быть равна 1.")
                return

            # Получение матриц подтем
            matrix1 = [[float(self.matrix1.item(row, col).text()) for col in range(self.matrix1.columnCount())] for row
                       in range(self.matrix1.rowCount())]


            # Получение матрицы длины шагов
            # step_lengths = []
            # for row in range(self.vertical_table2.rowCount()):
            #     a = float(self.vertical_table2.item(row, 0).text())
            #     b = float(self.vertical_table2.item(row, 1).text())
            #     dist_type = self.vertical_table2.cellWidget(row, 2).currentText()
            #     step_lengths.append((a, b, dist_type))

            # Логика симуляции
            t_arrive=0
            results = []
            count_refuses = 0
            count_arrive = 0
            count_recover = 0

            for _ in range(iterations):
                total_time = 0
                step_index = 0
                error_occurred = False

                # Начали с обработки подтемы 1
                selected_matrix = matrix1

                # Выбор маршрута
                selected_route = random.choices(range(len(vertical_probs)), weights=vertical_probs)[0]
                route = selected_matrix[selected_route]

                # Построение потока заявок и отказов
                num_requests = len(route)
                times_between_requests = np.random.exponential(1 / calls, num_requests)
                arrival_times = np.cumsum(times_between_requests)

                times_between_refuses = np.random.exponential(1 / refuses, num_requests)
                refuses_times = np.cumsum(times_between_refuses)


                # Выполнение маршрута
                while step_index < len(route):

                    # Генерируем время до следующей заявки и до следующего отказа
                    time_to_next_request = np.random.exponential(1 / calls)
                    time_to_next_failure = np.random.exponential(1 / refuses)

                    # Проверка на ошибку
                    if random.random() < prob_error:
                        error_handling = self.error_handling.currentText()
                        if error_handling == "Задача 1":
                            total_time += time_to_next_request # сохраняем время
                            break

                    # Если отказ произойдет раньше, чем поступит следующая заявка, завершить процесс
                    if time_to_next_failure < time_to_next_request:
                        count_refuses += 1
                        total_time += time_to_next_failure
                        break
                    total_time += time_to_next_request
                    step_index += 1

                results.append(total_time)
                count_arrive += total_time

            # Подсчет статистики
            work_time = (R1 * count_arrive + R2 * count_arrive)/(iterations/count_refuses)
            efficiency = count_arrive/work_time


            # Отображение результатов
            self.efficiency.setText(f"Эффективность: {efficiency:.2f}")
            self.work_time.setText(f"Время работы: {work_time:.2f}")


        except TypeError:
            QMessageBox.warning(self, "Ошибка", "Пожалуйста, проверьте введенные значения.")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    main_window = MainWindow()
    main_window.show()
    sys.exit(app.exec_())
