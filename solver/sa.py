import time
import math
import random
from typing import List, Dict, Tuple
from solver import TSPInstance, nearest_neighbour_tour

class SimulatedAnnealing:
    """
    Simulated Annealing algorithm for TSP.
    Based on Russell & Norvig (2020), Chapter 4.1.
    """
    
    def __init__(self, instance: TSPInstance, params: Dict):
        self.instance = instance
        self.initial_temp = params['initial_temperature']
        self.cooling_rate = params['cooling_rate']
        self.iters_per_temp = params['iters_per_temp']
        self.min_temp = params['min_temperature']
        self.use_local_search = params.get('local_search', False)
        
        self.best_tour = None
        self.best_length = float('inf')
        self.iteration_count = 0
    
    def solve(self, initial_solution: List[int] = None) -> Tuple[List[int], float, Dict]:
        """
        Run simulated annealing algorithm.
        Returns: (best_tour, best_length, stats)
        """
        start_time = time.time()
        convergence_history = []
        
        if initial_solution is None:
            current_tour = nearest_neighbour_tour(self.instance)
        else:
            current_tour = initial_solution.copy()
        
        current_length = self.instance.tour_length(current_tour)
        self.best_tour = current_tour.copy()
        self.best_length = current_length
        
        temperature = self.initial_temp
        iteration = 0
        
        while temperature > self.min_temp:
            for _ in range(self.iters_per_temp):
                if self.use_local_search:
                    neighbour = self._two_opt_swap(current_tour)
                else:
                    neighbour = self._random_swap(current_tour)
                
                neighbour_length = self.instance.tour_length(neighbour)
                
                delta = neighbour_length - current_length
                
                if delta < 0 or random.random() < math.exp(-delta / temperature):
                    current_tour = neighbour
                    current_length = neighbour_length
                    
                    if current_length < self.best_length:
                        self.best_tour = current_tour.copy()
                        self.best_length = current_length
                
                iteration += 1
            
            temperature *= self.cooling_rate
            # Track convergence after each temperature step
            convergence_history.append(self.best_length)
        
        elapsed_time = time.time() - start_time
        
        stats = {
            'iterations': iteration,
            'final_temperature': temperature,
            'time_seconds': elapsed_time,
            'local_search_used': self.use_local_search,
            'convergence_history': convergence_history
        }
        
        return self.best_tour, self.best_length, stats
    
    def _two_opt_swap(self, tour: List[int]) -> List[int]:
        """
        Perform 2-opt swap: reverse a segment of the tour.
        This is a more structured neighbourhood move.
        """
        n = len(tour)
        i = random.randint(0, n - 2)
        j = random.randint(i + 1, n - 1)
        
        new_tour = tour[:i] + tour[i:j+1][::-1] + tour[j+1:]
        return new_tour
    
    def _random_swap(self, tour: List[int]) -> List[int]:
        """
        Simple random swap of two cities.
        This is the classic SA neighbourhood move.
        """
        new_tour = tour.copy()
        i, j = random.sample(range(len(tour)), 2)
        new_tour[i], new_tour[j] = new_tour[j], new_tour[i]
        return new_tour
