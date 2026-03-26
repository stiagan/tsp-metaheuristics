import time
import random
import numpy as np
from typing import List, Dict, Tuple
from solver import TSPInstance

class AntColonyOptimization:
    """
    Ant Colony Optimisation algorithm for TSP.
    Based on Dorigo & Stuetzle (2004), Ant Colony Optimization.
    Implements the Ant System (AS) variant.
    """
    
    def __init__(self, instance: TSPInstance, params: Dict):
        self.instance = instance
        self.num_ants = params['num_ants']
        self.alpha = params['alpha']
        self.beta = params['beta']
        self.rho = params['rho']
        self.max_iterations = params['max_iterations']
        self.use_local_search = params.get('local_search', False)
        self.local_search_policy = params.get('local_search_policy', None)
        
        self.n = instance.dimension
        self.pheromone = None
        self.heuristic = None
        self.choice_info = None
        
        self.best_tour = None
        self.best_length = float('inf')
        
        self._initialize_matrices()
    
    def _initialize_matrices(self):
        """Initialise pheromone, heuristic, and choice info matrices."""
        self.pheromone = np.ones((self.n, self.n))
        
        self.heuristic = np.zeros((self.n, self.n))
        for i in range(self.n):
            for j in range(self.n):
                if i != j:
                    self.heuristic[i, j] = 1.0 / self.instance.distance(i, j)
        
        self._compute_choice_info()
    
    def _compute_choice_info(self):
        """Compute choice_info = tau^alpha * eta^beta for all edges."""
        self.choice_info = np.power(self.pheromone, self.alpha) * \
                          np.power(self.heuristic, self.beta)
    
    def solve(self) -> Tuple[List[int], float, Dict]:
        """
        Run ACO algorithm.
        Returns: (best_tour, best_length, stats)
        """
        start_time = time.time()
        convergence_history = []
        
        for iteration in range(self.max_iterations):
            tours = self._construct_solutions()

            # iteration_best / global_best local search
            if self.use_local_search and self.local_search_policy != "all_ants":
                # Find iteration best with index
                best_idx = min(range(len(tours)), key=lambda i: tours[i][1])
                iteration_best_tour, iteration_best_length = tours[best_idx]

                if self.local_search_policy == "iteration_best":
                    improved_tour = self._local_search_2opt(iteration_best_tour)
                    improved_length = self.instance.tour_length(improved_tour)

                    if improved_length < iteration_best_length:
                        # Update both tour and length in tours list
                        tours[best_idx] = (improved_tour, improved_length)

                elif self.local_search_policy == "global_best":
                    if iteration_best_length < self.best_length:
                        improved_tour = self._local_search_2opt(iteration_best_tour)
                        improved_length = self.instance.tour_length(improved_tour)

                        if improved_length < iteration_best_length:
                            # Update tours list for consistent pheromone update
                            tours[best_idx] = (improved_tour, improved_length)
                            # Also update global best
                            self.best_tour = improved_tour.copy()
                            self.best_length = improved_length

            # pheromone update & bookkeeping
            self._update_pheromones(tours)
            self._compute_choice_info()

            for tour, length in tours:
                if length < self.best_length:
                    self.best_tour = tour.copy()
                    self.best_length = length
            
            # Track convergence
            convergence_history.append(self.best_length)
        
        elapsed_time = time.time() - start_time
        
        stats = {
            'iterations': self.max_iterations,
            'time_seconds': elapsed_time,
            'local_search_used': self.use_local_search,
            'local_search_policy': self.local_search_policy,
            'convergence_history': convergence_history
        }
        
        return self.best_tour, self.best_length, stats
    
    def _construct_solutions(self) -> List[Tuple[List[int], float]]:
        """
        All ants construct solutions in parallel.
        Returns list of (tour, length) tuples.
        """
        tours = []
        
        for k in range(self.num_ants):
            tour = self._construct_single_tour()
            
            if self.use_local_search and self.local_search_policy == "all_ants":
                tour = self._local_search_2opt(tour)
            
            length = self.instance.tour_length(tour)
            tours.append((tour, length))
        
        return tours
    
    def _construct_single_tour(self) -> List[int]:
        """Construct a single tour using AS decision rule."""
        visited = [False] * self.n
        tour = []
        
        current = random.randint(0, self.n - 1)
        tour.append(current)
        visited[current] = True
        
        while len(tour) < self.n:
            next_city = self._select_next_city(current, visited)
            tour.append(next_city)
            visited[next_city] = True
            current = next_city
        
        return tour
    
    def _select_next_city(self, current: int, visited: List[bool]) -> int:
        """
        AS decision rule: roulette wheel selection.
        Based on Dorigo's ASDecisionRule procedure.
        """
        probabilities = []
        feasible_cities = []
        
        for j in range(self.n):
            if not visited[j]:
                probabilities.append(self.choice_info[current, j])
                feasible_cities.append(j)
        
        total = sum(probabilities)
        
        if total == 0:
            return random.choice(feasible_cities)
        
        probabilities = [p / total for p in probabilities]
        
        r = random.random()
        cumulative = 0.0
        
        for city, prob in zip(feasible_cities, probabilities):
            cumulative += prob
            if cumulative >= r:
                return city
        
        return feasible_cities[-1]
    
    def _local_search_2opt(self, tour: List[int]) -> List[int]:
        """
        Apply 2-opt local search to improve tour.
        Iteratively reverses segments that reduce tour length.
        """
        improved = True
        best_tour = tour.copy()
        best_length = self.instance.tour_length(best_tour)
        
        while improved:
            improved = False
            for i in range(len(best_tour) - 1):
                for j in range(i + 2, len(best_tour)):
                    new_tour = best_tour[:i] + best_tour[i:j+1][::-1] + best_tour[j+1:]
                    new_length = self.instance.tour_length(new_tour)
                    
                    if new_length < best_length:
                        best_tour = new_tour
                        best_length = new_length
                        improved = True
                        break
                if improved:
                    break
        
        return best_tour
    
    def _update_pheromones(self, tours: List[Tuple[List[int], float]]):
        """
        Update pheromone trails.
        Evaporation + reinforcement based on tour quality.
        """
        self.pheromone *= (1.0 - self.rho)
        
        for tour, length in tours:
            deposit = 1.0 / length
            
            for i in range(len(tour)):
                city_a = tour[i]
                city_b = tour[(i + 1) % len(tour)]
                self.pheromone[city_a, city_b] += deposit
                self.pheromone[city_b, city_a] += deposit
