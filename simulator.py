import random
import numpy as np


class DialogSimulator():
    def __init__(
        self, probability_matrix, route_matrix_1,
        route_matrix_2, error_probability, runtime,
        pG1, pG2, vertical_probs, Niterations,
        step_lengths, error_handling
    ):
        self.probability_matrix = probability_matrix
        self.route_matrix_1 = route_matrix_1
        self.route_matrix_2 = route_matrix_2
        self.error_probability = error_probability
        self.runtime = runtime
        self.pG1 = pG1
        self.pG2 = pG2
        self.vertical_probs = vertical_probs
        self.Niterations = int(Niterations)
        self.step_lengths = step_lengths
        self.error_handling = error_handling

    def run(self):
        results = []
        for _ in range(self.Niterations):
            total_time = 0
            step_index = 0
            error_occurred = False

            selected_matrix = self.route_matrix_1 if random.random(
            ) < self.pG1 else self.route_matrix_2


            selected_route = random.choices(
                range(len(self.vertical_probs)), weights=self.vertical_probs)[0]
            route = selected_matrix[selected_route]

            while step_index < len(route):
                step_time = 0

                a, b, dist_type = self.step_lengths[step_index]
                if dist_type == "Константа":
                    step_time = a
                else: 
                    step_time = random.uniform(a, b)

                if random.random() < self.error_probability:
                    error_handling = self.error_handling
                    if error_handling == "Начало маршрута":
                        step_index = 0
                        total_time += step_time  
                        continue
                    elif error_handling == "Предыдущий шаг":
                        step_index = max(0, step_index - 1)
                        total_time += step_time  
                        continue
                    elif error_handling == "Повтор текущего шага":
                        total_time += step_time
                        continue

                total_time += step_time
                step_index += 1

            results.append(total_time)

        avg_time = np.mean(results)
        min_time = np.min(results)
        max_time = np.max(results)
        print(f"Среднее время: {avg_time}")
        print(f"Минимальное время: {min_time}")
        print(f"Максимальное время: {max_time}")
        return results
